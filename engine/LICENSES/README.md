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

Los textos completos de las licencias de los paquetes de Debian quedan en `/usr/share/doc/*/copyright` dentro de la imagen.
El detalle de autoría y los términos de entrega están en `docs/integration/AUTHORSHIP_AND_LICENSES.md` (T-12).
