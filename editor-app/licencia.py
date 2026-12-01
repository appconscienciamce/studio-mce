"""Licencia del lado del CLIENTE (va compilada dentro del editor del cliente; no se puede leer ni editar).
Revisa que la licencia esté activa y que sea de ESTE servidor. Chequea con SINAPSIS cada 6 horas; si no hay internet,
sigue andando hasta que venza el último permiso firmado (10 días)."""
import base64, datetime, hashlib, json, pathlib, subprocess, threading, time, urllib.request

# clave PÚBLICA de SINAPSIS (la privada nunca sale de nuestro servidor). El armador del paquete la reemplaza.
PUBLICA = "__CLAVE_PUBLICA__"
SERVIDOR = "https://__LIC_HOST__"
CADA = 6 * 3600


def huella():
    """lo que identifica a este servidor: machine-id + disco raíz (lo mismo que calcula instalar.sh)"""
    mid = pathlib.Path("/etc/machine-id").read_text().strip() if pathlib.Path("/etc/machine-id").exists() else ""
    try:
        uuid = subprocess.run(["findmnt", "-no", "UUID", "/"], capture_output=True, text=True).stdout.strip()
    except Exception:
        uuid = ""
    return hashlib.sha256(f"{mid}|{uuid}".encode()).hexdigest()


class Licencia:
    def __init__(self, base, codigo):
        self.codigo = codigo
        self.archivo = pathlib.Path(base) / "datos" / "licencia.token"
        self.h = huella()
        self.motivo = "Todavía no se verificó la licencia."

    def _verificar(self, tok):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        try:
            cuerpo, firma = tok.split(".")
            Ed25519PublicKey.from_public_bytes(base64.b64decode(PUBLICA)).verify(base64.urlsafe_b64decode(firma), cuerpo.encode())
            d = json.loads(base64.urlsafe_b64decode(cuerpo))
        except Exception:
            return False, "La licencia de este editor no es válida."
        if d.get("codigo") != self.codigo or d.get("huella") != self.h:
            return False, "Esta licencia es de otro servidor."
        if d.get("hasta", "") < datetime.datetime.now().isoformat(timespec="seconds"):
            return False, "No se pudo verificar la licencia hace más de 10 días. Revisá la conexión a internet del servidor."
        return True, ""

    def ok(self):
        tok = self.archivo.read_text().strip() if self.archivo.exists() else ""
        if not tok:
            return False, self.motivo
        bien, m = self._verificar(tok)
        return (True, "") if bien else (False, m)

    def chequear(self, ruta="/chequeo"):
        cuerpo = json.dumps({"codigo": self.codigo, "huella": self.h}).encode()
        req = urllib.request.Request(SERVIDOR + ruta, data=cuerpo, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                j = json.loads(r.read())
        except urllib.error.HTTPError as e:
            try:
                j = json.loads(e.read())
            except Exception:
                j = {}
            if e.code in (403, 409):          # cortada u otro servidor: se borra el permiso
                self.archivo.unlink(missing_ok=True)
                self.motivo = j.get("error", "La licencia no está activa.")
            return False
        except Exception:
            return False                       # sin internet: vale el último permiso hasta que venza
        if j.get("ok") and j.get("token"):
            self.archivo.parent.mkdir(parents=True, exist_ok=True)
            self.archivo.write_text(j["token"])
            return True
        return False

    def vigilar(self):
        def bucle():
            while True:
                self.chequear()
                time.sleep(CADA)
        threading.Thread(target=bucle, daemon=True).start()
