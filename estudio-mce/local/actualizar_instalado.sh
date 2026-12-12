#!/usr/bin/env bash
# Actualiza un editor YA INSTALADO en esta compu con lo último de la PC (sin reinstalar todo):
# respaldo -> copia app + CapCut + web + recepcion del motor -> librerías nuevas -> rutas.
# Uso: bash actualizar_instalado.sh C:/TuEditorPrueba
set -euo pipefail
R="$1"; A="$R/opt/editor-consciente"; S="$HOME/herramientas/editor-consciente"; F=$(date +%Y%m%d-%H%M)
if grep -l '"estado": "trabajando"' "$A"/trabajos/*/estado.json 2>/dev/null; then echo "FRENO: hay un video procesandose"; exit 1; fi
B="$R/_respaldos/$F"; mkdir -p "$B/motor"
cp -r "$A/servidor.py" "$A/formatos_ia.py" "$A/recursos.py" "$A/armar_e3_plan.py" "$A/web" "$B/"
cp "$R/opt/creativos/edicion/recepcion.py" "$B/motor/"
echo "· respaldo en $B"
cp "$S/servidor.py" "$S/formatos_ia.py" "$S/recursos.py" "$S/armar_e3_plan.py" "$S/transcripcion.py" "$A/"
cp -r "$S/capcut" "$A/"
cp -r "$S/web/." "$A/web/"
cp "$S/motor/recepcion.py" "$R/opt/creativos/edicion/recepcion.py"
cp "$S/local/ajustar_rutas.py" "$R/"
echo "· app copiada"
"$HOME/.local/bin/uv" pip install --quiet --python "$R/venv/Scripts/python.exe" pyautogui pywinauto yt-dlp
echo "· librerias: robot de CapCut + musica desde un link"
"$R/venv/Scripts/python.exe" "$R/ajustar_rutas.py" "$R"
echo "· listo (reiniciar el editor)"
