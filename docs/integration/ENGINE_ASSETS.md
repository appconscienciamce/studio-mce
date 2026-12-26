# Modelos y binarios del motor (modo contenedor y modo local)

El motor no trae modelos adentro. Cada archivo pesado está **fijado** en `engine/studio_engine/assets.py`: URL https,
tamaño exacto y sha256. Esa tabla es la única fuente: no hay otra lista que actualizar.

## Cómo llegan

| Modo | Quién baja | Cuándo | Red durante un job |
|---|---|---|---|
| Contenedor (`STUDIO_ENGINE_MODE=container`, por defecto) | El operador: `studio-engine assets fetch <nombre>` a un volumen montado en `/opt/studio/models` | Al aprovisionar el servidor | **Nunca**: `STUDIO_ENGINE_ASSET_DOWNLOADS=0`. Si falta un modelo, el job sale `internal` y no baja nada |
| Local (`STUDIO_ENGINE_MODE=local`, lo pone el instalador) | El propio motor | En el primer uso (ffmpeg, en la instalación) | Solo a las URL fijadas de la tabla |

En los dos modos:

1. La descarga va a un archivo temporal con tope de tamaño; si el tamaño o el sha256 no coinciden, se borra y el job
   sale `input_fetch_failed`.
2. Un zip se abre **después** de comprobar su sha256, y solo se extraen los archivos listados (nada de rutas del zip).
3. La carpeta `<modelos>/<nombre>-<versión>/` aparece completa o no aparece (se renombra al final) y lleva un
   `asset.json` con los sha256.
4. En cada uso se vuelve a comprobar el sha256 de cada archivo. Si alguien lo cambió, el motor no lo usa.
5. Dos procesos que instalan lo mismo a la vez se esperan con un archivo de bloqueo.

Comandos: `studio-engine assets list`, `assets fetch NOMBRE...`, `assets verify NOMBRE...` (sale 1 si falta o cambió),
`studio-engine doctor` (una línea JSON con lo que puede correr esta instalación, sin bajar nada).

## Tabla

| Nombre | Versión | Tamaño | Licencia | Fuente | Para qué |
|---|---|---|---|---|---|
| `face-landmarker` | float16/1 | 3,8 MB | Apache-2.0 | Google MediaPipe, `storage.googleapis.com/mediapipe-models/...` (el mismo archivo, mismo sha256, está en Hugging Face) | Mirada fuera de guion en `rough_cut` |
| `whisper-large-v3-turbo` | rev `0a363e9` | 1,6 GB | MIT | Conversión CTranslate2 `dropbox-dash/faster-whisper-large-v3-turbo` (la que usa faster-whisper para su nombre `turbo`) del modelo `openai/whisper-large-v3-turbo` | `transcribe_local`, por defecto |
| `whisper-small` | rev `536b066` | 0,5 GB | MIT | `Systran/faster-whisper-small`, del modelo `openai/whisper-small` | `transcribe_local` en máquinas chicas (`STUDIO_ENGINE_WHISPER_MODEL=small`) |
| `ffmpeg-windows-x64` | 9.1 | 119 MB (zip) | GPL-3.0-or-later | gyan.dev, release `GyanD/codexffmpeg` 9.1 `essentials` | Modo local en Windows (también Windows ARM, emulado) |
| `ffmpeg-macos-arm64` / `-x64` | 9.1 | 57 / 68 MB | GPL-3.0-or-later | ffmpeg.martin-riedl.de, builds `1795207104_9.1` / `1795212433_9.1` | Modo local en Mac |
| `ffmpeg-linux-x64` / `-arm64` | 9.1 | 67 / 58 MB | GPL-3.0-or-later | ffmpeg.martin-riedl.de, builds `1795205506_9.1` / `1795204341_9.1` | Modo local en Linux; también el CI con ffmpeg 9 |

Los sha256 están en `assets.py`.

## Licencias, comprobadas en la ficha de cada modelo (2026-12-23)

- **MediaPipe Face Landmarker**: las tres fichas del modelo (BlazeFace short range, Face Mesh V2, Blendshapes V2)
  dicen "Licensed under Apache License, Version 2.0". Las tres excluyen la vigilancia y el reconocimiento de
  identidad. El motor no hace ninguna de las dos cosas: no guarda caras ni rasgos, no compara personas, y solo
  devuelve "mira o no mira a cámara" por momento, que se descarta al terminar el job. El paquete `mediapipe` 1.5.0
  también es Apache-2.0.
- **Whisper**: el modelo de OpenAI es MIT (ficha de Hugging Face de `openai/whisper-large-v3-turbo` y
  `openai/whisper-small`). Las conversiones a CTranslate2 de dropbox-dash y Systran también son MIT. `faster-whisper`
  1.2.1 y `ctranslate2` 4.9.4: MIT.
- **FFmpeg 9.1**: los tres builds incluyen libx264, así que el binario es GPL. El motor lo ejecuta como un
  proceso aparte y no lo enlaza. Al distribuir el instalador se distribuye ese binario: hay que dar acceso a su
  código fuente (los dos proveedores publican el suyo y el build de Windows trae el `LICENSE`, que se extrae).

## Por qué esos dos modelos de Whisper

Medido en el VPS de desarrollo (4 vCPU, sin GPU), con un clip real de 72 s en español rioplatense, int8:

| Modelo | Tiempo | Velocidad | Calidad |
|---|---|---|---|
| `large-v3-turbo` | 60,8 s | 1,19x tiempo real | Nombres propios y voseo bien ("Claude", "podés"), mejor puntuación |
| `small` | 25,5 s | 2,84x tiempo real | Se equivoca en nombres propios ("cloud" por "Claude") y neutraliza el voseo ("puedes" por "podés") |

Recomendación: `large-v3-turbo` por defecto. `small` en máquinas con poca RAM o CPU, sabiendo que la corrección del
texto lleva más trabajo. En el servidor ARM (Oracle Ampere) no medimos todavía: `ctranslate2` trae ruedas para
`aarch64`, y el CI prueba que la imagen ARM se construye y corre.
