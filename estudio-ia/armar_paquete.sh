#!/bin/sh
# Arma /opt/estudio-ia/descargas/estudio-motor.zip desde /opt/estudio-ia/paquete (correr en el VPS como root).
set -e
P=/opt/estudio-ia/paquete; D=/opt/estudio-ia/descargas
VER=$(date +%Y.%m.%d-%H%M)
mkdir -p $D $P/fuentes; cp /opt/estudio-ia/paquete-fuentes/* $P/fuentes/
echo "$VER" > $P/VERSION
rm -rf $P/modelos $P/.venv; find $P -name __pycache__ -prune -exec rm -rf {} +
cd $P && /opt/estudio-ia/venv/bin/python -c "
import zipfile, os
with zipfile.ZipFile('$D/estudio-motor.zip.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk('.'):
        for f in fs: z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), '.'))
"
mv $D/estudio-motor.zip.tmp $D/estudio-motor.zip; echo "$VER" > $D/VERSION
chown -R root:estudio $D; chmod 750 $D; chmod 640 $D/*
echo "motor publicado: version $VER ($(du -h $D/estudio-motor.zip | cut -f1))"
