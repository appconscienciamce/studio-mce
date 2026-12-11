#!/bin/bash
# Arma el paquete de Tu Editor Consciente PARA LA COMPU del cliente (Windows / Mac). Corre en el VPS de SINAPSIS.
# Antes, la PC sube su fuente (servidor.py, formatos_ia.py, recursos.py, armar_e3_plan.py, licencia_compu.py, web/, local/) a $SRC.
# Resultado: $OUT/tu-editor-consciente.zip  (sin modelos ni programas: eso lo baja el instalador en la compu)
# El motor sale del VPS (/opt/creativos/edicion = la versión en vivo, con la recepción v2 de Romina).
# Los sonidos se GENERAN acá con ffmpeg (propios, sin licencia de terceros).
set -e
W=/opt/creativos/proyectos/editor-local
SRC=$W/src-pc
B=$W/build; OUT=$W/salida
rm -rf $B; mkdir -p $B $OUT
C=$B/opt/creativos; E=$C/edicion; A=$B/opt/editor-consciente

# --- la app (fuente de la PC) ---
mkdir -p $A/datos $A/trabajos
cp $SRC/servidor.py $SRC/formatos_ia.py $SRC/recursos.py $SRC/armar_e3_plan.py $A/
# licencia en la compu (opción B): la clave PÚBLICA de SINAPSIS y el servidor de licencias van adentro
sed -e "s#__CLAVE_PUBLICA__#$(cat /opt/licencias-editor/datos/firma.pub)#" -e "s#__LIC_HOST__#${LIC_HOST:-licencias.TU-DOMINIO.com}#" \
    $SRC/licencia_compu.py > $A/licencia_compu.py
grep -q "__CLAVE_PUBLICA__" $A/licencia_compu.py && { echo "XX falta la clave pública en licencia_compu.py"; exit 1; }
cp -r $SRC/web $A/web
rm -rf $A/web/muestras   # videos de ejemplo de Alex: no se reparten
# entrar solo: el arranque abre http://127.0.0.1:8800/#k=<llave>
python3 - "$A/web/index.html" <<'PYX'
import sys; p=sys.argv[1]; t=open(p,encoding="utf-8").read()
v="let LL=localStorage.getItem('tec_llave')||'',"
n="let LL=(location.hash.match(/k=(est_[A-Za-z0-9_-]+)/)||[])[1]||localStorage.getItem('tec_llave')||'',"
assert v in t; open(p,"w",encoding="utf-8").write(t.replace(v,n,1))
PYX
grep -q "location.hash.match" $A/web/index.html || { echo "XX no pude poner la entrada automática"; exit 1; }

