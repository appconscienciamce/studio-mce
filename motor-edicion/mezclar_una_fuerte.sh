#!/bin/sh
# Mezcla de UNA pista (ej. beat) sobre un video ya hecho (voz + efectos), con ducking bajo la voz.
# Uso: mezclar_una.sh <video_in> <musica> <t_subida> <dur_total> <salida> [volumen_base=0.20]
# Desde t_subida la música sube (cierre emocional); fundido al final.
V=$1; M=$2; S=$3; D=$4; O=$5; VB=${6:-0.34}
VS=$(echo "$VB * 1.35" | bc); DF=$(echo "$D - 2.6" | bc)
ffmpeg -v error -y -i "$V" -ss 1.4 -i "$M" -filter_complex "
[1:a]atrim=0:$D,asetpts=PTS-STARTPTS,afade=t=in:d=0.6,volume='if(gte(t,$S),$VS,$VB)':eval=frame,afade=t=out:st=$DF:d=2.6[mus];
[0:a]asplit[voz][vk];
[mus][vk]sidechaincompress=threshold=0.06:ratio=3.5:attack=30:release=500:makeup=1[musd];
[voz][musd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$O"
