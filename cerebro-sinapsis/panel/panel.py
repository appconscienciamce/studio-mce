#!/usr/bin/env python3
"""panel.py — el panel de SINAPSIS en el servidor del dueño (solo biblioteca estándar).

Muestra cómo va todo y deja operar con botones: piezas editadas (Anunciar), números de los anuncios,
propuestas para aprobar, actividad del piloto, reglas y conexión con Meta. Cada sección aparece solo si
el dueño tiene esa herramienta instalada.

USO (desde la carpeta del cerebro, ej. ~/sinapsis):
  python3 .sinapsis/panel/panel.py clave        # elegir o cambiar la contraseña del panel
  python3 .sinapsis/panel/panel.py              # levantar el panel en 127.0.0.1:8890
Se publica con HTTPS detrás de Caddy (conocimiento/04-servidor-propio.md). Nunca se expone el puerto directo.

Seguridad: contraseña con PBKDF2 (nunca guardada en claro), sesión en cookie HttpOnly + SameSite=Strict,
toda acción exige la cabecera X-Sinapsis, límite de intentos de entrada, y nada del token de Meta sale
del servidor (el panel solo muestra si está conectado).
"""
import contextlib, getpass, hashlib, hmac, io, json, mimetypes, os, re, secrets, shutil, sys, threading, time
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

AQUI = Path(__file__).resolve().parent                    # <cerebro>/.sinapsis/panel
CEREBRO = Path(os.environ.get("SINAPSIS_CEREBRO", AQUI.parent.parent))
SINAPSIS = CEREBRO / ".sinapsis"
CFG = SINAPSIS / "panel.json"
PUERTO = int(os.environ.get("PANEL_PUERTO", "8890"))
os.environ["SINAPSIS_CEREBRO"] = str(CEREBRO)

MEDIOS = {".mp4", ".mov", ".m4v", ".jpg", ".jpeg", ".png"}
sesiones = {}                    # token -> vence (epoch)
intentos = []                    # epochs de intentos fallidos
trabajos = {}                    # id -> {estado, salida, titulo}
candado_meta = threading.Lock()  # una operación contra Meta a la vez (ritmo seguro)
cache_numeros = {"t": 0, "datos": None}


# ───────────────────────────── contraseña ─────────────────────────────

def hash_clave(clave, sal=None):
    sal = sal or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), 200_000).hex()
    return sal, h


def cmd_clave():
    c1 = getpass.getpass("Contraseña nueva para el panel (mínimo 10 caracteres): ")
    if len(c1) < 10:
        sys.exit("Muy corta: usá al menos 10 caracteres.")
    if getpass.getpass("Repetila: ") != c1:
        sys.exit("No coinciden.")
    sal, h = hash_clave(c1)
    SINAPSIS.mkdir(parents=True, exist_ok=True)
    CFG.write_text(json.dumps({"sal": sal, "hash": h}))
    try:
        os.chmod(CFG, 0o600)
    except OSError:
        pass
    print("Listo. Las sesiones abiertas se cierran al reiniciar el panel.")


def clave_ok(clave):
    try:
        cfg = json.loads(CFG.read_text())
    except (OSError, ValueError):
        return False
    return hmac.compare_digest(hash_clave(clave, cfg["sal"])[1], cfg["hash"])


# ───────────────────────────── piloto (si está instalado) ─────────────────────────────

def piloto():
    ruta = SINAPSIS / "pack-anuncios" / "piloto.py"
    if not ruta.exists():
        return None
    if "piloto" not in sys.modules:
        import importlib.util
        spec = importlib.util.spec_from_file_location("piloto", ruta)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        sys.modules["piloto"] = mod
    return sys.modules["piloto"]


def correr(fn, *args):
    """Ejecuta una función del piloto capturando lo que imprime. Devuelve (ok, texto)."""
    buf = io.StringIO()
    ok = True
    with contextlib.redirect_stdout(buf):
        try:
            fn(*args)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(str(e.code))
                ok = False
        except Exception as e:                       # nunca tumbar el panel
            print(f"Error inesperado: {e}")
            ok = False
    return ok, buf.getvalue().strip()


