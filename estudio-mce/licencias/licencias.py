"""LICENCIAS de Tu Editor Consciente (SINAPSIS, 2026-11-23). Corre SOLO en el VPS de Alex.

Cada cliente compra UNA licencia: un código de un solo uso que, al activarse, queda atado a la huella de SU servidor.
Si el mismo código se intenta usar en otro servidor, se rechaza. El editor del cliente se chequea con este servidor cada
6 horas; si la licencia se corta, el editor deja de editar (con 10 días de gracia si no hay internet).

Administrar (en el VPS):
  python licencias.py nueva  "Nombre Cliente"      -> crea el código (se muestra UNA vez)
  python licencias.py lista                        -> clientes, estado, servidor atado, último chequeo
  python licencias.py cortar "Nombre Cliente"      -> corta la licencia (su editor deja de editar)
  python licencias.py activar "Nombre Cliente"     -> la vuelve a habilitar
  python licencias.py liberar "Nombre Cliente"     -> suelta el servidor atado (si el cliente cambia de servidor)
  python licencias.py comando "Nombre Cliente" [dominio]  -> el comando de instalación para mandarle al cliente
Servidor HTTP (servicio licencias-editor):  python licencias.py servir
"""
import base64, datetime, json, os, pathlib, re, secrets, sys

BASE = pathlib.Path(os.environ.get("LIC_BASE", "/opt/licencias-editor"))
DB = BASE / "datos" / "licencias.json"
PRIV = BASE / "datos" / "firma.key"          # clave privada Ed25519: NUNCA sale de este servidor
PUB = BASE / "datos" / "firma.pub"
PAQUETE = BASE / "paquete" / "editor-consciente.tgz"
INSTALADOR = BASE / "instalar.sh"
HOST = os.environ.get("LIC_HOST", "licencias.TU-DOMINIO.com")
DIAS_GRACIA = 10


def ahora():
    return datetime.datetime.now().isoformat(timespec="seconds")


def cargar():
    return json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else {}


def guardar(d):
    DB.parent.mkdir(parents=True, exist_ok=True)
    tmp = DB.with_suffix(".tmp"); tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); tmp.replace(DB)


def claves():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives import serialization as S
    if not PRIV.exists():
        PRIV.parent.mkdir(parents=True, exist_ok=True)
        k = Ed25519PrivateKey.generate()
        PRIV.write_bytes(k.private_bytes(S.Encoding.Raw, S.PrivateFormat.Raw, S.NoEncryption())); os.chmod(PRIV, 0o600)
        PUB.write_text(base64.b64encode(k.public_key().public_bytes(S.Encoding.Raw, S.PublicFormat.Raw)).decode())
    return Ed25519PrivateKey.from_private_bytes(PRIV.read_bytes())


def firmar(datos):
    cuerpo = base64.urlsafe_b64encode(json.dumps(datos, separators=(",", ":")).encode()).decode()
    firma = base64.urlsafe_b64encode(claves().sign(cuerpo.encode())).decode()
    return cuerpo + "." + firma


def buscar(d, nombre):
    hits = [k for k, v in d.items() if v["cliente"].lower() == nombre.lower()]
    if not hits:
        sys.exit(f"No encontré a '{nombre}'.")
    return hits[0]


def nuevo_codigo():
    a = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "SNP-" + "-".join("".join(secrets.choice(a) for _ in range(4)) for _ in range(4))


def comando(codigo, dominio=None):
    extra = f" --dominio {dominio}" if dominio else ""
    return f"curl -fsSL https://{HOST}/instalar.sh | sudo bash -s -- --codigo {codigo}{extra}"