# --- el motor (VPS en vivo) ---
mkdir -p $E/estilos/E5-cine $E/estilos/E8-charla-limpia $E/modelos $C/metodo-6c/scripts $C/audio
cp /opt/creativos/edicion/recepcion.py /opt/creativos/edicion/corte_bruto.py /opt/creativos/edicion/editar_corto.py $E/
cp /opt/creativos/edicion/estilos/E5-cine/cine.py $E/estilos/E5-cine/
cp /opt/creativos/edicion/estilos/E8-charla-limpia/charla.py $E/estilos/E8-charla-limpia/
cp /opt/creativos/edicion/estilos/mecanicos.py $E/estilos/
cp /opt/creativos/edicion/modelos/face_landmarker.task $E/modelos/
cp /opt/creativos/broll_reel.py /opt/creativos/subtitular_reel.py $C/
cp /opt/creativos/metodo-6c/scripts/apimart.py $C/metodo-6c/scripts/
# estilos Paneles y Explicador (necesitan Node; se suman en la fase 2)
mkdir -p $E/e3 $B/opt/estudio-ia/paquete $B/opt/estudio-ia/datos
cp -r /opt/creativos/edicion/e3/proy $E/e3/proy 2>/dev/null || true
rm -rf $E/e3/proy/node_modules $E/e3/proy/renders $E/e3/proy/assets/sfx/* 2>/dev/null || true
find $E/e3/proy/assets -maxdepth 1 -type f \( -name "*.mp4" -o -name "*.mp3" -o -name "*.mov" -o -name "*.wav" -o -name "*.png" -o -name "*.jpg" \) -delete  # videos/musica de Alex: no se reparten
cp -r /opt/estudio-ia/paquete/motor $B/opt/estudio-ia/paquete/motor

# --- sonidos propios (ffmpeg, sin licencias ajenas) ---
S=$C/anunciante-supremo/public/sfx; mkdir -p $S $A/extras/sonidos $A/extras/fuentes
f () { ffmpeg -v error -y "$@"; }
f -f lavfi -i "anoisesrc=d=0.6:c=pink:a=0.6" -af "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.25,afade=t=out:st=0.3:d=0.3" -ac 2 -b:a 160k $S/whoosh.mp3
f -f lavfi -i "sine=f=880:d=0.12" -af "afade=t=out:st=0.02:d=0.1,volume=0.8" -ac 2 -b:a 160k $S/pop.mp3
f -f lavfi -i "sine=f=1320:d=0.10" -af "afade=t=out:st=0.02:d=0.08,volume=0.8" -ac 2 -b:a 160k $S/pop-hi.mp3
f -f lavfi -i "sine=f=660:d=0.16" -af "afade=t=out:st=0.03:d=0.13" -ac 2 -b:a 160k $S/pop-loud.mp3
f -f lavfi -i "sine=f=1046:d=1.2" -af "afade=t=out:st=0.05:d=1.15,volume=0.6" -ac 2 -b:a 160k $S/pop-bell.mp3
f -f lavfi -i "sine=f=1568:d=1.6" -af "afade=t=out:st=0.05:d=1.5,volume=0.5" -ac 2 -b:a 160k $S/crystal-bell.mp3
f -f lavfi -i "anoisesrc=d=0.35:c=white:a=0.5" -af "acrusher=bits=4:mix=1,afade=t=out:st=0.2:d=0.15" -ac 2 -b:a 160k $S/glitch.mp3
f -f lavfi -i "aevalsrc=0.4*sin(2*PI*(200+900*t*t)*t):d=1.5" -af "afade=t=in:d=1.2,afade=t=out:st=1.35:d=0.15" -ac 2 -b:a 160k $S/riser.mp3
f -f lavfi -i "aevalsrc=0.4*sin(2*PI*(1100-500*t)*t):d=1.0" -af "afade=t=in:d=0.8,afade=t=out:st=0.9:d=0.1" -ac 2 -b:a 160k $S/intro-rev.mp3
cp $S/glitch.mp3 $A/extras/sonidos/golpe.mp3
cp $S/* $E/e3/proy/assets/sfx/ 2>/dev/null || true

# --- fuentes (todas con licencia libre OFL) ---
mkdir -p $B/fuentes
cp /usr/local/share/fonts/creativos/*.ttf $B/fuentes/
cp /usr/share/fonts/truetype/noto/NotoColorEmoji.ttf $B/fuentes/ 2>/dev/null || true
cp $B/fuentes/*.ttf $A/extras/fuentes/

# --- lo de la compu ---
cp $SRC/local/arrancar_local.py $SRC/local/ajustar_rutas.py $SRC/local/instalar.ps1 $SRC/local/Instalar.cmd $B/
# PowerShell 5.1 lee los .ps1 sin BOM como ANSI (rompe las tildes): se le pone BOM
printf '\xEF\xBB\xBF' | cat - $B/instalar.ps1 > $B/i.tmp && mv $B/i.tmp $B/instalar.ps1
sed -i 's/$/\r/' $B/Instalar.cmd
date +%Y.%m.%d-%H%M > $B/version.txt
find $B -name "__pycache__" -prune -exec rm -rf {} +
cd $B && rm -f $OUT/tu-editor-consciente.zip && zip -qr $OUT/tu-editor-consciente.zip . && cd - >/dev/null
ls -la $OUT/tu-editor-consciente.zip; cat $B/version.txt