def en_segundo_plano(titulo, fn, *args):
    tid = secrets.token_hex(6)
    trabajos[tid] = {"estado": "corriendo", "salida": "", "titulo": titulo, "t": time.time()}

    def tarea():
        with candado_meta:
            ok, txt = correr(fn, *args)
        trabajos[tid].update(estado="ok" if ok else "error", salida=txt)
        cache_numeros["t"] = 0
    threading.Thread(target=tarea, daemon=True).start()
    return tid


def ns(**k):
    return argparse.Namespace(**k)


# ───────────────────────────── datos para las pantallas ─────────────────────────────

def leer(p, defecto=""):
    try:
        return Path(p).read_text(encoding="utf-8")
    except OSError:
        return defecto


def leer_json(p, defecto):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return defecto


def piezas():
    carpeta = CEREBRO / "editados"
    cargados = leer_json(CEREBRO / "anuncios" / "cargados.json", {})
    lista = []
    if carpeta.exists():
        for f in sorted(carpeta.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            if f.suffix.lower() in MEDIOS:
                c = cargados.get(f.name)
                lista.append({"nombre": f.name, "tipo": "video" if f.suffix.lower() in {".mp4", ".mov", ".m4v"} else "imagen",
                              "peso": (f"{f.stat().st_size / 1e6:.1f} MB" if f.stat().st_size >= 1e5
                                       else f"{f.stat().st_size // 1000} KB"),
                              "fecha": time.strftime("%Y-%m-%d", time.localtime(f.stat().st_mtime)),
                              "anuncio": ({"estado": c.get("estado"), "regla": c.get("regla"), "fecha": c.get("fecha")}
                                          if c else None)})
    return lista


def estado():
    p = piloto()
    d = {"version": leer(SINAPSIS / "version.txt", "?").strip(), "marca": marca(),
         "modulos": {"anuncios": bool(p), "orbita": (CEREBRO / "conocimiento" / "pack-orbita").exists()},
         "piezas": piezas(), "hoy": time.strftime("%Y-%m-%d")}
    if p:
        con = leer_json(SINAPSIS / "meta.json", {})
        d["conexion"] = {"conectado": bool(con.get("token")), "cuenta": con.get("cuenta"), "pagina": con.get("pagina"),
                         "pixel": con.get("pixel"), "instagram": con.get("instagram"),
                         "telegram": bool(con.get("telegram_token") and con.get("telegram_chat"))}
        d["activos"] = p.activos() if hasattr(p, "activos") else {"cuentas": [], "paginas": []}
        try:
            reglas = p.leer_reglas()
        except SystemExit:
            reglas = []
        d["reglas"] = [dict({k: v for k, v in r.items() if not k.startswith("_") or k in ("_archivo", "_calculado")},
                            id=Path(r["_archivo"]).stem) for r in reglas]
        d["propuestas"] = [x for x in p.cargar_propuestas() if x.get("estado") == "espera"]
        d["registro"] = leer(CEREBRO / "anuncios" / "registro.md").strip().splitlines()[-40:][::-1]
        d["aprendizajes"] = [l for l in leer(CEREBRO / "aprendizajes" / "anuncios.md").splitlines()
                             if l.startswith("- ")][-20:][::-1]
        d["ventas"] = [l for l in leer(CEREBRO / "anuncios" / "ventas.md").splitlines() if l.startswith("- ")][-10:][::-1]
    return d


def marca():
    texto = leer(CEREBRO / "CLAUDE.md")
    m = re.search(r"(?im)^\s*[-*]?\s*\**marca\**\s*:\s*(.+)$", texto)
    return (m.group(1).strip(" *") if m else "Tu marca")[:40]


def numeros():
    """Números de cada regla (gasto y eventos de hoy y 7 días). Cache de 15 min para cuidar el ritmo con Meta."""
    p = piloto()
    if not p or not leer_json(SINAPSIS / "meta.json", {}).get("token"):
        return []
    if cache_numeros["datos"] is not None and time.time() - cache_numeros["t"] < 900:
        return cache_numeros["datos"]
    filas = []
    with candado_meta:
        try:
            reglas = p.leer_reglas()
        except SystemExit:
            reglas = []
        for r in reglas:
            camp = r.get("campana") or ""
            if not re.fullmatch(r"\d{6,}", camp):
                filas.append({"nombre": r.get("nombre"), "error": "falta el número de campaña en las reglas"})
                continue
            try:
                semana = p.insights(camp, "last_7d")
                hoy = p.insights(camp, "today")
            except SystemExit as e:
                filas.append({"nombre": r.get("nombre"), "error": str(e.code)[:160]})
                continue
            ev = r.get("evento")
            g7 = sum(float(f.get("spend", 0)) for f in semana.values())
            e7 = sum(p.contar(f, ev) for f in semana.values())
            filas.append({"nombre": r.get("nombre"), "evento": ev, "objetivo": r.get("objetivo"),
                          "gasto_hoy": round(sum(float(f.get("spend", 0)) for f in hoy.values()), 2),
                          "gasto_7d": round(g7, 2), "eventos_7d": e7,
                          "costo_evento": round(g7 / e7, 2) if e7 else None,
                          "costo_maximo": r.get("costo_maximo_evento_usd"), "techo": r.get("techo_diario_usd"),
                          "conjuntos": len(semana), "cuenta": r.get("cuenta")})
    cache_numeros.update(t=time.time(), datos=filas)
    return filas


# ───────────────────────────── acciones ─────────────────────────────

def accion(ruta, datos):
    p = piloto()
    if ruta == "/api/conectar":
        if not p:
            return 400, {"error": "El piloto de anuncios no está instalado."}
        p.guardar_conexion({k: str(datos.get(k, "")) for k in
                            ("token", "cuenta", "pagina", "pixel", "instagram", "telegram_token", "telegram_chat")})
        cache_numeros["t"] = 0
        with candado_meta:
            res = p.comprobar()
        return 200, {"chequeo": [{"ok": ok, "texto": t} for ok, t in res]}
    if ruta == "/api/descubrir":
        with candado_meta:
            ok, txt = correr(p.descubrir)
        return (200 if ok else 400), ({"activos": p.activos()} if ok else {"error": txt or "No pude leer tus cuentas."})
    if ruta == "/api/asignar":
        regla = Path(str(datos.get("regla") or "")).name
        vals = {k: str(datos.get(k) or "") for k in ("cuenta", "pagina", "pixel", "instagram") if k in datos}
        ok, txt = correr(p.asignar, regla, vals)
        cache_numeros["t"] = 0
        return (200 if ok else 400), ({"ok": True} if ok else {"error": txt})
    if ruta == "/api/comprobar":
        with candado_meta:
            return 200, {"chequeo": [{"ok": ok, "texto": t} for ok, t in p.comprobar()]}
    if ruta == "/api/revisar":
        aplicar = bool(datos.get("aplicar"))
        tid = en_segundo_plano("Revisión" + (" (aplicando)" if aplicar else " (simulacro)"),
                               p.cmd_revisar, ns(nombre=None, aplicar=aplicar))
        return 200, {"trabajo": tid}
    if ruta in ("/api/aprobar", "/api/rechazar"):
        n = int(datos.get("n", 0))
        with candado_meta:
            ok, txt = correr(p.cmd_aprobar, ns(n=n), ruta == "/api/rechazar")
        cache_numeros["t"] = 0
        return (200 if ok else 400), {"salida": txt}
    if ruta == "/api/anunciar":
        regla = str(datos.get("regla") or "")
        elegidas = [Path(x).name for x in datos.get("piezas", [])]
        if not regla or not elegidas:
            return 400, {"error": "Elegí al menos una pieza y el producto."}
        cola = CEREBRO / "anuncios" / "cola" / regla
        cola.mkdir(parents=True, exist_ok=True)
        for x in elegidas:
            src = CEREBRO / "editados" / x
            if src.exists() and not (cola / x).exists():
                shutil.copy2(src, cola / x)
        tid = en_segundo_plano("Anunciar" + (" (cargando)" if datos.get("aplicar") else " (simulacro)"),
                               p.cmd_cargar, ns(carpeta=str(cola), nombre=regla, aplicar=bool(datos.get("aplicar")),
                                                prender=bool(datos.get("prender")), cuantos=None))
        return 200, {"trabajo": tid}
    if ruta == "/api/venta":
        ok, txt = correr(p.cmd_venta, ns(nombre=str(datos.get("regla")), monto=float(datos.get("monto") or 0),
                                         nota=[str(datos.get("nota", ""))]))
        return (200 if ok else 400), {"salida": txt}
    return 404, {"error": "acción desconocida"}


# ───────────────────────────── servidor ─────────────────────────────

class Panel(BaseHTTPRequestHandler):
    server_version = "Sinapsis"

    def log_message(self, *a):
        pass

    def _sesion(self):
        m = re.search(r"sinapsis=([a-f0-9]{64})", self.headers.get("Cookie", ""))
        if m and sesiones.get(m.group(1), 0) > time.time():
            sesiones[m.group(1)] = time.time() + 12 * 3600
            return m.group(1)
        return None

    def _json(self, codigo, obj, cookie=None):
        cuerpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if cookie is not None:
            seguro = "; Secure" if self.headers.get("X-Forwarded-Proto") == "https" else ""
            self.send_header("Set-Cookie", f"sinapsis={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age=43200{seguro}")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _archivo(self, ruta, tipo=None):
        datos = Path(ruta).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", tipo or mimetypes.guess_type(str(ruta))[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; media-src 'self'; "
                         "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
                         "script-src 'self' 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        ruta = urlparse(self.path).path
        if ruta in ("/", "/index.html"):
            return self._archivo(AQUI / "panel.html", "text/html; charset=utf-8")
        if ruta == "/logo.svg":
            return self._archivo(AQUI / "logo.svg", "image/svg+xml")
        if not self._sesion():
            return self._json(401, {"error": "entrá con tu contraseña"})
        if ruta == "/api/estado":
            return self._json(200, estado())
        if ruta == "/api/numeros":
            return self._json(200, {"filas": numeros(), "hace_min": int((time.time() - cache_numeros["t"]) / 60)})
        if ruta.startswith("/api/trabajo/"):
            t = trabajos.get(ruta.rsplit("/", 1)[-1])
            return self._json(200 if t else 404, t or {"error": "no existe"})
        if ruta.startswith("/pieza/"):
            nombre = Path(unquote(ruta[len("/pieza/"):])).name           # sin carpetas: nada fuera de editados/
            f = CEREBRO / "editados" / nombre
            if f.suffix.lower() in MEDIOS and f.exists():
                return self._archivo(f)
        self._json(404, {"error": "no encontrado"})

    def do_POST(self):
        ruta = urlparse(self.path).path
        if self.headers.get("X-Sinapsis") != "1":
            return self._json(403, {"error": "pedido no válido"})
        largo = min(int(self.headers.get("Content-Length") or 0), 64_000)
        try:
            datos = json.loads(self.rfile.read(largo) or b"{}")
        except ValueError:
            return self._json(400, {"error": "datos no válidos"})
        if ruta == "/api/entrar":
            ahora = time.time()
            intentos[:] = [t for t in intentos if ahora - t < 300]
            if len(intentos) >= 8:
                return self._json(429, {"error": "Demasiados intentos. Esperá 5 minutos."})
            if not CFG.exists():
                return self._json(400, {"error": "Falta crear la contraseña: python3 .sinapsis/panel/panel.py clave"})
            if not clave_ok(str(datos.get("clave", ""))):
                intentos.append(ahora)
                time.sleep(1)
                return self._json(401, {"error": "Contraseña incorrecta."})
            tok = secrets.token_hex(32)
            sesiones[tok] = ahora + 12 * 3600
            return self._json(200, {"ok": True}, cookie=tok)
        tok = self._sesion()
        if not tok:
            return self._json(401, {"error": "entrá con tu contraseña"})
        if ruta == "/api/salir":
            sesiones.pop(tok, None)
            return self._json(200, {"ok": True}, cookie="")
        try:
            codigo, obj = accion(ruta, datos)
        except Exception as e:
            codigo, obj = 500, {"error": f"No se pudo: {e}"}
        self._json(codigo, obj)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "clave":
        return cmd_clave()
    if not CFG.exists():
        print("Primero elegí la contraseña:  python3 .sinapsis/panel/panel.py clave")
    srv = ThreadingHTTPServer(("127.0.0.1", PUERTO), Panel)
    print(f"Panel de SINAPSIS en http://127.0.0.1:{PUERTO}  (cerebro: {CEREBRO})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
