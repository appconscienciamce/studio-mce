#!/bin/bash
# Arma "Descargador YT.app" para Mac y su .zip para compartir.
#   ./armar_mac.sh arm64     → Mac con chip Apple
#   ./armar_mac.sh x86_64    → Mac Intel (se puede armar desde una Mac con chip Apple, usa Rosetta)
# Necesita: Xcode Command Line Tools, cmake y uv (brew install cmake uv). Antes: ./bajar_componentes.sh
#
# Ojo: NO usar el Python ni los programas de Homebrew adentro de la app: Homebrew compila para la
# versión de macOS de la máquina donde se arma, y la app después no abre en Macs más viejas.
# Acá todo sirve desde macOS 12.
set -euo pipefail

ARCH="${1:-arm64}"
case "$ARCH" in
  arm64)  UVPY=cpython-3.13-macos-aarch64-none; RUN=(); FF=arm64; DENO=aarch64-apple-darwin; NOMBRE="chip Apple"
          WHISPER_OPTS=(-DGGML_METAL=ON -DGGML_METAL_EMBED_LIBRARY=ON) ;;
  x86_64) UVPY=cpython-3.13-macos-x86_64-none; RUN=(arch -x86_64); FF=amd64; DENO=x86_64-apple-darwin; NOMBRE="Intel"
          WHISPER_OPTS=(-DCMAKE_SYSTEM_PROCESSOR=x86_64 -DGGML_METAL=OFF -DGGML_AVX=ON -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON) ;;
  *) echo "Uso: $0 arm64|x86_64"; exit 1 ;;
esac

AQUI="$(cd "$(dirname "$0")" && pwd)"
B="$AQUI/build"; DL="$B/dl"; SALIDA="$AQUI/salida"
X="$B/mac-$ARCH"
mkdir -p "$B" "$SALIDA"
rm -rf "$X" && mkdir -p "$X"

# 1. whisper.cpp compilado estático para macOS 12+
if [ ! -d "$B/whisper-src" ]; then
  mkdir -p "$B/whisper-src" && tar -xzf "$DL/whisper-src.tar.gz" -C "$B/whisper-src" --strip-components=1
fi
cmake -S "$B/whisper-src" -B "$B/whisper-$ARCH" -Wno-dev -Wno-deprecated \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DWHISPER_BUILD_TESTS=OFF -DWHISPER_BUILD_EXAMPLES=ON \
  -DWHISPER_BUILD_SERVER=OFF -DWHISPER_SDL2=OFF -DWHISPER_CURL=OFF -DGGML_OPENMP=OFF -DGGML_NATIVE=OFF \
  -DGGML_BLAS=ON -DGGML_CCACHE=OFF -DCMAKE_OSX_DEPLOYMENT_TARGET=12.0 -DCMAKE_OSX_ARCHITECTURES="$ARCH" \
  "${WHISPER_OPTS[@]}" > /dev/null
cmake --build "$B/whisper-$ARCH" -j 8 --target whisper-cli > /dev/null
cp "$B/whisper-$ARCH/bin/whisper-cli" "$X/"

# 2. Programas que van adentro
unzip -oq "$DL/ffmpeg-mac-$FF.zip" -d "$X"
unzip -oq "$DL/ffprobe-mac-$FF.zip" -d "$X"
unzip -oq "$DL/deno-$DENO.zip" -d "$X"
cp "$DL/yt-dlp_macos" "$X/yt-dlp"
cp "$DL/yt-dlp-version.txt" "$X/"
chmod +x "$X"/yt-dlp "$X"/ffmpeg "$X"/ffprobe "$X"/deno "$X"/whisper-cli

# 3. Python 3.13 portable (uv) + PyInstaller + pywebview, de la misma arquitectura que la app
uv python install "$UVPY" > /dev/null
PY="$(uv python find "$UVPY")"
if [ ! -x "$B/venv-$ARCH/bin/python" ]; then
  ${RUN[@]+"${RUN[@]}"} "$PY" -m venv "$B/venv-$ARCH"
  ${RUN[@]+"${RUN[@]}"} "$B/venv-$ARCH/bin/python" -m pip install -q pyinstaller==6.22.3 pywebview==6.2.1
fi

# 4. La app
${RUN[@]+"${RUN[@]}"} env ARCH="$ARCH" XDIR="$X" "$B/venv-$ARCH/bin/pyinstaller" --noconfirm --clean \
  --distpath "$B/dist-$ARCH" --workpath "$B/work-$ARCH" "$AQUI/mac.spec" > "$B/pyinstaller-$ARCH.log" 2>&1
APPDIR="$B/dist-$ARCH/Descargador YT.app"
codesign --verify --deep --strict "$APPDIR"

# 5. El .zip para compartir (app + LEEME). ditto conserva los enlaces y la firma de la app.
E="$B/zip-mac-$ARCH"
rm -rf "$E" && mkdir -p "$E/Descargador YT"
ditto "$APPDIR" "$E/Descargador YT/Descargador YT.app"
ARCHTXT=$([ "$ARCH" = arm64 ] && echo "chip Apple (M1, M2, M3, M4…)" || echo "procesador Intel")
sed "s/__ARCH__/$ARCHTXT/" "$AQUI/../instrucciones/leeme-mac.txt" > "$E/Descargador YT/LEEME - Cómo instalar.txt"
ZIP="$SALIDA/Descargador YT - Mac ($NOMBRE).zip"
rm -f "$ZIP"
(cd "$E" && ditto -c -k --norsrc --noextattr --keepParent "Descargador YT" "$ZIP")
echo "Listo: $ZIP"
