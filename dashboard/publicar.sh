#!/bin/bash
# Publica SINAPSIS: sube la app al VPS y marca una version nueva (las pestañas abiertas muestran "Actualizar").
set -e
cd "$(dirname "$0")"
node -e "new Function(require('fs').readFileSync('app.js','utf8'))"
V=$(date +%Y%m%d%H%M%S)
sed -i -E "s#app\.js\?v=[0-9a-z]+#app.js?v=$V#" index.html
echo "$V" > version.txt
scp -q -i ~/.ssh/tu_llave_vps index.html app.js carta.js textos.js logo.js logo.svg astronomy.browser.min.js pocketbase.umd.js version.txt root@TU_IP_VPS:/opt/sinapsis/pb_public/
echo "publicado version $V"
