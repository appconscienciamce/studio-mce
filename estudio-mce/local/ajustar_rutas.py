"""Adapta las rutas del editor a ESTA compu (lo corre el instalador una vez, y de nuevo en cada actualización).
El motor se escribió para el servidor (/opt/...). Acá todo vive en la carpeta del editor (ej. C:\\TuEditor).
Se usan rutas SIN la letra del disco (/TuEditor/opt/...) porque ffmpeg confunde el ':' de 'C:' dentro de sus filtros.
Uso: python ajustar_rutas.py <carpeta_del_editor>"""
import os, pathlib, sys

raiz = pathlib.Path(sys.argv[1]).resolve()
sin_disco = raiz.as_posix()
if len(sin_disco) > 1 and sin_disco[1] == ":":
    sin_disco = sin_disco[2:]
py = (raiz / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")).as_posix()
py = py[2:] if len(py) > 1 and py[1] == ":" else py

CAMBIOS = [   # el orden importa: primero lo más específico
    ("/opt/creativos/venv-wx/bin/python", py),
    ("/opt/estudio-ia/venv/bin/python", py),
    ('"python3"', f'"{py}"'),
    ("/usr/local/share/fonts/creativos", f"{sin_disco}/fuentes"),
    ("/usr/share/fonts/truetype/noto/", f"{sin_disco}/fuentes/"),
    ("/opt/", f"{sin_disco}/opt/"),
]
import re
# En Windows las rutas traen barras invertidas (\\) y adentro de los filtros de video eso se rompe ("Unable to open ...").
# Se pasan a barras normales justo donde se arman esos filtros. Idempotente: no cambia lo ya arreglado.
BARRAS = [
    (re.compile(r"subtitles='\{(\w+)\}'"), r"subtitles='{str(\1).replace(chr(92), '/')}'"),
    (re.compile(r'"subtitles=\'" \+ (\w+) \+'), lambda x: '"subtitles=\'" + str(' + x.group(1) + ").replace(chr(92), '/') +"),
]
n = m = 0
for f in (raiz / "opt").rglob("*.py"):
    t = f.read_text(encoding="utf-8")
    nuevo = t
    if "# rutas-ajustadas" not in t:
        for a, b in CAMBIOS:
            nuevo = nuevo.replace(a, b)
        nuevo += "\n# rutas-ajustadas\n"; n += 1
    for rx, rep in BARRAS:
        nuevo, k = rx.subn(rep, nuevo); m += k
    if nuevo != t:
        f.write_text(nuevo, encoding="utf-8")
print(f"rutas ajustadas en {n} archivos, {m} filtros con barras arreglados (raíz {sin_disco})")
