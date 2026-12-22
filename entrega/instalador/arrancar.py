"""Abre Studio MCE (la copia instalada con instalar/instalar.py) en el navegador: http://127.0.0.1:8800
Uso:  python instalar/arrancar.py [--carpeta C:\\StudioMCE]
Para cortarlo: Ctrl+C en esta ventana."""
import argparse, os, pathlib, subprocess, sys

WIN = os.name == "nt"
DEF = pathlib.Path("C:/StudioMCE") if WIN else pathlib.Path.home() / "StudioMCE"
ap = argparse.ArgumentParser()
ap.add_argument("--carpeta", type=pathlib.Path, default=DEF)
R = ap.parse_args().carpeta.resolve()
PY = R / "venv" / ("Scripts/python.exe" if WIN else "bin/python")
if not PY.exists() or not (R / "arrancar_local.py").exists():
    sys.exit(f"No está instalado en {R}. Primero: python instalar/instalar.py")
print("Studio MCE en http://127.0.0.1:8800  (se abre solo en el navegador; Ctrl+C para cerrarlo)")
sys.exit(subprocess.call([str(PY), str(R / "arrancar_local.py")], cwd=R))
