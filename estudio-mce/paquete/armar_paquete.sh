#!/bin/bash
# Arma el paquete COMPILADO de Tu Editor Consciente para servidores de clientes. Corre en el VPS de SINAPSIS.
# Uso: bash armar_paquete.sh      -> deja /opt/licencias-editor/paquete/editor-consciente.tgz
# El motor y el servidor se compilan con Cython (archivos .so): el cliente los usa pero no los puede leer.
set -e
L=/opt/licencias-editor
SRC=/opt/editor-consciente            # app de SINAPSIS (servidor.py, licencia.py, web/)
MOTOR=/opt/creativos/edicion
PKG=$L/paquete-fuente                 # correr.py, arrancar.py (subidos desde la PC)
B=$L/build; rm -rf $B; mkdir -p $B/app $B/motor/bin $B/web $B/extras/fuentes $B/extras/modelos
export PATH=$HOME/.local/bin:$PATH
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
[ -x $L/build-venv/bin/python ] || { uv python install 3.12; uv venv $L/build-venv --python 3.12; }
uv pip install -q --python $L/build-venv/bin/python cython setuptools
command -v gcc >/dev/null || apt-get install -y -q build-essential

PUB=$(cat $L/datos/firma.pub)
HOSTL=${LIC_HOST:-licencias.TU-DOMINIO.com}

cp $SRC/servidor.py $B/app/
sed -e "s#__CLAVE_PUBLICA__#$PUB#" -e "s#__LIC_HOST__#$HOSTL#" $SRC/licencia.py > $B/app/licencia.py
cp $MOTOR/recepcion.py $MOTOR/corte_bruto.py $B/motor/bin/
cp $MOTOR/estilos/E5-cine/cine.py $MOTOR/estilos/E8-charla-limpia/charla.py $MOTOR/estilos/mecanicos.py $B/motor/bin/
mkdir -p $B/extras/sonidos && cp /opt/creativos/anunciante-supremo/public/sfx/glitch.mp3 $B/extras/sonidos/golpe.mp3
cp /usr/share/fonts/truetype/noto/NotoColorEmoji.ttf $B/extras/fuentes/ 2>/dev/null || true
cp $PKG/correr.py $B/motor/
cp $PKG/arrancar.py $B/
cp -r $SRC/web/* $B/web/
cp $MOTOR/modelos/face_landmarker.task $B/extras/modelos/
cp /usr/local/share/fonts/creativos/{Montserrat,Poppins,Nunito}*.ttf $B/extras/fuentes/ 2>/dev/null || true

compilar () {   # $1 = carpeta con .py -> .so (se borran los .py y .c)
  cd $1
  for f in *.py; do
    $L/build-venv/bin/cythonize -q -i -3 "$f" >/dev/null
  done
  rm -f *.py *.c; rm -rf build
}
compilar $B/app
compilar $B/motor/bin
cd $B
echo "$(date +%Y.%m.%d-%H%M)" > version.txt
mkdir -p $L/paquete
tar czf $L/paquete/editor-consciente.tgz -C $B .
ls -la $L/paquete/editor-consciente.tgz
ls $B/app $B/motor/bin
