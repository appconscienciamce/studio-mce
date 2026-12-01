"""SINAPSIS · landing pública (sinapsiscreators.com) — recibe las aplicaciones del formulario. Código propio, 2026-11-24.

POST /api/aplicar           -> guarda la aplicación en datos/aplicaciones.jsonl (una por línea)
GET  /api/aplicaciones?k=   -> página privada para ver las aplicaciones (clave en datos/clave-admin.txt)
GET  /api/aplicaciones.csv?k=  -> lo mismo en CSV (para abrir en Excel / Google Sheets)
La landing (archivos estáticos) la sirve Caddy desde /opt/sinapsis-web/public.
"""
import csv, datetime, html, io, json, os, pathlib, secrets, time

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Route

BASE = pathlib.Path(os.environ.get("WEB_BASE", "/opt/sinapsis-web"))
DATOS = BASE / "datos"; DATOS.mkdir(parents=True, exist_ok=True)
APS = DATOS / "aplicaciones.jsonl"
CLAVE_F = DATOS / "clave-admin.txt"
if not CLAVE_F.exists():
    CLAVE_F.write_text(secrets.token_urlsafe(18)); os.chmod(CLAVE_F, 0o600)
CLAVE = CLAVE_F.read_text().strip()
CAMPOS = ["fecha", "nombre", "perfil", "cuenta", "wa", "email", "seg", "monet", "nivel", "inv", "freno", "utm", "ip"]
ULTIMO = {}   # freno simple: 1 aplicación cada 20 s por IP


async def aplicar(req: Request):
    ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "").split(",")[0].strip()
    if time.time() - ULTIMO.get(ip, 0) < 20:
        return JSONResponse({"ok": False, "error": "Esperá unos segundos."}, 429)
    try:
        d = await req.json()
    except Exception:
        return JSONResponse({"ok": False}, 400)
    a = {k: str(d.get(k, ""))[:600] for k in CAMPOS if k not in ("fecha", "ip")}
    if not a["nombre"].strip() or not (a["wa"].strip() or a["email"].strip()):
        return JSONResponse({"ok": False, "error": "Faltan datos."}, 400)
    a["fecha"] = datetime.datetime.now().isoformat(timespec="seconds"); a["ip"] = ip
    with open(APS, "a", encoding="utf-8") as f:
        f.write(json.dumps(a, ensure_ascii=False) + "\n")
    ULTIMO[ip] = time.time()
    return JSONResponse({"ok": True})


def leer():
    if not APS.exists():
        return []
    return [json.loads(l) for l in APS.read_text(encoding="utf-8").splitlines() if l.strip()][::-1]


async def ver(req: Request):
    if req.query_params.get("k") != CLAVE:
        return PlainTextResponse("no", 403)
    filas = "".join("<tr>" + "".join(f"<td>{html.escape(a.get(c, ''))}</td>" for c in CAMPOS[:-2]) + "</tr>" for a in leer())
    return HTMLResponse(f"""<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Aplicaciones · SINAPSIS</title>
<style>body{{background:#0B0907;color:#F3EADB;font:14px system-ui;padding:24px}}h1{{font-family:Georgia;color:#F0C873}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #3a2d18;padding:8px;text-align:left;vertical-align:top}}th{{color:#D9A441;font-size:11px;letter-spacing:.15em;text-transform:uppercase}}
a{{color:#F0C873}}</style><h1>Aplicaciones ({len(leer())})</h1><p><a href="aplicaciones.csv?k={CLAVE}">Bajar en CSV</a></p>
<table><tr>{''.join(f'<th>{c}</th>' for c in CAMPOS[:-2])}</tr>{filas}</table>""")


async def ver_csv(req: Request):
    if req.query_params.get("k") != CLAVE:
        return PlainTextResponse("no", 403)
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=CAMPOS, extrasaction="ignore"); w.writeheader()
    for a in leer():
        w.writerow(a)
    return Response("﻿" + b.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="aplicaciones-sinapsis.csv"'})


app = Starlette(routes=[Route("/api/aplicar", aplicar, methods=["POST"]),
                        Route("/api/aplicaciones", ver), Route("/api/aplicaciones.csv", ver_csv)])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("WEB_PORT", 8840)), log_level="warning")
