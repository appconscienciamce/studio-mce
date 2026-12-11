"""Licencia de Tu Editor Consciente EN LA COMPU del cliente (opción B, Alex 2026-12-11).
Se activa UNA vez por compu contra el servidor de licencias de SINAPSIS (máx. de compus por código lo fija el servidor).
Después la app solo revisa, sin internet, la constancia firmada que quedó en datos/licencia.token: que sea nuestra
(firma Ed25519) y que sea de ESTA compu. No hay chequeos periódicos ni corte a distancia.
Uso suelto (lo llama el instalador):  python licencia_compu.py <carpeta_del_editor> <CODIGO>"""
import base64, hashlib, json, os, pathlib, platform, subprocess, sys, urllib.error, urllib.request

PUBLICA = "__CLAVE_PUBLICA__"            # la pone el armador del paquete (la privada nunca sale del VPS)
SERVIDOR = "https://__LIC_HOST__"


def huella():
    """identifica ESTA compu: id de la instalación del sistema (sha256, no se manda nada legible).
    No usa el nombre del equipo (si lo renombran no se pierde la activación), salvo que no haya otro dato."""
    partes = []
    try:
        if os.name == "nt":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0,
                                winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
                partes.append(winreg.QueryValueEx(k, "MachineGuid")[0])
        elif sys.platform == "darwin":
            out = subprocess.run(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"], capture_output=True, text=True).stdout
            partes.append(next((l.split('"')[-2] for l in out.splitlines() if "IOPlatformUUID" in l), ""))
        else:
            partes.append(pathlib.Path("/etc/machine-id").read_text().strip())
    except Exception:
        pass
    partes = [p for p in partes if p] or [platform.node()]
    return hashlib.sha256(("compu|" + "|".join(partes)).encode()).hexdigest()


def _archivo(raiz):
    return pathlib.Path(raiz) / "datos" / "licencia.token"


def leer(raiz):
    """(ok, datos_o_motivo). Sin red."""
    f = _archivo(raiz)
    tok = f.read_text(encoding="utf-8").strip() if f.exists() else ""
    if not tok:
        return False, "Este editor todavía no está activado en esta compu. Cargá tu código de licencia en Ajustes."
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        cuerpo, firma = tok.split(".")
        Ed25519PublicKey.from_public_bytes(base64.b64decode(PUBLICA)).verify(base64.urlsafe_b64decode(firma), cuerpo.encode())
        d = json.loads(base64.urlsafe_b64decode(cuerpo))
    except Exception:
        return False, "La activación de este editor no es válida. Cargá tu código de licencia en Ajustes."
    if d.get("huella") != huella():
        return False, "Este editor se activó en otra compu. Cargá tu código de licencia en Ajustes para activarlo en esta."
    return True, d


def activar(raiz, codigo):
    """(ok, mensaje). Pide la activación al servidor y guarda la constancia firmada."""
    codigo = (codigo or "").strip().upper()
    cuerpo = json.dumps({"codigo": codigo, "huella": huella(), "equipo": platform.node()[:60]}).encode()
    req = urllib.request.Request(SERVIDOR + "/activar-compu", data=cuerpo, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            j = json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            j = json.loads(e.read())
        except Exception:
            j = {}
        return False, j.get("error") or "No se pudo activar. Escribinos por WhatsApp."
    except Exception:
        return False, "No hay conexión con el servidor de licencias. Revisá tu internet y probá de nuevo."
    if not (j.get("ok") and j.get("token")):
        return False, "No se pudo activar. Escribinos por WhatsApp."
    f = _archivo(raiz); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(j["token"], encoding="utf-8")
    ok, d = leer(raiz)
    return (True, f"Activado para {d.get('cliente')}") if ok else (False, d)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ok, msg = activar(sys.argv[1], sys.argv[2])
    print(msg)
    sys.exit(0 if ok else 1)
