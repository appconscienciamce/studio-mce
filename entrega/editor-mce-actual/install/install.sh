#!/bin/sh
# Studio MCE, one command on macOS and Linux (no Docker, no administrator):
#   curl -fsSL https://raw.githubusercontent.com/appconscienciamce/studio-mce/<commit>/entrega/editor-mce-actual/install/install.sh | sh
# It downloads ONE pinned archive (the release below, checked against the sha256 written here), then:
#   1. studio-engine with its own Python 3.12, the pinned ffmpeg and the models (checksum-verified, before any video)
#   2. the editor with its own Python environment (hashed lockfile)
#   3. Node 22 (pinned, checked) and the animated-styles renderer with its pinned browser
#   4. starts the editor on 127.0.0.1:8800 and checks GET /api/version
# Options (environment):
#   STUDIO_HOME          install folder (default: ~/Library/Application Support/StudioMCE or ~/.local/share/studio-mce)
#   STUDIO_SOURCE        a local editor-mce-actual/ folder instead of the release archive (CI, development).
#                        Run from inside an unpacked archive (sh <folder>/install/install.sh), that folder is used
#                        on its own: an archive cannot carry its own sha256, and it was already verified when unpacked.
#   STUDIO_ENGINE_SOURCE a local engine/ folder (default: the studio-engine/ folder inside the archive)
#   STUDIO_ANIMATED=0    skip Node and the animated styles
#   STUDIO_NO_START=1    install only, do not start the editor
set -eu

RELEASE_REPO="appconscienciamce/studio-mce"
RELEASE_TAG="engine-v1.1.0"
RELEASE_ASSET="studio-engine-v1.1.0.tar.gz"
RELEASE_SHA256="c72ef700409c99b945b297f2db6b33ce06aa7e419c079d1f325c831622512f00"
UV_VERSION="0.9.18"
NODE_VERSION="22.24.0"

say() { printf 'studio-mce: %s\n' "$1" >&2; }
fail() { say "$1"; exit 1; }
sha256() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi
}
fetch() { curl --proto '=https' --tlsv1.2 -fsSL --retry 3 -o "$2" "$1"; }

case "$(uname -s)" in
  Darwin) HOME_DIR="${STUDIO_HOME:-$HOME/Library/Application Support/StudioMCE}" ;;
  Linux) HOME_DIR="${STUDIO_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/studio-mce}" ;;
  *) fail "this installer is for macOS and Linux; on Windows use install.ps1" ;;
esac
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) UV_ASSET="uv-aarch64-apple-darwin.tar.gz"
    UV_SHA="dc3bee4abbb3bac267a3985a23ea7617d19d41ff381dbaf560ba415ad65af68f"
    NODE_ASSET="node-v$NODE_VERSION-darwin-arm64.tar.gz"
    NODE_SHA="3c50870c74752340f1413be9b5005f1b1d71dbbe8e1a890a9425568614a75b5b" ;;
  Darwin-x86_64) UV_ASSET="uv-x86_64-apple-darwin.tar.gz"
    UV_SHA="f86836c637333c65bbc7902acc9c49888eef9fbd15dccbc1946b10e30b041073"
    NODE_ASSET="node-v$NODE_VERSION-darwin-x64.tar.gz"
    NODE_SHA="c31d8e8e0312aa534472f9bbc08745cc00df11ec32038a29a52c34a486478741" ;;
  Linux-x86_64) UV_ASSET="uv-x86_64-unknown-linux-gnu.tar.gz"
    UV_SHA="c2def3db178ade63933fa15ffc96e882c196ce53e06173dcee05b36c5f6f68f5"
    NODE_ASSET="node-v$NODE_VERSION-linux-x64.tar.gz"
    NODE_SHA="041b90ba23e6cdf953295aa9eb437e4eba1e161eb492d52b63c1860ae428a463" ;;
  Linux-aarch64|Linux-arm64) UV_ASSET="uv-aarch64-unknown-linux-gnu.tar.gz"
    UV_SHA="f8e23ec786b18660ade6b033b6191b7e9c283c872eeb8c4531d56a873decf160"
    NODE_ASSET="node-v$NODE_VERSION-linux-arm64.tar.gz"
    NODE_SHA="c43161714546e5d65752727747aa2cec49248b03429bc26d406a8c1b097cee85" ;;
  *) fail "unsupported machine: $(uname -s) $(uname -m)" ;;
esac

mkdir -p "$HOME_DIR"
chmod 700 "$HOME_DIR" 2>/dev/null || true
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
TOOLS="$HOME_DIR/herramientas"
mkdir -p "$TOOLS"

# 0. The code: a local folder, the unpacked archive this script sits in, or the pinned release archive.
HERE_SRC=""
case "$0" in
  */install/install.sh) [ -f "$0" ] && HERE_SRC="$(cd "$(dirname "$0")/.." && pwd)" ;;
esac
if [ -n "$HERE_SRC" ] && { [ ! -f "$HERE_SRC/servidor.py" ] || [ ! -d "$HERE_SRC/studio-engine" ]; }; then
  HERE_SRC=""                                              # a repo checkout: not an archive, the release is used
fi
if [ -n "${STUDIO_SOURCE:-}" ]; then
  SRC="$(cd "$STUDIO_SOURCE" && pwd)"
elif [ -n "$HERE_SRC" ]; then
  SRC="$HERE_SRC"
  say "installing from the unpacked archive in $SRC"
