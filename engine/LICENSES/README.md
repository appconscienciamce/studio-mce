# Licencias de terceros en la imagen de studio-engine

| Componente | Versión | Licencia | Cómo entra |
|---|---|---|---|
| Python (imagen base `python:3.12-slim-bookworm`) | 3.12 | PSF-2.0 | Imagen base fijada por digest |
| FFmpeg / ffprobe (paquete Debian `ffmpeg`) | 7:5.1.9-0+deb12u1 | GPL-2.0-or-later en el build de Debian (incluye libx264) | Paquete del sistema; el motor lo ejecuta como proceso aparte, no lo enlaza |
| jsonschema | 4.25.1 | MIT | `requirements.lock` |
| jsonschema-specifications | 2025.9.1 | MIT | `requirements.lock` |
| referencing | 0.37.0 | MIT | `requirements.lock` |
| rpds-py | 2026.9.1 | MIT | `requirements.lock` |
| attrs | 26.1.0 | MIT | `requirements.lock` |
| typing-extensions | 4.16.0 | PSF-2.0 | `requirements.lock` |

Los textos completos de las licencias de los paquetes de Debian quedan en `/usr/share/doc/*/copyright` dentro de la imagen.
El detalle de autoría y los términos de entrega están en `docs/integration/AUTHORSHIP_AND_LICENSES.md` (T-12).
