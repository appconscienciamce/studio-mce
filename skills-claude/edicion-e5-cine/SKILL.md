---
name: edicion-e5-cine
description: Formato E5 "Cine con frase fija" de Alex - el video a cámara dentro de una ventana 4:3 con franjas negras arriba y abajo, una frase gancho fija en dos renglones arriba de la ventana durante todo el video, subtítulos de 1-2 palabras en letra redondeada gruesa que entran con un leve desenfoque y placa final opcional. Usar cuando Alex diga "E5", "formato cine", "con franjas negras", "con la frase fija arriba", "como el cine_9x16 de alex-01", o elija este formato del catálogo. Costo extra USD 0. Todo se renderiza en el VPS.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, Skill
---

# E5 · Cine con frase fija

Script: `/opt/creativos/edicion/estilos/E5-cine/cine.py` (copia en `~/herramientas/edicion-video/estilos/E5-cine/`).
Referencia: `/opt/creativos/edicion/alex-01/cine_9x16.mp4` (ref. de estilo: reel DfqglNzDtuE, Alex 2026-11-19).

## Lo que no se discute
- **Entra un video YA CORTADO** (sin retomas): cine.py no corta, solo enmarca y subtitula. Primero Corte limpio
  (`recepcion.py` + `corte_bruto.py`, ver `formatos-de-edicion`) y aprobado por Alex.
- **Render en el VPS** con `/opt/creativos/venv-wx/bin/python` (necesita mediapipe para centrar la cara).
- **La frase gancho** es lo que vende este formato: corta, en 2 renglones separados por `|`, que nombre el dolor
  ("Este video lo editó una IA|mientras yo hablaba:"). Sin "¿tenés…?".

## Pasos
1. Tener el corte aprobado en el VPS, por ejemplo `<proyecto>/recepcion/bruto.mp4`.
2. Correr:
   ```
   cd /opt/creativos/edicion/<proyecto>
   /opt/creativos/venv-wx/bin/python /opt/creativos/edicion/estilos/E5-cine/cine.py recepcion/bruto.mp4 cine_9x16.mp4 "Renglón uno|Renglón dos" [--palabras palabras_cine.json] [--cierre placa.png --cierre-seg 3]
   ```
   - Sin `--palabras`, transcribe solo (faster-whisper medium, español). Si ya hay palabras del video cortado, pasarlas
     (más rápido y reusable por E6).
   - `--cierre`: imagen 1080x1920 para la placa final (nombre, "seguime", palabra para comentar).
   - La ventana se centra sola en la cara (mediana de 9 cuadros); si no detecta cara, usa el 42% de la altura.
3. **Música**: cine.py deja la voz sola. Mezclar con
   `sh /opt/creativos/edicion/mezclar_una_fuerte.sh cine_9x16.mp4 /opt/creativos/edicion/musica-marca/<pista>.mp3 <seg_subida> <dur> cine_final.mp4`.
4. Revisar 3 cuadros (inicio, medio, cierre) en el VPS: frase entera visible, subtítulo dentro de la ventana, cara no cortada.
   Bajar solo el mp4 final.

## Correcciones
Cambiar la frase o la placa = volver a correr el paso 2 (un minuto de video tarda poco: no hay imágenes ni IA).

## Mejoras (Alex 2026-11-25)
- **Encuadre más abierto por defecto:** `--foco 0.64` (dónde queda la cara en la ventana) y `--aire 0.8` (plano más abierto; los costados se completan con la misma imagen desenfocada). La cabeza entra entera y se ve el torso.
- **Cine con B-roll:** `--broll broll.json` con `[[de, a, "imagen.png"], ...]`: la imagen entra DENTRO de la ventana de cine (fundido + zoom lento), los subtítulos siguen encima. Dos variantes: cine común y cine con imágenes.
