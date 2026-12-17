# Autoría y licencias · MCE Studio

| Dato | Valor |
|---|---|
| Fecha del inventario | 2026-12-17 |
| Rama | `feat/mce-integration` |
| Alcance | `business-module/` y `engine/` (lo que se entrega), con lo de desarrollo y lo de `legacy/` aparte |
| Cómo se armó | `pnpm licenses list`, `pnpm audit`, `pip-audit -r engine/requirements.lock --require-hashes`, `dpkg-query` y `pip list` dentro de la imagen `studio-engine` |

## 1. Declaración de autoría

> Borrador para que Alex lo revise y firme. Los términos de entrega se firman aparte (spec 01 §18.2).

1. El código de `business-module/` y de `engine/` (salvo lo que está en `engine/studio_engine/schemas/`, que es copia exacta de `kit/engine/`) es obra de Alex Morales, escrito para esta integración desde el 2026-12-16. Para escribirlo se usaron asistentes de programación como herramienta. Ninguna cuenta personal de IA forma parte del producto.
2. `kit/` es obra de MCE (paquete `MCE-Studio-Paquete-Alex-v1.0.0`). Se usa sin modificar.
3. `legacy/` es el código anterior del estudio, de Alex. No se entrega: es referencia para portar en E1–E4. [PENDIENTE: Alex confirma si alguna parte de `legacy/` tiene coautores].
4. Términos bajo los que se entrega a MCE: [PENDIENTE: acuerdo firmado aparte entre Alex y MCE]. Hasta que se firme, el repo no declara licencia pública (no hay `LICENSE` en la raíz) y no se publica.

## 2. Lo que se entrega

### 2.1 `business-module/`

El módulo **no suma dependencias**: no tiene `package.json` propio y usa solo lo que Business ya tiene.

| Import | De dónde sale | Licencia | Nota |
|---|---|---|---|
| `@studio-kit/contracts` (zod) | `kit/` de MCE | — / MIT (zod 4) | Contratos de MCE |
| `@/shared/ui/*`, `@/app/(app)/_components/page-header` | Business (`kit/ui` es copia) | de MCE | Primitivas de Business |
| `lucide-react` | Business (spec 01 §5, tabla de UI) | ISC | Ya está en Business |

Cada librería nueva que se sume en E1+ se registra en `DECISIONS.md` con licencia, versión, tamaño y motivo, según §18.1 (MIT, Apache-2.0, BSD o ISC, también en sus dependencias).

### 2.2 `engine/` (imagen `studio-engine`)

| Componente | Versión | Licencia | Cómo entra | Estado |
|---|---|---|---|---|
| Python (imagen `python:3.12-slim-bookworm`, por digest) | 3.12 | PSF-2.0 | Imagen base | OK |
| jsonschema | 4.25.1 | MIT | `requirements.lock` con hashes | OK |
| jsonschema-specifications | 2025.9.1 | MIT | ídem | OK |
| referencing | 0.37.0 | MIT | ídem | OK |
| rpds-py | 2026.9.1 | MIT | ídem | OK |
| attrs | 26.1.0 | MIT | ídem | OK |
| typing-extensions | 4.16.0 | PSF-2.0 | ídem | OK |
| ffmpeg / ffprobe (paquete Debian) | 7:5.1.9-0+deb12u1 | **GPL-2.0-or-later** (el build de Debian usa `--enable-gpl`) | Paquete del sistema; el motor lo **ejecuta como proceso aparte**, no lo enlaza | **Dudoso: decide MCE** |
| libx264 | 2:0.164.3095 | **GPL-2.0-or-later** | Dependencia de libavcodec en Debian | **Dudoso: decide MCE** |
| libx265 | 3.5-2+b1 | **GPL-2.0-or-later** + patentes HEVC | ídem | **Dudoso: decide MCE** |
| libvpx, libaom, libdav1d, libsvtav1enc, libopus, libvorbis | versiones de Debian 12 | BSD / BSD-2-Clause | ídem | OK |
| libmp3lame | 3.100 | LGPL-2.0-or-later | ídem | OK por ser proceso aparte |
| fonts-dejavu-core | 2.37 | Bitstream Vera (permisiva) | Viene con la imagen | OK |

**Inventario completo:** `engine/LICENSES/debian-packages.tsv` lista los 298 paquetes Debian de la imagen con versión y
las licencias que declara su archivo `copyright` (75 no traen campo `License:` legible por máquina; su texto está en
`/usr/share/doc/<paquete>/copyright` dentro de la imagen). La tabla de arriba resume lo relevante.