def cli():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd, args, d = sys.argv[1], sys.argv[2:], cargar()
    if cmd == "nueva":
        nombre = args[0]
        if any(v["cliente"].lower() == nombre.lower() for v in d.values()):
            sys.exit(f"'{nombre}' ya tiene licencia.")
        c = nuevo_codigo()
        d[c] = {"cliente": nombre, "creada": ahora(), "activa": True, "huella": None, "dominio": None,
                "activada": None, "ultimo_chequeo": None, "ip": None}
        guardar(d); claves()
        print(f"Licencia de {nombre}: {c}\nComando para su servidor:\n  {comando(c)}")
    elif cmd == "lista":
        if not d:
            print("Todavía no hay licencias.")
        for c, v in d.items():
            est = "ACTIVA" if v["activa"] else "CORTADA"
            atado = f"atada a {v['huella'][:10]}… ({v.get('dominio') or v.get('ip')})" if v["huella"] else "sin usar"
            print(f"- {v['cliente']}: {est} · {atado} · último chequeo {v.get('ultimo_chequeo') or '—'}")
    elif cmd in ("cortar", "activar"):
        k = buscar(d, args[0]); d[k]["activa"] = cmd == "activar"; guardar(d)
        print(f"{d[k]['cliente']}: {'ACTIVA' if d[k]['activa'] else 'CORTADA'} (su editor se entera en el próximo chequeo, máx. 6 h)")
    elif cmd == "liberar":
        k = buscar(d, args[0]); d[k]["huella"] = None; guardar(d)
        print(f"{d[k]['cliente']}: servidor liberado. El código se puede activar UNA vez más en el servidor nuevo.")
    elif cmd == "comando":
        k = buscar(d, args[0]); print(comando(k, args[1] if len(args) > 1 else None))
    elif cmd == "servir":
        servir()
    else:
        sys.exit(__doc__)


# ---------------- servidor HTTP ----------------
def servir():
    import uvicorn
    from starlette.applications import Starlette
    from starlette.responses import FileResponse, JSONResponse, PlainTextResponse
    from starlette.routing import Route

    def valido(codigo, huella):
        return bool(re.fullmatch(r"SNP(-[A-Z0-9]{4}){4}", codigo or "")) and bool(re.fullmatch(r"[0-9a-f]{64}", huella or ""))

    def token(c, v):
        hasta = (datetime.datetime.now() + datetime.timedelta(days=DIAS_GRACIA)).isoformat(timespec="seconds")
        return firmar({"codigo": c, "huella": v["huella"], "cliente": v["cliente"], "hasta": hasta})

    async def leer(req):
        try:
            j = await req.json()
        except Exception:
            j = {}
        return j.get("codigo", "").strip().upper(), j.get("huella", "").strip().lower(), j

    async def activar(req):
        c, h, j = await leer(req)
        d = cargar(); v = d.get(c)
        if not valido(c, h) or not v:
            return JSONResponse({"ok": False, "error": "Ese código de licencia no existe."}, 403)
        if not v["activa"]:
            return JSONResponse({"ok": False, "error": "Esa licencia está cortada. Escribinos."}, 403)
        if v["huella"] and v["huella"] != h:
            return JSONResponse({"ok": False, "error": "Ese código ya se usó en otro servidor. Cada licencia es para un solo servidor."}, 409)
        if not v["huella"]:
            v["huella"], v["activada"] = h, ahora()
        v["dominio"] = (j.get("dominio") or v.get("dominio") or "")[:120] or None
        v["ip"] = req.headers.get("x-forwarded-for", req.client.host if req.client else "")
        v["ultimo_chequeo"] = ahora(); guardar(d)
        return JSONResponse({"ok": True, "token": token(c, v), "cliente": v["cliente"]})

    async def chequeo(req):
        c, h, _ = await leer(req)
        d = cargar(); v = d.get(c)
        if not valido(c, h) or not v or v["huella"] != h:
            return JSONResponse({"ok": False, "error": "Licencia no válida para este servidor."}, 403)
        v["ultimo_chequeo"] = ahora(); v["ip"] = req.headers.get("x-forwarded-for", req.client.host if req.client else ""); guardar(d)
        if not v["activa"]:
            return JSONResponse({"ok": False, "error": "La licencia está cortada. Escribinos."}, 403)
        return JSONResponse({"ok": True, "token": token(c, v)})

    async def paquete(req):
        c, h, _ = await leer(req)
        v = cargar().get(c)
        if not valido(c, h) or not v or not v["activa"] or v["huella"] != h:
            return JSONResponse({"ok": False, "error": "Primero activá la licencia en este servidor."}, 403)
        return FileResponse(PAQUETE, media_type="application/gzip", filename="editor-consciente.tgz")

    async def instalar(req):
        return PlainTextResponse(INSTALADOR.read_text(encoding="utf-8").replace("__LIC_HOST__", HOST),
                                 headers={"Cache-Control": "no-cache"})

    app = Starlette(routes=[
        Route("/activar", activar, methods=["POST"]),
        Route("/chequeo", chequeo, methods=["POST"]),
        Route("/paquete", paquete, methods=["POST"]),
        Route("/instalar.sh", instalar),
    ])
    claves()
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("LIC_PORT", 8820)), log_level="warning")


if __name__ == "__main__":
    cli()
