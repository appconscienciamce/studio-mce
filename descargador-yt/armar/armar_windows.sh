#!/bin/bash
# Arma la versión portátil para Windows (carpeta "Descargador YT" con "Descargador YT.exe") y su .zip,
# desde una Mac. No necesita Windows.
# Necesita: uv y mingw-w64 (brew install uv mingw-w64). Antes: ./bajar_componentes.sh
#
# Cómo funciona en Windows: "Descargador YT.exe" es un lanzador chiquito (lanzador-windows/launcher.c)
# que abre app\runtime\pythonw.exe (Python portátil oficial) con app\descargador.py.
set -euo pipefail

AQUI="$(cd "$(dirname "$0")" && pwd)"
B="$AQUI/build"; DL="$B/dl"; SALIDA="$AQUI/salida"; W="$B/win"
OUT="$B/dist-win/Descargador YT"; A="$OUT/app"
mkdir -p "$SALIDA"
rm -rf "$W" "$B/dist-win" && mkdir -p "$W" "$A"/{bin,deno,whisper,runtime/Lib}

# 1. Lanzador .exe con ícono (compilado con mingw-w64)
(cd "$AQUI/lanzador-windows" \
  && x86_64-w64-mingw32-windres launcher.rc -O coff -o "$W/launcher.res" \
  && x86_64-w64-mingw32-gcc -O2 -s -municode -mwindows -DUNICODE -D_UNICODE \
       -o "$OUT/Descargador YT.exe" launcher.c "$W/launcher.res")

# 2. La app
cp "$AQUI/../app/descargador.py" "$AQUI/../app/ui.html" "$AQUI/../app/icono.ico" "$A/"

# 3. yt-dlp + ffmpeg (solo ffmpeg, ffprobe y sus DLL)
cp "$DL/yt-dlp.exe" "$DL/yt-dlp-version.txt" "$A/bin/"
unzip -oq "$DL/ffmpeg-win.zip" -d "$W/ffmpeg"
FF="$(ls -d "$W"/ffmpeg/*/bin)"
cp "$FF/ffmpeg.exe" "$FF/ffprobe.exe" "$FF"/*.dll "$A/bin/"
cp "$W"/ffmpeg/*/LICENSE.txt "$A/bin/LICENSE-ffmpeg.txt"

# 4. Deno
unzip -oq "$DL/deno-x86_64-pc-windows-msvc.zip" -d "$A/deno"

# 5. Python portátil + pywebview (y las DLL de Visual C++ que necesita whisper, del paquete msvc-runtime)
unzip -oq "$DL/python-embed.zip" -d "$A/runtime"
printf 'python313.zip\r\n.\r\nLib\\site-packages\r\nimport site\r\n' > "$A/runtime/python313._pth"
uv pip install -q --target "$A/runtime/Lib/site-packages" --python-platform x86_64-pc-windows-msvc \
  --python-version 3.13 --only-binary cffi,pythonnet,clr-loader "pywebview==6.2.1"
rm -rf "$A/runtime/Lib/site-packages/bin"
uv pip install -q --target "$W/vcrt" --python-platform x86_64-pc-windows-msvc --python-version 3.13 \
  --only-binary :all: "msvc-runtime==14.51.36231"

# 6. whisper (binarios oficiales; solo whisper-cli y lo que usa) + runtime de Visual C++
unzip -oq "$DL/whisper-bin-x64.zip" -d "$W/whisper"
R="$W/whisper/Release"
cp "$R/whisper-cli.exe" "$R/whisper.dll" "$R/ggml.dll" "$R/ggml-base.dll" "$R"/ggml-cpu-*.dll "$A/whisper/"
cp "$W"/vcrt/Scripts/{msvcp140.dll,vcomp140.dll,vcruntime140.dll,vcruntime140_1.dll} "$A/whisper/"

# 7. .pyc precompilados (arranca más rápido; no dependen de la fecha de los archivos)
uv python install cpython-3.13 > /dev/null
"$(uv python find cpython-3.13)" -I -m compileall -q --invalidation-mode unchecked-hash \
  "$A/runtime/Lib/site-packages" > /dev/null

# 8. El .zip para compartir (con el LEEME en formato Windows)
ZIP="$SALIDA/Descargador YT - Windows.zip"
python3 - "$B/dist-win/Descargador YT" "$AQUI/../instrucciones/leeme-win.txt" "$ZIP" <<'PY'
import os, sys, zipfile
src, leeme, dest = sys.argv[1:]
txt = open(leeme, encoding="utf-8").read().replace("\n", "\r\n")
if os.path.exists(dest):
    os.remove(dest)
with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(src):
        dirs.sort()
        for f in sorted(files):
            if f == ".DS_Store":
                continue
            p = os.path.join(root, f)
            z.write(p, os.path.join("Descargador YT", os.path.relpath(p, src)).replace(os.sep, "/"))
    z.writestr("Descargador YT/LEEME - Como instalar.txt", "﻿" + txt)
PY
echo "Listo: $ZIP"