else
  printf '%s' "$RELEASE_SHA256" | grep -Eq '^[0-9a-f]{64}$' || fail "this installer is not pinned to a release yet"
  say "getting Studio MCE ($RELEASE_TAG)"
  fetch "https://github.com/$RELEASE_REPO/releases/download/$RELEASE_TAG/$RELEASE_ASSET" "$TMP/studio.tar.gz"
  [ "$(sha256 "$TMP/studio.tar.gz")" = "$RELEASE_SHA256" ] || fail "the download does not match its checksum"
  mkdir "$TMP/src"
  tar -xzf "$TMP/studio.tar.gz" -C "$TMP/src"
  SRC="$TMP/src/editor-mce-actual"
fi
[ -f "$SRC/servidor.py" ] || fail "editor source not found"
ENGINE_SRC="${STUDIO_ENGINE_SOURCE:-$SRC/studio-engine}"
[ -f "$ENGINE_SRC/install/install.sh" ] || fail "engine source not found"

# 1. uv, pinned and checked (it brings the private Python 3.12).
UV="$TOOLS/uv"
if [ ! -x "$UV" ] || [ "$("$UV" --version 2>/dev/null | cut -d' ' -f2)" != "$UV_VERSION" ]; then
  say "getting uv $UV_VERSION"
  fetch "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/$UV_ASSET" "$TMP/uv.tar.gz"
  [ "$(sha256 "$TMP/uv.tar.gz")" = "$UV_SHA" ] || fail "uv download does not match its checksum"
  tar -xzf "$TMP/uv.tar.gz" -C "$TMP"
  cp "$TMP/${UV_ASSET%.tar.gz}/uv" "$UV"
  chmod 755 "$UV"
fi

# 2. studio-engine inside STUDIO_HOME/motor, then its models before the first video (with progress).
say "installing studio-engine"
STUDIO_ENGINE_SOURCE="$ENGINE_SRC" STUDIO_ENGINE_DATA_DIR="$HOME_DIR/motor" sh "$ENGINE_SRC/install/install.sh"
ENGINE="$(sed -n 's/.*"launcher": *"\([^"]*\)".*/\1/p' "$HOME_DIR/motor/engine.json")"
[ -x "$ENGINE" ] || fail "studio-engine launcher not found"
say "downloading and checking the engine models (about 1.6 GB, once)"
"$ENGINE" setup --models
"$ENGINE" doctor >/dev/null || fail "studio-engine is not ready (run: studio-engine doctor)"

# 3. Python 3.12 for the editor (same pinned uv) and the editor itself.
# The editor reuses the private Python 3.12 the engine installer already placed (nothing downloaded twice).
export UV_PYTHON_INSTALL_DIR="$HOME_DIR/motor/python"
PY="$("$UV" python find --no-project --python-preference only-managed 3.12)"
say "installing the editor"
STUDIO_HOME="$HOME_DIR" "$PY" "$SRC/opt/estudio-ia/paquete/instalar.py" --source "$SRC"

# 4. Node 22 (pinned, checked) and the animated styles with their pinned browser.
if [ "${STUDIO_ANIMATED:-1}" = "1" ]; then
  NODE_DIR="$TOOLS/node"
  if [ ! -x "$NODE_DIR/bin/node" ] || [ "$("$NODE_DIR/bin/node" --version)" != "v$NODE_VERSION" ]; then
    say "getting Node $NODE_VERSION"
    fetch "https://nodejs.org/dist/v$NODE_VERSION/$NODE_ASSET" "$TMP/node.tar.gz"
    [ "$(sha256 "$TMP/node.tar.gz")" = "$NODE_SHA" ] || fail "Node download does not match its checksum"
    rm -rf "$NODE_DIR" && mkdir -p "$NODE_DIR"
    tar -xzf "$TMP/node.tar.gz" -C "$NODE_DIR" --strip-components 1
  fi
  PATH="$NODE_DIR/bin:$PATH" STUDIO_HOME="$HOME_DIR" "$HOME_DIR/venv/bin/python" \
    "$HOME_DIR/estudio-ia/paquete/animados.py" instalar
fi

# 5. A launcher and the editor running on 127.0.0.1.
BIN="$HOME/.local/bin"
mkdir -p "$BIN"
cat > "$BIN/studio-mce" <<EOF
#!/bin/sh
export STUDIO_HOME="$HOME_DIR"
exec "$HOME_DIR/venv/bin/python" "$HOME_DIR/editor/servidor.py" "\$@"
EOF
chmod 755 "$BIN/studio-mce"
STUDIO_HOME="$HOME_DIR" "$HOME_DIR/venv/bin/python" "$HOME_DIR/estudio-ia/paquete/chequeo.py" || fail "the check found something missing (see above)"
if [ "${STUDIO_NO_START:-0}" != "1" ]; then
  SETUP="$SRC/install/studio_setup.py"                       # in the release archive
  [ -f "$SETUP" ] || SETUP="$SRC/../../plugin/studio-mce/scripts/studio_setup.py"   # a repo checkout
  STUDIO_HOME="$HOME_DIR" "$HOME_DIR/venv/bin/python" "$SETUP" start \
    || fail "the editor did not start (see $HOME_DIR/servidor.log)"
fi
say "ready. Studio MCE lives in $HOME_DIR"
