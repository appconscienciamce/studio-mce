#!/bin/bash
# Baja los programas que van adentro del Descargador (yt-dlp, ffmpeg, Deno, whisper.cpp, Python
# portátil para Windows) desde sus fuentes oficiales, a armar/build/dl.
# Si un archivo ya está bajado, no lo vuelve a bajar. Para actualizar, cambiá las versiones de abajo.
set -euo pipefail

YTDLP_VER=2026.12.06
DENO_VER=v2.9.9
WHISPER_VER=v1.9.6         # código fuente (se compila para Mac)
WHISPER_WIN_BUILD=b5907    # binarios oficiales para Windows
PY_WIN_VER=3.13.17         # Python "embeddable" de python.org para Windows

AQUI="$(cd "$(dirname "$0")" && pwd)"
DL="$AQUI/build/dl"
mkdir -p "$DL"
cd "$DL"

bajar() { # url archivo [sha256]
  if [ ! -s "$2" ]; then
    echo "Bajando $2…"
    curl -fL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2"
  fi
  if [ -n "${3:-}" ]; then
    echo "$3  $2" | shasum -a 256 -c - >/dev/null || { echo "ERROR: $2 no coincide con su sha256"; exit 1; }
  fi
}

# yt-dlp (se verifica contra la lista oficial de sha256 de esa versión)
GH=https://github.com
bajar "$GH/yt-dlp/yt-dlp/releases/download/$YTDLP_VER/SHA2-256SUMS" yt-dlp-SHA2-256SUMS
for f in yt-dlp_macos yt-dlp.exe; do
  bajar "$GH/yt-dlp/yt-dlp/releases/download/$YTDLP_VER/$f" "$f" "$(awk -v n="$f" '$2==n{print $1}' yt-dlp-SHA2-256SUMS)"
done

# Deno (yt-dlp lo usa para resolver el desafío en JavaScript de YouTube)
bajar "$GH/denoland/deno/releases/download/$DENO_VER/deno-aarch64-apple-darwin.zip" deno-aarch64-apple-darwin.zip 09a92f9c78ae8f6215631156dd5585f038aa81f9e20d185d6f8a7dcfe925e17f
bajar "$GH/denoland/deno/releases/download/$DENO_VER/deno-x86_64-apple-darwin.zip" deno-x86_64-apple-darwin.zip a9b39ef1fb1839eb3a5c37573f3967ce43be4ea0cc0592cacec7a924b2f9e6cb
bajar "$GH/denoland/deno/releases/download/$DENO_VER/deno-x86_64-pc-windows-msvc.zip" deno-x86_64-pc-windows-msvc.zip efdeb5d780faba02b4af2dddaaae6b360c188f97f0e43774df56e0240b7aeade

# whisper.cpp: código fuente (Mac) y binarios oficiales (Windows)
bajar "$GH/ggml-org/whisper.cpp/archive/refs/tags/$WHISPER_VER.tar.gz" whisper-src.tar.gz 7ab15dc88022d2425ad94dcffd8abbf1b6d7018089b4e48d6b40780738e0b445
bajar "$GH/ggml-org/whisper.cpp/releases/download/$WHISPER_WIN_BUILD/whisper-bin-x64.zip" whisper-bin-x64.zip ecca07b277d943e9b9f4712856a144b857271a6b333104e511e1988e80db582b

# ffmpeg. Mac: builds estáticos de Martin Riedl (sirven desde macOS 12). Windows: builds de yt-dlp.
for a in arm64 amd64; do
  for t in ffmpeg ffprobe; do
    bajar "https://ffmpeg.martin-riedl.de/redirect/latest/macos/$a/release/$t.zip" "$t-mac-$a.zip"
  done
done
bajar "$GH/yt-dlp/FFmpeg-Builds/releases/download/latest/checksums.sha256" ffmpeg-win-checksums.sha256
bajar "$GH/yt-dlp/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl-shared.zip" ffmpeg-win.zip \
  "$(awk '$2=="ffmpeg-master-latest-win64-gpl-shared.zip"{print $1}' ffmpeg-win-checksums.sha256)"

# Python portátil para Windows
bajar "https://www.python.org/ftp/python/$PY_WIN_VER/python-$PY_WIN_VER-embed-amd64.zip" python-embed.zip 9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38

printf "%s" "$YTDLP_VER" > yt-dlp-version.txt
echo "Listo: todo en $DL"
