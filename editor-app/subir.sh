#!/usr/bin/env bash
# Sube Tu Editor Consciente de la PC al VPS. La PC es la fuente: nunca editar a mano en el VPS.
# Uso: bash subir.sh            (respalda lo que hay en el VPS, sube, reinicia y prueba)
set -euo pipefail
cd "$(dirname "$0")"
K=(-i "$HOME/.ssh/tu_llave_vps"); VPS=root@TU_IP_VPS; D=/opt/editor-consciente
F=$(date +%Y%m%d-%H%M)

# no reiniciar en medio de una edición: el reinicio la manda de vuelta a cero o la rompe (pasó el 2026-12-10)
ACTIVOS=$(ssh "${K[@]}" $VPS "grep -l '\"estado\": \"trabajando\"' $D/trabajos/*/estado.json 2>/dev/null | wc -l")
if [ "$ACTIVOS" != "0" ] && [ "${FORZAR:-0}" != "1" ]; then
  echo "· FRENADO: hay $ACTIVOS video(s) editándose ahora. Esperá a que terminen (o FORZAR=1 bash subir.sh)."; exit 1
fi
python -m py_compile servidor.py formatos_ia.py armar_e3_plan.py licencia.py recursos.py motor/broll_reel.py motor/cine.py motor/editar_corto.py
echo "· respaldo en el VPS: $D/_respaldos/$F"
ssh "${K[@]}" $VPS "mkdir -p $D/_respaldos/$F/web && cp $D/{servidor.py,formatos_ia.py,armar_e3_plan.py,licencia.py} $D/_respaldos/$F/ && (cp $D/recursos.py $D/web/recursos.js $D/_respaldos/$F/ 2>/dev/null || true) && cp $D/web/index.html $D/web/extras.js $D/web/carruseles.js $D/web/logo.svg $D/_respaldos/$F/web/ && cp /opt/creativos/edicion/estilos/mecanicos.py /opt/creativos/broll_reel.py /opt/creativos/edicion/estilos/E5-cine/cine.py /opt/creativos/edicion/editar_corto.py $D/_respaldos/$F/"
scp -q "${K[@]}" servidor.py formatos_ia.py armar_e3_plan.py licencia.py recursos.py $VPS:$D/
scp -q "${K[@]}" web/index.html web/extras.js web/carruseles.js web/recursos.js web/musica.js web/ajustes.js web/estudio.js web/particulas.js web/logo.svg web/manifest.json web/sw.js web/icono-192.png web/icono-512.png web/icono.ico $VPS:$D/web/
scp -q "${K[@]}" motor/mecanicos.py $VPS:/opt/creativos/edicion/estilos/mecanicos.py
scp -q "${K[@]}" motor/broll_reel.py $VPS:/opt/creativos/broll_reel.py      # tambien lo usan otros proyectos: cambios siempre compatibles
scp -q "${K[@]}" motor/cine.py $VPS:/opt/creativos/edicion/estilos/E5-cine/cine.py
scp -q "${K[@]}" motor/editar_corto.py $VPS:/opt/creativos/edicion/editar_corto.py   # opciones nuevas (sin_silencios, zoom) apagadas por defecto: compatible
# muestras: solo las que falten allá
for f in web/muestras/*; do echo "$(basename "$f")"; done > /tmp/muestras_pc.txt
FALTAN=$(ssh "${K[@]}" $VPS "ls $D/web/muestras" | sort | comm -13 - <(sort /tmp/muestras_pc.txt) || true)
for f in $FALTAN; do scp -q "${K[@]}" "web/muestras/$f" $VPS:$D/web/muestras/; echo "  + muestra $f"; done

ssh "${K[@]}" $VPS "systemctl restart editor-consciente && sleep 2 && systemctl is-active editor-consciente && curl -s -o /dev/null -w 'web %{http_code}\n' http://127.0.0.1:8800/"
echo "· listo. Para volver atrás: copiar $D/_respaldos/$F/* a su lugar y reiniciar."
