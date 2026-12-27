#!/bin/sh
# Mezcla de música por emoción sobre un video ya renderizado (voz + efectos).
# Uso: mezclar_musica.sh <video_in> <musica_A> <musica_B> <t_cruce> <t_subida> <dur_total> <salida>
# A suena hasta t_cruce (fundido cruzado 1,6 s) y sigue B; desde t_subida B sube +4 dB (cierre emocional).
# Ducking: la música baja sola cuando hay voz (sidechaincompress).
V=$1; A=$2; B=$3; X=$4; S=$5; D=$6; O=$7
XE=$(echo "$X + 1.6" | bc); DF=$(echo "$D - 2.6" | bc)
ffmpeg -v error -y -i "$V" -ss 1.4 -i "$A" -ss 1.4 -i "$B" -filter_complex "
[1:a]atrim=0:$XE,asetpts=PTS-STARTPTS,afade=t=in:d=1.0,afade=t=out:st=$X:d=1.6,volume=0.36[ma];
[2:a]atrim=0:$D,asetpts=PTS-STARTPTS,afade=t=in:d=1.6,adelay=${X}s:all=1,volume='if(gte(t,$S),0.48,0.34)':eval=frame,afade=t=out:st=$DF:d=2.6[mb];
[ma][mb]amix=inputs=2:normalize=0:duration=longest,atrim=0:$D[mus];
[0:a]asplit[voz][vk];
[mus][vk]sidechaincompress=threshold=0.06:ratio=3.5:attack=30:release=500:makeup=1[musd];
[voz][musd]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$O"
