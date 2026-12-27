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

### 2.3 Editor local (`entrega/editor-mce-actual`, modo local con `install/install.sh` y `.ps1`)

Todo lo que el instalador baja está fijado por versión y sha256, y se verifica antes de usarlo. Durante un trabajo no
se baja nada. Inventarios completos, sacados de una instalación real (Linux x64, 2026-12-26):

| Archivo | Qué lista |
|---|---|
| `entrega/editor-mce-actual/LICENSES/python-packages.tsv` | Los 49 paquetes del lock (`requisitos/lock-cpu.txt`): versión, licencia, marcador de plataforma y el sha256 de cada archivo publicado. Se instalan con `--require-hashes --no-deps --only-binary=:all:` |
| `entrega/editor-mce-actual/LICENSES/npm-packages.tsv` | Los 80 paquetes de HyperFrames instalados con `npm ci`: versión, licencia e `integrity` (sha512) de `package-lock.json`, que `npm ci` verifica. En Mac y Windows cambian solo los binarios opcionales de sharp y esbuild, también fijados en el lock |
| `entrega/editor-mce-actual/LICENSES/fonts.tsv` | Las 27 fuentes y licencias de `extras/fuentes`, con su sha256 |

Licencias de los paquetes de Python: BSD-3-Clause (17), MIT (13), Apache-2.0 (8), PSF-2.0 (2), MPL-2.0 (`certifi`),
MIT-0, MIT-CMU y combinaciones de esas. `httpx2-jsfetch` figura en el lock solo para emscripten y no se instala.
Paquetes de Node: MIT, Apache-2.0, ISC, BSD, 0BSD y CC0-1.0, más `@img/sharp-libvips-*` (**LGPL-3.0-or-later**):
la biblioteca de imágenes que usa sharp, enlazada en forma dinámica y sin modificar, lo que permite uso comercial.

| Componente | Versión | Licencia | sha256 | Cómo entra |
|---|---|---|---|---|
| uv | 0.9.18 | MIT o Apache-2.0 | Mac arm64 `dc3bee4abbb3bac267a3985a23ea7617d19d41ff381dbaf560ba415ad65af68f` · Mac x64 `f86836c637333c65bbc7902acc9c49888eef9fbd15dccbc1946b10e30b041073` · Linux x64 `c2def3db178ade63933fa15ffc96e882c196ce53e06173dcee05b36c5f6f68f5` · Linux arm64 `f8e23ec786b18660ade6b033b6191b7e9c283c872eeb8c4531d56a873decf160` · Windows x64 `28cbe5d30907a774bfe27a517a39b494ec6f7d3816bda8bbf6f9645490449182` | Instalador |
| Python (gestionado por uv, compartido con el motor) | 3.12 | PSF-2.0 | lo fija el motor (S-038) | Instalador del motor |
| Node.js | 22.24.0 | MIT (más las de sus dependencias, en su `LICENSE`) | Mac arm64 `3c50870c74752340f1413be9b5005f1b1d71dbbe8e1a890a9425568614a75b5b` · Mac x64 `c31d8e8e0312aa534472f9bbc08745cc00df11ec32038a29a52c34a486478741` · Linux x64 `041b90ba23e6cdf953295aa9eb437e4eba1e161eb492d52b63c1860ae428a463` · Linux arm64 `c43161714546e5d65752727747aa2cec49248b03429bc26d406a8c1b097cee85` · Windows x64 `4263b6f719b291ceec663d4416100e745429f3981e76eb97d362409e635e3366` | Instalador, solo para los estilos animados |
| HyperFrames (CLI) | 0.9.61 | Apache-2.0 | `integrity` en `opt/estudio-ia/paquete/package-lock.json` | `npm ci` en la instalación |
| chrome-headless-shell (navegador de HyperFrames) | 152.0.7977.30 | BSD-3-Clause (Chromium) y las de terceros que trae | del ejecutable, en `opt/estudio-ia/paquete/pins.py` (`CHROME_HS`): Linux x64 `6642ab58861e8dedcd195e1fe090f76dae4cff8476f971911a11781e7ec7d2da` · Mac arm64 `ed7c5c6aff7cc4dd88ee7746c0df97f08a454180b62b7063fc961ba42e10b6a1` · Mac x64 `916b5f5fb511e0d4c19c2c2ad6d6d30bb614ca56ed006cfae185a91aae09c023` · Windows x64 `909fa4a0d2866f5b5b6cabd0a3b3545edeaf84db361148dbc8e992e25e61e7e6` | Lo baja HyperFrames en la instalación; `animados.py` lo compara con el de su plataforma antes de usarlo y falla cerrado si no coincide (S-060) |
| GSAP | 3.12.5 | Licencia estándar gratuita de GSAP (uso comercial permitido) | `gsap.min.js` `28033e449a31ebcc396e5be8b13b63152bf03094288fb5867034321927bce087` | Copia local en `opt/creativos/vendor/gsap`, nunca de un CDN |
| DeepFilterNet (limpiador de audio) | 0.5.6 | MIT o Apache-2.0 | por plataforma en `opt/estudio-ia/paquete/pins.py` (`DF_ARCH`) | Instalador |
| MediaPipe Face Landmarker | float16-1 | Apache-2.0 | `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff` | Motor (`face-landmarker`) y encuadre del editor |
| ffmpeg y ffprobe | 9.1 | GPL-3.0-or-later (build con libx264) | por plataforma en `engine/studio_engine/assets.py` | Motor, `setup`. El editor y el motor lo **ejecutan como proceso aparte** (siempre con `-protocol_whitelist file`); la GPL permite el uso comercial, y quien lo redistribuya tiene que ofrecer el código fuente del build |
| Whisper `large-v3-turbo` y `small` (CTranslate2) | `0a363e9` y `536b066` | MIT | por archivo en `engine/studio_engine/assets.py` | Motor, `setup --models` |
| Whisper `medium` y `small` (faster-whisper de Systran, para los estilos que vuelven a escuchar el corte y el respaldo) | `08e178d` y `536b066` | MIT | por archivo en `opt/estudio-ia/paquete/pins.py` (`MODELOS_HF`), además del commit | Instalador del editor: baja solo esos archivos y compara cada uno (S-060) |
| Silero VAD (`silero_vad_v6.onnx`, dentro de faster-whisper) | v6 (faster-whisper 1.2.1) | MIT | en el sha256 del paquete (`python-packages.tsv`) | Respaldo de transcripción (S-046) |
| TikTok Sans ExtraBold | 4.000 | SIL OFL 1.1 | `a5a77d3a794a655be41ef2fc79a09bebb24afdbe4f95d75dc257c5e77245978c` (zip del release `b238e0e794735142896025ea1f091a1a9ca49a9b26ca77ab5dc2ef5681b80243`) | `extras/fuentes`, S-057 |
| Oswald Bold, Archivo Black, Bangers, Lilita One, Rubik Bold, Outfit Bold | el archivo oficial de cada repositorio en un commit fijo | SIL OFL 1.1 (cada `OFL-<Familia>.txt` byte por byte) | por archivo en `LICENSES/fonts.tsv` y, con repositorio y commit, en `extras/fuentes/LEEME.md` | `extras/fuentes`, subtítulos (S-061) |

