"""LICENCIAS de Tu Editor Consciente (SINAPSIS, 2026-11-23). Corre SOLO en el VPS de Alex.

Cada cliente compra UNA licencia: un código de un solo uso que, al activarse, queda atado a la huella de SU servidor.
Si el mismo código se intenta usar en otro servidor, se rechaza. El editor del cliente se chequea con este servidor cada
6 horas; si la licencia se corta, el editor deja de editar (con 10 días de gracia si no hay internet).

Administrar (en el VPS):
  python licencias.py nueva  "Nombre Cliente"      -> crea el código (se muestra UNA vez)
  python licencias.py nueva  "Nombre Cliente" --compus 1 -> licencia PARA LA COMPU (siempre 1 compu por codigo, Romina 2026-12-12) (editor instalado; opción B, 2026-12-11):
                                                    se activa una vez por compu, hasta N compus; sin chequeos ni corte a distancia
  python licencias.py lista                        -> clientes, estado, servidor atado, último chequeo
  python licencias.py cortar "Nombre Cliente"      -> corta la licencia (su editor deja de editar)
  python licencias.py activar "Nombre Cliente"     -> la vuelve a habilitar
  python licencias.py liberar "Nombre Cliente"     -> suelta el servidor atado (si el cliente cambia de servidor)
                                                    en licencias para compu: suelta TODAS sus compus (o: liberar "Nombre" 2 -> solo la 2da)
  python licencias.py comando "Nombre Cliente" [dominio]  -> el comando de instalación para mandarle al cliente
  python licencias.py link "Nombre Cliente"        -> licencia para compu: el LINK DE DESCARGA para mandarle (código adentro)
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
PUBLICO = os.environ.get("LIC_PUBLICO", "licencias.sinapsiscreators.com")   # dominio de la página de descarga
ZIP_COMPU = pathlib.Path(os.environ.get("LIC_ZIP", "/opt/creativos/proyectos/editor-local/salida/tu-editor-consciente.zip"))
PAGINA = BASE / "descargar.html"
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


def link_descarga(codigo):
    return f"https://{PUBLICO}/descargar?c={codigo}"


def instalador_cmd(codigo):
    """el archivo .cmd personalizado: baja el editor, lo descomprime y corre el instalador con SU código"""
    base = f"https://{PUBLICO}/descargar/paquete?c={codigo}"
    # (pedido de Romina 2026-12-11) curl.exe y tar vienen en Windows 10/11: curl sigue donde quedó si se corta internet
    # (-C -) y tar descomprime decenas de miles de archivos mucho más rápido que Expand-Archive
    lineas = [
        "@echo off",
        "chcp 65001 >nul",
        "title Tu Editor Consciente - instalacion",
        'set "D=%TEMP%\\tu-editor-instalador"',
        "echo ============================================================",
        "echo   Tu Editor Consciente - by SINAPSIS",
        "echo   Bajando el editor. Si se corta internet, volve a abrir este",
        "echo   archivo: sigue desde donde quedo.",
        "echo ============================================================",
        f'"%SystemRoot%\\System32\\curl.exe" -L --fail --retry 5 --retry-delay 3 -C - -o "%D%.zip" "{base}"',
        "if errorlevel 1 goto error",
        'if exist "%D%" rmdir /s /q "%D%"',
        'mkdir "%D%"',
        "echo Descomprimiendo...",
        '"%SystemRoot%\\System32\\tar.exe" -xf "%D%.zip" -C "%D%"',
        "if errorlevel 1 goto roto",
        f'powershell -NoProfile -ExecutionPolicy Bypass -File "%D%\\instalar.ps1" -Codigo {codigo} %*',
        "if errorlevel 1 goto fin",
        'del "%D%.zip" 2>nul',
        'rmdir /s /q "%D%" 2>nul',
        "goto fin",
        ":roto",
        'del "%D%.zip" 2>nul',
        ":error",
        "echo.",
        "echo No se pudo bajar el editor. Revisa tu internet y volve a abrir este archivo.",
        "echo Si sigue igual, mandanos una captura de esta ventana por WhatsApp.",
        ":fin",
        "echo.",
        "pause",
    ]
    return "\r\n".join(lineas) + "\r\n"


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
        if "--compus" in args:
            # (Romina 2026-12-12) UN codigo por compu, para tener mayor control: se ignora un numero mayor a 1
            d[c].update(tipo="compu", max_compus=1, compus=[])
        guardar(d); claves()
        if d[c].get("tipo") == "compu":
            print(f"Licencia de {nombre} para {d[c]['max_compus']} compu(s): {c}\n"
                  f"Link de descarga para mandarle (el código ya va adentro):\n  {link_descarga(c)}")
        else:
            print(f"Licencia de {nombre}: {c}\nComando para su servidor:\n  {comando(c)}")
    elif cmd == "lista":
        if not d:
            print("Todavía no hay licencias.")
        for c, v in d.items():
            est = "ACTIVA" if v["activa"] else "CORTADA"
            if v.get("tipo") == "compu":
                cs = ", ".join(f"{i + 1}) {x.get('equipo') or x['huella'][:10]} ({x['activada'][:10]})" for i, x in enumerate(v["compus"])) or "ninguna"
                print(f"- {v['cliente']}: {est} · compus {len(v['compus'])}/{v['max_compus']}: {cs}"); continue
            atado = f"atada a {v['huella'][:10]}… ({v.get('dominio') or v.get('ip')})" if v["huella"] else "sin usar"
            print(f"- {v['cliente']}: {est} · {atado} · último chequeo {v.get('ultimo_chequeo') or '—'}")
    elif cmd in ("cortar", "activar"):
        k = buscar(d, args[0]); d[k]["activa"] = cmd == "activar"; guardar(d)
        print(f"{d[k]['cliente']}: {'ACTIVA' if d[k]['activa'] else 'CORTADA'} (su editor se entera en el próximo chequeo, máx. 6 h)")
    elif cmd == "liberar":
        k = buscar(d, args[0])
        if d[k].get("tipo") == "compu":
            if len(args) > 1:
                x = d[k]["compus"].pop(int(args[1]) - 1); print(f"Liberada la compu {x.get('equipo') or x['huella'][:10]}.")
            else:
                d[k]["compus"] = []; print(f"{d[k]['cliente']}: liberadas todas sus compus.")
            guardar(d)
        else:
            d[k]["huella"] = None; guardar(d)
            print(f"{d[k]['cliente']}: servidor liberado. El código se puede activar UNA vez más en el servidor nuevo.")
    elif cmd == "comando":
        k = buscar(d, args[0])
        if d[k].get("tipo") == "compu":
            print(link_descarga(k))
        else:
            print(comando(k, args[1] if len(args) > 1 else None))
    elif cmd == "link":
        k = buscar(d, args[0]); print(link_descarga(k))
    elif cmd == "servir":
        servir()
    else:
        sys.exit(__doc__)


# ---------------- servidor HTTP ----------------
def servir():
    import uvicorn
    from starlette.applications import Starlette
    from starlette.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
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

    async def activar_compu(req):
        """editor instalado en la compu: se activa UNA vez por compu, hasta max_compus (opción B)"""
        c, h, j = await leer(req)
        d = cargar(); v = d.get(c)
        if not valido(c, h) or not v:
            return JSONResponse({"ok": False, "error": "Ese código de licencia no existe. Revisalo y probá de nuevo."}, 403)
        if v.get("tipo") != "compu":
            return JSONResponse({"ok": False, "error": "Ese código es para el editor en servidor, no para la compu. Escribinos por WhatsApp."}, 403)
        if not v["activa"]:
            return JSONResponse({"ok": False, "error": "Esa licencia está cortada. Escribinos por WhatsApp."}, 403)
        ip = req.headers.get("x-forwarded-for", req.client.host if req.client else "")
        x = next((x for x in v["compus"] if x["huella"] == h), None)
        if not x:
            if len(v["compus"]) >= v["max_compus"]:
                return JSONResponse({"ok": False, "error": f"Tu licencia ya está activada en {v['max_compus']} compu(s). "
                                     "Escribinos por WhatsApp y liberamos la que ya no usás."}, 409)
            x = {"huella": h, "equipo": str(j.get("equipo") or "")[:60], "activada": ahora()}
            v["compus"].append(x)
        x["ultima"] = ahora(); x["ip"] = ip; guardar(d)
        return JSONResponse({"ok": True, "cliente": v["cliente"],
                             "token": firmar({"codigo": c, "huella": h, "cliente": v["cliente"], "tipo": "compu", "emitida": ahora()})})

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

    # ---- descarga del editor para la compu (2026-12-11): el cliente entra con su link y baja SU instalador ----
    def compu_ok(req):
        c = (req.query_params.get("c") or "").strip().upper()
        v = cargar().get(c) if re.fullmatch(r"SNP(-[A-Z0-9]{4}){4}", c) else None
        if not v or v.get("tipo") != "compu":
            return c, None, "Ese código no existe. Revisalo (está en el mensaje que te mandamos) o escribinos por WhatsApp."
        if not v["activa"]:
            return c, None, "Esa licencia está cortada. Escribinos por WhatsApp."
        return c, v, ""

    def anotar(c, que, req):
        d = cargar()
        if c in d:
            d[c].setdefault("descargas", []).append({"que": que, "cuando": ahora(),
                                                     "ip": req.headers.get("x-forwarded-for", req.client.host if req.client else "")})
            d[c]["descargas"] = d[c]["descargas"][-30:]; guardar(d)

    async def descargar(req):
        return HTMLResponse(PAGINA.read_text(encoding="utf-8"), headers={"Cache-Control": "no-cache"})

    async def descargar_ok(req):
        c, v, err = compu_ok(req)
        return JSONResponse({"ok": True, "cliente": v["cliente"]} if v else {"ok": False, "error": err}, 200 if v else 403)

    async def descargar_instalador(req):
        c, v, err = compu_ok(req)
        if not v:
            return PlainTextResponse(err, 403)
        anotar(c, "instalador", req)
        return Response(instalador_cmd(c).encode("utf-8"), media_type="application/octet-stream",
                        headers={"Content-Disposition": 'attachment; filename="Instalar Tu Editor Consciente.cmd"',
                                 "Cache-Control": "no-store"})

    async def descargar_mac(req):
        """(Alex 2026-12-11) la persona tiene Mac: queda anotada para avisarle cuando este la version de Mac"""
        c, v, err = compu_ok(req)
        if not v:
            return JSONResponse({"ok": False, "error": err}, 403)
        anotar(c, "pide-mac", req)
        d = cargar()
        if c in d:
            d[c]["quiere_mac"] = ahora(); guardar(d)
        return JSONResponse({"ok": True, "cliente": v["cliente"]})

    async def descargar_paquete(req):
        c, v, err = compu_ok(req)
        if not v:
            return PlainTextResponse(err, 403)
        anotar(c, "paquete", req)
        return FileResponse(ZIP_COMPU, media_type="application/zip", filename="tu-editor-consciente.zip")

    app = Starlette(routes=[
        Route("/descargar", descargar),
        Route("/descargar/ok", descargar_ok),
        Route("/descargar/instalador", descargar_instalador),
        Route("/descargar/paquete", descargar_paquete),
        Route("/descargar/mac", descargar_mac),
        Route("/activar", activar, methods=["POST"]),
        Route("/activar-compu", activar_compu, methods=["POST"]),
        Route("/chequeo", chequeo, methods=["POST"]),
        Route("/paquete", paquete, methods=["POST"]),
        Route("/instalar.sh", instalar),
        *__import__("actualizaciones").rutas(),   # (Romina 2026-12-12) actualizacion automatica: ver actualizaciones.py
    ])
    claves()
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("LIC_PORT", 8820)), log_level="warning")


if __name__ == "__main__":
    cli()