Además de x264/x265, el paquete `ffmpeg` de Debian arrastra otras bibliotecas **GPL**: `libpostproc56`, `libvidstab1.1`
(GPL-2.0+), `libxvidcore4` (GPL-2+) y `librubberband2` (GPL-2+). También trae dependencias de dispositivos y
gráficos que el motor no usa (mesa/LLVM, SDL2, PulseAudio/JACK, pocketsphinx, etc.), todas licencias de Debian
main. Las dos se resuelven igual si MCE elige un build propio (§5, opción 2): menos licencias y una imagen más chica.

Modelos de IA en la imagen: **ninguno** en E0. Fuentes propias: **ninguna** en E0.

`pip-audit`: sin vulnerabilidades conocidas (2026-12-17). La imagen no trae `pip`, `gcc` ni `make` (`tools/engine-container-check.sh`).

## 3. Lo que no se entrega (desarrollo)

`harness/`, las herramientas de `tools/` y las dependencias de desarrollo de la raíz no viajan a Business. Sus licencias quedan anotadas porque las ve quien clona el repo. Lista completa con versión por paquete: `docs/integration/licenses-node-dev.tsv` (`pnpm licenses list`).

| Licencia | Paquetes | Comentario |
|---|---|---|
| MIT | 229 | — |
| Apache-2.0 | 17 | — |
| ISC | 11 | — |
| BSD-2/3-Clause, 0BSD | 10 | — |
| BlueOak-1.0.0 | 3 (`minimatch`, `graceful-fs`, …) | Permisiva |
| Python-2.0 | 1 (`argparse`, de ESLint) | Permisiva |
| CC-BY-4.0 | 1 (`caniuse-lite`, de Next) | Datos, no código |
| MPL-2.0 | 2 (`lightningcss`, de Tailwind) | Solo en el build del harness |
| Apache-2.0 AND LGPL-3.0-or-later | 1 (`@img/sharp-*`, opcional de Next) | Solo en el harness; Business ya usa Next |

`pnpm audit --audit-level high`: sin vulnerabilidades conocidas (2026-12-17), después de subir vitest a 4.1.12 y fijar postcss 8.5.35 (ver `DECISIONS.md` S-016).

## 4. Lo dudoso para cuando se porte de `legacy/`

Nada de esto está en la entrega hoy. Lo usa el código viejo y aparece en E2–E4:

| Pieza | Dónde aparece en `legacy/` | Licencia | Punto a decidir |
|---|---|---|---|
| faster-whisper + pesos Whisper (`large-v3-turbo`, `medium`) | transcripción de reels | MIT (código y pesos de OpenAI) | Los pesos van **horneados** en la imagen, nunca bajados en ejecución (spec 01 §6). Solo como alternativa con flag |
| MediaPipe + modelos de rostro | detección de mirada / encuadre | Apache-2.0 | Modelos horneados; revisar la licencia de cada `.tflite` al sumarlo |
| OpenCV headless | encuadre | Apache-2.0 | OK |
| pillow-heif | fotos HEIC del celular | BSD-3 el paquete, pero trae **libheif (LGPL) y x265 (GPL)** en las ruedas | **Dudoso**: si hace falta HEIC, convertir con el ffmpeg de la imagen o decidir con MCE |
| HyperFrames (`npx --yes hyperframes render`) | estilo E3 | [PENDIENTE: confirmar licencia] | **No se porta así**: bajar paquetes en ejecución está prohibido. Si se usa, va dentro de la imagen con versión fija y licencia revisada |
| Fuentes Poppins, Noto Color Emoji y las de `/usr/local/share/fonts/creativos` | estilos de subtítulos | Poppins y Noto: OFL-1.1; el resto [PENDIENTE: inventario por archivo] | Solo fuentes OFL o compradas con licencia que cubra a MCE |

## 5. Pregunta para MCE

**ffmpeg GPL.** El ffmpeg de Debian es GPL porque incluye libx264, libx265, xvid, vid.stab, rubberband y postproc. El motor lo llama como programa aparte y no lo enlaza; el criterio habitual es que eso no contagia la licencia al código del motor, pero la imagen que MCE distribuya sí contiene binarios GPL (con su obligación de ofrecer el código fuente si la imagen se entrega a terceros). Opciones:

1. Dejarlo así (recomendado mientras la imagen corra solo en la infraestructura de MCE y no se distribuya).
2. Compilar un ffmpeg LGPL sin x264/x265 y codificar H.264 con otro codificador (por ejemplo `libopenh264`, BSD), lo que trae algo de calidad y tiempo de render.

[PENDIENTE: decisión de MCE]. Hasta entonces queda la opción 1, que se puede revertir cambiando solo el `Dockerfile`.
