#!/bin/bash
# Fotos de fondo del simulador (gente generica, sin caras reales de nadie). Codex con cuenta ChatGPT.
cd "$(dirname "$0")"
BASE="Photorealistic candid photo, like a real Instagram photo of a business mentor's life. Generic fictional people only, not any real or famous person. No text, no letters, no logos, no watermark. Vertical 4:5 composition."
declare -A P
P[i1]="Dark moody night shot: a man in his 30s in a black t-shirt working on a laptop in a dark office, face lit by the screen, city lights blurred through the window behind. High contrast, deep shadows."
P[i2]="Dark high-contrast photo of a live business seminar: a speaker on a stage seen from behind the audience, big screen with blue light, silhouettes of many people, spotlight haze."
P[i3]="Dark close-up: hands writing goals in a notebook next to a laptop and a black coffee on a wooden desk at night, warm lamp light, rest in shadow."
P[i4]="Dark photo: a small team of three people in a video call meeting around a laptop in a modern loft at night, laughing, cinematic contrast."
P[s1]="Bright warm natural light: a woman in her 40s with a calm smile looking at herself in a mirror at home, soft beige tones, plants, morning sunlight, intimate feminine mood."
P[s2]="Bright warm golden-hour photo: a woman in her 30s working relaxed on a laptop in a garden with flowers, cozy sweater, soft bokeh, cream and green tones."
for n in ${@:-i1 i2 i3 i4 s1 s2}; do
  [ -f "$n.jpg" ] || [ -f "$n.png" ] && { echo "ya esta $n"; continue; }
  ( W=$(mktemp -d); cd "$W" && codex exec --skip-git-repo-check -s workspace-write -- \
    "Use your image generation tool to create ONE image. $BASE ${P[$n]} Save the final image file into the current directory as $n.png. Do not write any code." < /dev/null > log.txt 2>&1
    if [ -f "$W/$n.png" ]; then cp "$W/$n.png" "$OLDPWD/"; echo "ok $n"; else echo "FALLO $n"; tail -3 log.txt; fi ) &
done; wait
