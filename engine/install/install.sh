#!/bin/sh
# studio-engine local mode installer for macOS and Linux (no Docker). One command:
#   curl -LsSf https://raw.githubusercontent.com/appconscienciamce/studio-mce/<tag>/engine/install/install.sh | sh
# Options (environment):
#   STUDIO_ENGINE_SOURCE  a local engine/ folder (CI, development) instead of downloading the tagged release
#   STUDIO_ENGINE_REF     tag to download (default below, with its sha256 pinned here)
#   STUDIO_ENGINE_SHA256  sha256 of that tag's source archive (needed only for a tag other than the default)
#   STUDIO_ENGINE_ML=0    skip transcription and gaze detection (smaller install)
#   STUDIO_ENGINE_DATA_DIR  where everything goes (default: per-user data folder)
# What it does: gets a pinned uv (sha256 checked), a private Python 3.12, installs the hashed locks with
# --require-hashes, writes the `studio-engine` launcher in ~/.local/bin, then runs `studio-engine setup`
# (downloads the pinned ffmpeg, checks it and runs the selftest). Models download on first use.
set -eu

REPO="appconscienciamce/studio-mce"
DEFAULT_REF="studio-engine-v0.4.1"
# sha256 of GitHub's source archive of DEFAULT_REF, written in the commit after the tag (an archive cannot hold it).
DEFAULT_SHA256="af08b36a939ce4e41aa2f8d181d9ad0ccba0bebab1179a5c2222f8085fafa2e6"
REF="${STUDIO_ENGINE_REF:-$DEFAULT_REF}"
UV_VERSION="0.9.18"
ML="${STUDIO_ENGINE_ML:-1}"
GAZE="$ML"

say() { printf 'studio-engine: %s\n' "$1" >&2; }
fail() { say "$1"; exit 1; }

case "$(uname -s)" in
  Darwin) DATA="${STUDIO_ENGINE_DATA_DIR:-$HOME/Library/Application Support/studio-engine}" ;;
  Linux) DATA="${STUDIO_ENGINE_DATA_DIR:-${XDG_DATA_HOME:-$HOME/.local/share}/studio-engine}" ;;
  *) fail "this installer is for macOS and Linux; on Windows use install.ps1" ;;
esac
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) UV_ASSET="uv-aarch64-apple-darwin.tar.gz"
    UV_SHA="dc3bee4abbb3bac267a3985a23ea7617d19d41ff381dbaf560ba415ad65af68f" ;;
  Darwin-x86_64) UV_ASSET="uv-x86_64-apple-darwin.tar.gz"
    UV_SHA="f86836c637333c65bbc7902acc9c49888eef9fbd15dccbc1946b10e30b041073"
    # onnxruntime and mediapipe publish no macOS Intel build: the base engine only, without transcription or gaze.
    [ "$ML" = 1 ] && say "macOS Intel: installing without local transcription and gaze detection"
    ML=0 GAZE=0 ;;
  Linux-x86_64) UV_ASSET="uv-x86_64-unknown-linux-gnu.tar.gz"
    UV_SHA="c2def3db178ade63933fa15ffc96e882c196ce53e06173dcee05b36c5f6f68f5" ;;
  Linux-aarch64|Linux-arm64) UV_ASSET="uv-aarch64-unknown-linux-gnu.tar.gz"
    UV_SHA="f8e23ec786b18660ade6b033b6191b7e9c283c872eeb8c4531d56a873decf160" ;;
  *) fail "unsupported machine: $(uname -s) $(uname -m)" ;;
esac

sha256() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi
}
fetch() { curl --proto '=https' --tlsv1.2 -fsSL --retry 3 -o "$2" "$1"; }

mkdir -p "$DATA"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# 1. uv, pinned and checked.
UV="$DATA/bin/uv"
if [ ! -x "$UV" ] || [ "$("$UV" --version 2>/dev/null | cut -d' ' -f2)" != "$UV_VERSION" ]; then
  say "getting uv $UV_VERSION"
  fetch "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/$UV_ASSET" "$TMP/uv.tar.gz"
  [ "$(sha256 "$TMP/uv.tar.gz")" = "$UV_SHA" ] || fail "uv download does not match its checksum"
  mkdir -p "$DATA/bin"
  tar -xzf "$TMP/uv.tar.gz" -C "$TMP"
  cp "$TMP/${UV_ASSET%.tar.gz}/uv" "$UV"
  chmod 755 "$UV"
