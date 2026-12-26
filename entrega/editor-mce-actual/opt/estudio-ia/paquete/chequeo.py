"""Chequeo de salud de Studio MCE. Uso: python chequeo.py
Dice exactamente qué falta. Sale con código 0 si está todo listo para editar. No instala ni descarga nada."""
import os
import platform
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
for cand in (os.path.join(AQUI, "..", "..", "..", "studio_home.py"), os.path.join(AQUI, "..", "..", "editor", "studio_home.py")):
    if os.path.exists(cand):
        sys.path.insert(0, os.path.dirname(os.path.abspath(cand)))
        break
import studio_home as SH  # noqa: E402
import preflight  # noqa: E402
import pins  # noqa: E402
import origenes  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):      # consolas de Windows: que los acentos no rompan el programa
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

mal, avisos = [], []


def ok(t): print(f"  OK    {t}")
def falla(t, arreglo): print(f"  FALTA {t}  ->  {arreglo}"); mal.append(t)
def aviso(t): print(f"  OJO   {t}"); avisos.append(t)


SH.export_env()   # the engine's pinned media tool on PATH, like the server
print(f"Studio MCE · chequeo · {platform.system()} {platform.machine()} · carpeta {SH.HOME}")
version = open(os.path.join(AQUI, "VERSION")).read().strip() if os.path.exists(os.path.join(AQUI, "VERSION")) else "?"
print(f"  versión del motor: {version}")

for estado, nombre, accion in preflight.revisar(str(SH.HOME), minimo_gb=3):
    {"OK": lambda: ok(nombre), "FALTA": lambda: falla(nombre, accion), "OJO": lambda: aviso(nombre + (f" ({accion})" if accion else ""))}[estado]()

PY = str(SH.VENV / ("Scripts/python.exe" if SH.IS_WIN else "bin/python"))
if not os.path.exists(PY):
    falla("entorno de Studio MCE (venv)", "correr: python instalar.py")
else:
    r2 = subprocess.run([PY, "-c", "import faster_whisper, cv2, numpy, PIL, starlette, uvicorn, cryptography; print('ok')"],
                        capture_output=True, text=True)
    if r2.returncode: falla("librerías del editor", "correr de nuevo: python instalar.py")
    else: ok("librerías del editor (transcripción de respaldo, imagen y servidor local)")
    r4 = subprocess.run([PY, "-c", "import mediapipe"], capture_output=True, text=True)
    ok("detección de cara para encuadrar") if r4.returncode == 0 else aviso("sin detección de cara en esta compu: el video se encuadra al centro")
import engine_bridge  # noqa: E402
rep = engine_bridge.doctor(force=True)
if not rep:
    falla("motor de Studio (studio-engine)", "correr el instalador de Studio de nuevo")
else:
    ok(f"motor de Studio {rep.get('version', '?')}") if rep.get("ready") else falla("motor de Studio", "correr: studio-engine doctor")
    for nombre, clave in (("transcripción del motor", "transcription"), ("detección de mirada del motor", "gaze")):
        f = rep.get(clave) or {}
        if not f.get("enabled"): aviso(f"{nombre}: no disponible en esta compu (se usa la del editor)")
        elif f.get("modelInstalled") and f.get("ready"): ok(nombre)
        else: falla(nombre, "correr: studio-engine setup --models")
ok("ffmpeg del motor (versión fijada)") if SH.ffmpeg_dir() else aviso("ffmpeg: se usa el del sistema")
cara = SH.MOTOR / "modelos" / "face_landmarker.task"
ok("modelo de la cara") if cara.exists() and cara.stat().st_size > 1_000_000 else falla("modelo de la cara", "correr: python instalar.py")
hub = SH.hf_home() / "hub"
for repo in ("Systran--faster-whisper-medium", "Systran--faster-whisper-small"):
    pinned = (hub / f"models--{repo}" / "refs" / "main").exists()
    ok(f"modelo de voz {repo.split('--')[1]}") if pinned else falla(f"modelo de voz {repo.split('--')[1]}", "correr: python instalar.py")
df = SH.deepfilter_bin()
arch = pins.DF_ARCH.get((platform.system(), platform.machine()))
if os.path.exists(df) and arch and pins.sha256(df) != arch[1]:
    # never run a binary that is not the pinned release
    falla("limpiador de voz: el archivo no es el oficial (SHA-256 distinto), no se ejecuta", "borrar herramientas/deep-filter y correr: python instalar.py")
elif os.path.exists(df) and os.path.getsize(df) > 1_000_000:
    r3 = subprocess.run([df, "--version"], capture_output=True, text=True, timeout=30) if os.access(df, os.X_OK) or os.name == "nt" else None
    if r3 is not None and r3.returncode == 0: ok("limpiador de voz con IA")
    else: aviso("el limpiador de voz con IA no arranca en esta compu: se usa la limpieza simple (el video sale igual)")
else:
    aviso("sin limpiador de voz con IA: se usa la limpieza simple (para sumarlo: python instalar.py)")
ok("tipografías") if SH.FUENTES.is_dir() and any(f.endswith(".ttf") for f in os.listdir(SH.FUENTES)) else falla("tipografías", "volver a copiar el código con instalar.py --source")

# conexión con Business y opciones
cfg = SH.load_config()
if origenes.trusted_business(cfg) and cfg["device_token"]: ok("emparejado con MCE Business (estilos con IA disponibles)")
else: aviso("sin emparejar con MCE Business: por ahora solo estilos sin IA. Pedile a Claude: «Conectá Studio con Business»")
ok("token propio de esta instalación") if SH.TOKEN_FILE.exists() else aviso("el token se crea la primera vez que arranca el servidor")
if cfg["enable_hyperframes"]:
    ok("estilos animados instalados y probados") if SH.hyperframes_state() else falla("estilos animados", "correr: python animados.py instalar")
else:
    aviso("estilos animados apagados en esta compu (la prueba no se corrió o no salió)")

print()
if mal:
    print(f"RESULTADO: faltan {len(mal)} cosa(s). Arreglalas y volvé a correr el chequeo.")
    sys.exit(1)
print("RESULTADO: TODO LISTO para editar." + (f" ({len(avisos)} aviso/s arriba)" if avisos else ""))
