#!/bin/bash
# ============================================================================================
#  TU EDITOR CONSCIENTE · by SINAPSIS — instalador para el servidor del cliente
#  Uso (en un servidor Ubuntu 22.04/24.04 NUEVO, como root):
#    curl -fsSL https://__LIC_HOST__/instalar.sh | sudo bash -s -- --codigo SNP-XXXX-XXXX-XXXX-XXXX [--dominio editor.tumarca.com]
#  Sin --dominio usa una dirección automática con la IP del servidor (<ip>.sslip.io).
#  Opciones de prueba: --sin-web (no instala Caddy/servicio; para probar en un contenedor)
# ============================================================================================
set -euo pipefail
LIC="https://__LIC_HOST__"
CODIGO=""; DOMINIO=""; SINWEB=0
while [ $# -gt 0 ]; do
  case "$1" in
    --codigo) CODIGO="${2^^}"; shift 2;;
    --dominio) DOMINIO="$2"; shift 2;;
    --sin-web) SINWEB=1; shift;;
    *) echo "Opción desconocida: $1"; exit 1;;
  esac
done
D=/opt/editor-consciente
paso () { echo; echo "==> $1"; }
falla () { echo; echo "XX  $1"; exit 1; }
[ "$(id -u)" = 0 ] || falla "Corré el instalador como root (con sudo)."
[[ "$CODIGO" =~ ^SNP(-[A-Z0-9]{4}){4}$ ]] || falla "Falta el código de licencia (--codigo SNP-XXXX-XXXX-XXXX-XXXX)."

HUELLA=$(printf '%s|%s' "$(cat /etc/machine-id 2>/dev/null)" "$(findmnt -no UUID / 2>/dev/null)" | sha256sum | cut -d' ' -f1)

paso "1/7 Activando tu licencia"
command -v curl >/dev/null || { apt-get update -q && apt-get install -y -q curl ca-certificates; }
R=$(curl -s -X POST "$LIC/activar" -H 'Content-Type: application/json' \
     -d "{\"codigo\":\"$CODIGO\",\"huella\":\"$HUELLA\",\"dominio\":\"$DOMINIO\"}")
echo "$R" | grep -q '"ok":true' || falla "$(echo "$R" | sed -E 's/.*"error":"([^"]*)".*/\1/')"
TOKEN=$(echo "$R" | sed -E 's/.*"token":"([^"]*)".*/\1/')
echo "    Licencia activada para este servidor."

paso "2/7 Instalando programas base (ffmpeg, fuentes, herramientas)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q ffmpeg fontconfig ca-certificates curl tar util-linux >/dev/null

paso "3/7 Bajando Tu Editor Consciente"
mkdir -p $D/datos $D/trabajos
curl -sf -X POST "$LIC/paquete" -H 'Content-Type: application/json' \
     -d "{\"codigo\":\"$CODIGO\",\"huella\":\"$HUELLA\"}" -o /tmp/editor-consciente.tgz || falla "No pude bajar el paquete."
tar xzf /tmp/editor-consciente.tgz -C $D && rm -f /tmp/editor-consciente.tgz
mkdir -p /usr/local/share/fonts/creativos /opt/creativos/edicion/modelos
cp $D/extras/fuentes/*.ttf /usr/local/share/fonts/creativos/ && fc-cache -f >/dev/null
cp $D/extras/modelos/face_landmarker.task /opt/creativos/edicion/modelos/
echo "$TOKEN" > $D/datos/licencia.token

paso "4/7 Instalando el motor de IA (versión de procesador; tarda unos minutos)"
export PATH=$HOME/.local/bin:$PATH
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
uv python install 3.12 >/dev/null
[ -x $D/venv/bin/python ] || uv venv -q $D/venv --python 3.12
uv pip install -q --python $D/venv/bin/python torch==2.8.0 torchaudio==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install -q --python $D/venv/bin/python whisperx==3.8.6 faster-whisper==1.2.1 mediapipe==1.2.3 opencv-python-headless numpy pillow \
     starlette uvicorn cryptography

paso "5/7 Bajando los modelos de voz (una sola vez)"
$D/venv/bin/python - <<'PY'
from faster_whisper import WhisperModel
WhisperModel("medium", device="cpu", compute_type="int8")
import whisperx
whisperx.load_align_model(language_code="es", device="cpu")
print("    modelos listos")
PY

paso "6/7 Configurando"
IP=$(curl -s -4 https://api.ipify.org || hostname -I | awk '{print $1}')
HOSTW=${DOMINIO:-$(echo "$IP" | tr . -).sslip.io}
cat > $D/config.json <<EOF
{"modo":"cliente","codigo":"$CODIGO","host":"$HOSTW","python":"$D/venv/bin/python","motor":"$D/motor","puerto":8800}
EOF
if [ ! -s $D/datos/llaves.json ]; then
  LLAVE="est_$($D/venv/bin/python -c 'import secrets;print(secrets.token_urlsafe(24))')"
  echo "{\"$LLAVE\":{\"alumno\":\"Dueño\",\"plan\":\"completo\",\"activa\":true,\"vence\":\"nunca\"}}" > $D/datos/llaves.json
  chmod 600 $D/datos/llaves.json
else
  LLAVE="(la que ya tenías)"
fi
chmod 600 $D/datos/licencia.token

if [ "$SINWEB" = 1 ]; then
  echo; echo "Instalado en modo prueba (sin web). Arrancar a mano: $D/venv/bin/python $D/arrancar.py"
  echo "Tu llave para entrar: $LLAVE"; exit 0
fi

paso "7/7 Publicando tu editor en https://$HOSTW"
cat > /etc/systemd/system/editor-consciente.service <<EOF
[Unit]
Description=Tu Editor Consciente (by SINAPSIS)
After=network.target
[Service]
WorkingDirectory=$D
ExecStart=$D/venv/bin/python $D/arrancar.py
Restart=always
Environment=PYTHONUNBUFFERED=1
[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload && systemctl enable -q --now editor-consciente
if ! command -v caddy >/dev/null; then
  apt-get install -y -q debian-keyring debian-archive-keyring apt-transport-https gnupg >/dev/null
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg --yes
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -q && apt-get install -y -q caddy >/dev/null
fi
grep -q "# editor-consciente" /etc/caddy/Caddyfile 2>/dev/null || cat >> /etc/caddy/Caddyfile <<EOF

# editor-consciente
$HOSTW {
	request_body {
		max_size 4GB
	}
	reverse_proxy 127.0.0.1:8800 {
		transport http {
			read_timeout 2h
			write_timeout 2h
		}
	}
}
EOF
systemctl reload caddy || systemctl restart caddy
command -v ufw >/dev/null && ufw status | grep -q active && { ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null; }

echo
echo "============================================================"
echo "  LISTO · Tu Editor Consciente está instalado"
echo "  Entrá en:        https://$HOSTW"
echo "  Tu llave:        $LLAVE"
echo "  (guardala: es la que se pega al entrar)"
echo "  Ícono para el escritorio de Windows: dentro de la app, abajo a la izquierda."
echo "============================================================"