fi

# 2. The engine source: a local folder or the tagged release of this repo.
if [ -n "${STUDIO_ENGINE_SOURCE:-}" ]; then
  SRC="$STUDIO_ENGINE_SOURCE"
else
  # Only a pinned download: the sha256 of that tag's source archive must be given (the one-command Studio
  # installer passes a local folder instead, from its own checked release archive).
  WANT="${STUDIO_ENGINE_SHA256:-}"
  [ -n "$WANT" ] || [ "$REF" != "$DEFAULT_REF" ] || WANT="$DEFAULT_SHA256"
  printf '%s' "$WANT" | grep -Eq '^[0-9a-f]{64}$' || fail "set STUDIO_ENGINE_SOURCE, or STUDIO_ENGINE_SHA256 for $REF"
  say "getting studio-engine $REF"
  fetch "https://github.com/$REPO/archive/refs/tags/$REF.tar.gz" "$TMP/src.tar.gz"
  [ "$(sha256 "$TMP/src.tar.gz")" = "$WANT" ] || fail "the engine source does not match its checksum"
  mkdir "$TMP/src"
  tar -xzf "$TMP/src.tar.gz" -C "$TMP/src" --strip-components 1
  SRC="$TMP/src/engine"
fi
[ -f "$SRC/pyproject.toml" ] && [ -f "$SRC/requirements.lock" ] || fail "engine source not found"

# 3. Private Python 3.12 and the locked dependencies (hashes required, no resolver at install time).
export UV_PYTHON_INSTALL_DIR="$DATA/python"
VENV="$DATA/venv"
say "installing Python 3.12 and dependencies"
"$UV" python install 3.12 >/dev/null
rm -rf "$VENV"
"$UV" venv --quiet --python 3.12 "$VENV"
set -- -r "$SRC/requirements.lock"
[ "$ML" = "1" ] && set -- "$@" -r "$SRC/requirements-ml.lock"
"$UV" pip install --quiet --python "$VENV/bin/python" --require-hashes --no-deps --only-binary :all: "$@"
# The engine is plain Python: copied as is (like the image), so nothing is built or fetched unhashed.
rm -rf "$DATA/app"
mkdir -p "$DATA/app"
cp -R "$SRC/studio_engine" "$DATA/app/studio_engine"
find "$DATA/app" -name '__pycache__' -prune -exec rm -rf {} +

# 4. Launcher: the same CLI and contract as the container, in local mode.
BIN="$HOME/.local/bin"
mkdir -p "$BIN"
LAUNCHER="$BIN/studio-engine"
cat > "$LAUNCHER" <<EOF
#!/bin/sh
export STUDIO_ENGINE_MODE=local
export STUDIO_ENGINE_DATA_DIR="$DATA"
export STUDIO_ENGINE_LOCAL_TRANSCRIPTION="\${STUDIO_ENGINE_LOCAL_TRANSCRIPTION:-$ML}"
export STUDIO_ENGINE_GAZE_DETECTION="\${STUDIO_ENGINE_GAZE_DETECTION:-$GAZE}"
export MPLCONFIGDIR="$DATA/tmp/matplotlib"
export PYTHONPATH="$DATA/app"
exec "$VENV/bin/python" -P -m studio_engine "\$@"
EOF
chmod 755 "$LAUNCHER"
VERSION="$("$LAUNCHER" --version)"
printf '{"launcher": "%s", "data": "%s", "version": "%s", "ml": %s}\n' "$LAUNCHER" "$DATA" "$VERSION" \
  "$([ "$ML" = "1" ] && echo true || echo false)" > "$DATA/engine.json"

# 5. ffmpeg (pinned, checked) and the selftest.
say "preparing ffmpeg and running the selftest"
"$LAUNCHER" setup
say "ready: $LAUNCHER ($VERSION)"
case ":$PATH:" in *":$BIN:"*) ;; *) say "add $BIN to your PATH to call studio-engine by name" ;; esac
