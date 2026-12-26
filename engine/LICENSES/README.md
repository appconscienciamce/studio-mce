# Licencias de terceros en la imagen de studio-engine

| Componente | Versión | Licencia | Cómo entra |
|---|---|---|---|
| Python (imagen base `python:3.12-slim-bookworm`) | 3.12 | PSF-2.0 | Imagen base fijada por digest |
| FFmpeg / ffprobe (paquete Debian `ffmpeg`) | 7:5.1.9-0+deb12u1 | GPL-2.0-or-later en el build de Debian (incluye libx264) | Paquete del sistema; el motor lo ejecuta como proceso aparte, no lo enlaza |
| libx264 / libx265 (dependencias de libavcodec en Debian) | 0.164.3095 / 3.5 | GPL-2.0-or-later (x265 además con patentes HEVC) | Paquetes del sistema |
| libvpx, libaom, libdav1d, libsvtav1enc, libopus, libvorbis | Debian 12 | BSD / BSD-2-Clause | Paquetes del sistema |
| libmp3lame | 3.100 | LGPL-2.0-or-later | Paquete del sistema |
| fonts-dejavu-core | 2.37 | Bitstream Vera (permisiva) | Paquete del sistema |
| jsonschema | 4.25.1 | MIT | `requirements.lock` |
| jsonschema-specifications | 2025.9.1 | MIT | `requirements.lock` |
| referencing | 0.37.0 | MIT | `requirements.lock` |
| rpds-py | 2026.9.1 | MIT | `requirements.lock` |
| attrs | 26.1.0 | MIT | `requirements.lock` |
| typing-extensions | 4.16.0 | PSF-2.0 | `requirements.lock` |
| Inter (Regular) | 4.001 | OFL-1.1 | `engine/studio_engine/fonts/`, dentro del paquete (imagen y modo local) |
| Montserrat (ExtraBold) | 9.000 | OFL-1.1 | `engine/studio_engine/fonts/` |
| Nunito (Black) | 3.602 | OFL-1.1 | `engine/studio_engine/fonts/` |
| Playfair Display (Bold Italic) | 1.203 | OFL-1.1, nombre reservado "Playfair Display" (se usa sin modificar) | `engine/studio_engine/fonts/` |

## Destino `ml` de la imagen y modo local con ML (`requirements-ml.lock`)

Además de lo anterior. Versiones exactas y hashes en `engine/requirements-ml.lock`.

| Componente | Versión | Licencia |
|---|---|---|
| faster-whisper | 1.2.1 | MIT |
| ctranslate2 | 4.9.4 | MIT |
| mediapipe | 1.5.0 | Apache-2.0 |
| opencv-python-headless | 5.1.0.95 | Apache-2.0 (sus ruedas incluyen bibliotecas de FFmpeg bajo LGPL) |
| onnxruntime | 1.32.0 | MIT |
| av (PyAV) | 19.1.0 | BSD-3-Clause (sus ruedas incluyen bibliotecas de FFmpeg bajo LGPL) |
| numpy | 2.5.5 | BSD-3-Clause, con partes 0BSD, MIT, Zlib y CC0-1.0 |
| matplotlib | 3.11.2 | Licencia de matplotlib (estilo PSF, permisiva) |
| tokenizers, huggingface_hub, hf-xet, absl-py, flatbuffers, tzdata | — | Apache-2.0 |
| protobuf, contourpy, kiwisolver, cycler, click, fsspec, idna, pycparser, python-dateutil, httpcore2, httpx2 | — | BSD-3-Clause |
| pillow | 13.0.0 | MIT-CMU |
| anyio, h11, filelock, fonttools, pyparsing, PyYAML, truststore, cffi | — | MIT (cffi: MIT-0) |
| certifi | 2026.11.20 | MPL-2.0 (sin modificar) |
| tqdm | 4.70.2 | MPL-2.0 y MIT |
| packaging | 26.4 | Apache-2.0 o BSD-2-Clause |

`huggingface_hub` llega como dependencia de faster-whisper. El motor no lo usa para bajar nada: le pasa a
faster-whisper la carpeta del modelo ya verificado.

## Modelos y ffmpeg que se bajan aparte

No están en la imagen ni en el paquete. Se bajan con sha256 fijado (`docs/integration/ENGINE_ASSETS.md`):

| Componente | Licencia |
|---|---|
| MediaPipe Face Landmarker (float16/1) | Apache-2.0 |
| Whisper large-v3-turbo y small (conversiones CTranslate2) | MIT |
| FFmpeg 9.1 (gyan.dev, martin-riedl.de), solo modo local | GPL-3.0-or-later (incluye libx264); se ejecuta como proceso aparte |

## Instalador del modo local

| Componente | Versión | Licencia |
|---|---|---|
| uv | 0.9.18 | MIT o Apache-2.0 |
| Python (python-build-standalone, lo baja uv) | 3.12 | PSF-2.0 |

El texto de la OFL con los copyright de las cuatro fuentes está en `studio_engine/fonts/OFL.txt` (en la imagen, `/opt/studio/app/studio_engine/fonts/OFL.txt`).
Los textos completos de las licencias de los paquetes de Debian quedan en `/usr/share/doc/*/copyright` dentro de la imagen.
El detalle de autoría y los términos de entrega están en `docs/integration/AUTHORSHIP_AND_LICENSES.md` (T-12).
