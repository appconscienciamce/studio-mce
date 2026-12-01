---
name: edicion-e8-charla-limpia
description: Formato E8 "Charla limpia" de SINAPSIS (código propio, 2026-11-23) - un tramo seguido de la persona hablando, sin efectos - título arriba con una frase suya y UNA palabra en mayúsculas en dorado, subtítulos de 1-2 palabras, la llamada abajo ("Comentá PALABRA y te lo mando") y música tranquila muy por debajo de la voz, a -14 LUFS. Usar cuando Alex diga "E8", "charla limpia", "sin efectos", "solo hablando", "título arriba y la palabra abajo", o elija este formato del catálogo. Costo USD 0. Todo se renderiza en el VPS.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep, Skill
---

# E8 · Charla limpia

Script: `/opt/creativos/edicion/estilos/E8-charla-limpia/charla.py` (fuente: `~/herramientas/edicion-video/estilos/E8-charla-limpia/`).
Referencia: `/opt/creativos/edicion/alex-01/charla_9x16.mp4` (61 s, render ~3 min en el VPS).
Idea de estructura tomada del formato "charla limpia" del editor de referencia; el código es nuestro (no se copia nada de su repo).

## Cuándo va
Cuando el tramo se sostiene solo: una idea contada de principio a fin, sin golpes. Abre con la frase que engancha sola
(nunca con "entonces", "o sea", "bueno").

## Lo que no se discute
- Entra un video **YA CORTADO** y aprobado (Corte limpio: `recepcion.py` + `corte_bruto.py`). Dentro de la frase, ningún silencio de más de 0,3 s.
- **Título** = una frase de la propia persona en el video, con **una sola** palabra en MAYÚSCULAS (sale en el color de acento).
- **Llamada** = "Comentá PALABRA y te lo mando", con una palabra distinta en cada video (o "Seguime y descubrí más"). Nunca "comentá si tengo razón".
- Subtítulos de 1 o 2 palabras. Todo dentro del margen seguro de 80 px.
- **Música**: tranquila, unos 17-20 dB por debajo de la voz (`--vol-musica -19`), distinta en cada reel. El banco viejo NO le gusta a Alex:
  mientras se arma el nuevo, mejor sin `--musica` y que Órbita le ponga el audio de tendencia al publicar.
- Render en el VPS con `/opt/creativos/venv-wx/bin/python`. Un render a la vez.

## Uso
```
cd /opt/creativos/edicion/<proyecto>
/opt/creativos/venv-wx/bin/python /opt/creativos/edicion/estilos/E8-charla-limpia/charla.py <corte.mp4> charla_9x16.mp4 \
  --titulo "Tu respiración sabe algo que vos TODAVÍA no" --cta "Comentá RESPIRAR y te lo mando" \
  [--palabras palabras.json] [--musica pista.mp3 --vol-musica -19] [--acento F0C873]
```
- Video vertical: se usa entero, con una sombra suave arriba y abajo para leer los textos.
- Video horizontal: ventana 4:3 (1080x810) a 555 px de arriba sobre negro.
- Sin `--palabras` transcribe solo (faster-whisper medium) y guarda `<salida>_palabras.json` para reusar.
- `--acento`: color de la marca del cliente (hex sin #).

## Antes de entregar
Sacar 3 cuadros en el VPS (inicio, medio, cierre): título entero y legible, subtítulo sin tapar la boca, llamada visible.
Medir volumen (-14 LUFS). Bajar solo el mp4 final.