Ya no se usan: WhisperX, torch, pyannote, wav2vec2 ni NLTK (S-046). Ningún modelo de pyannote queda instalado.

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

Lo usaba el código viejo y apareció en E2–E4. La última columna dice cómo quedó en la entrega:

| Pieza | Dónde aparece en `legacy/` | Licencia | Punto a decidir |
|---|---|---|---|
| faster-whisper + pesos Whisper (`large-v3-turbo`, `medium`) | transcripción de reels | MIT (código y pesos de OpenAI) | Resuelto: los pesos no van horneados. En contenedor se aprovisionan con `assets fetch` a un volumen y en modo local los baja `setup --models` en la instalación, siempre desde URL fijadas con tamaño y sha256 por archivo y nunca durante un trabajo (S-037, S-051, S-060) |
| MediaPipe + modelos de rostro | detección de mirada / encuadre | Apache-2.0 | Resuelto: Face Landmarker float16-1 (Apache-2.0, ficha revisada) fijado por sha256 y aprovisionado igual que los pesos de Whisper (S-036, S-037) |
| OpenCV headless | encuadre | Apache-2.0 | OK |
| pillow-heif | fotos HEIC del celular | BSD-3 el paquete, pero trae **libheif (LGPL) y x265 (GPL)** en las ruedas | **Dudoso**: si hace falta HEIC, convertir con el ffmpeg de la imagen o decidir con MCE |
| HyperFrames (`npx --yes hyperframes render`) | estilo E3 | Resuelto: Apache-2.0 (CLI 0.9.61) | No se porta así: se instala en la instalación con `npm ci` del lockfile (integridad sha512, sin scripts), se corre con su CLI local (nunca `npx`) y su navegador fijado por sha256 por plataforma (S-055, S-060) |
| Fuentes Poppins, Noto Color Emoji y las de `/usr/local/share/fonts/creativos` | estilos de subtítulos | OFL-1.1 | Resuelto: el editor trae solo fuentes OFL-1.1 en `extras/fuentes`, inventariadas por archivo con sha256 en `LICENSES/fonts.tsv`; no usa fuentes del sistema ni de una carpeta del servidor |

## 5. Pregunta para MCE

**ffmpeg GPL.** El ffmpeg de Debian es GPL porque incluye libx264, libx265, xvid, vid.stab, rubberband y postproc. El motor lo llama como programa aparte y no lo enlaza; el criterio habitual es que eso no contagia la licencia al código del motor, pero la imagen que MCE distribuya sí contiene binarios GPL (con su obligación de ofrecer el código fuente si la imagen se entrega a terceros). Opciones:

1. Dejarlo así (recomendado mientras la imagen corra solo en la infraestructura de MCE y no se distribuya).
2. Compilar un ffmpeg LGPL sin x264/x265 y codificar H.264 con otro codificador (por ejemplo `libopenh264`, BSD), lo que trae algo de calidad y tiempo de render.

[PENDIENTE: decisión de MCE]. Hasta entonces queda la opción 1, que se puede revertir cambiando solo el `Dockerfile`.
