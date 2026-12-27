# Auditoría · matriz del master spec §15 contra el código

Fecha 2026-12-16 · rama `feat/mce-integration` · base `b797770`. Lectura de código, sin ejecutar la app vieja (la
generación de referencias de píxeles de T-13 se hace con `legacy/` en navegador fijado). Rutas relativas a la raíz.

Resultado: la matriz es correcta en lo grueso; **10 filas corregidas o precisadas** (marcadas **C**).

## 1. Matriz confirmada

| Funcionalidad | Dónde vive | Estado | Nota |
|---|---|---|---|
| Renderer Canvas 2D | `estudio-mce/web/carruseles.js:341` `pintar`, `:377` `pintarHistoria`, `:451` `pintarImpacto`, `:468` `pintarSuave`, `:486` `pintarHistFoto`, `:483` `rotulos` | Confirmado | `COMBOS` `:25-34` = 8 (marca + 7). Contador `:464`; zona segura `:375,385` (arriba 300, abajo 520/760) |
| Export de piezas | `carruseles.js:504` `blobDe` (PNG), `:505` `bajarUna`, `:507` `compartir` | Confirmado | Nombre por defecto de otro producto en `:503` (se limpia) |
| Persistencia de carruseles | `estudio-mce/servidor.py:803` `carruseles`; `:976` tope 60 | Confirmado | El tope solo se aplica al crear |
| Edición manual de textos | `carruseles.js:297,302`; autosave `:325` (900 ms) | Confirmado | |
| Carrusel con IA | `servidor.py:894` `carrusel`, prompt `:923-957`, 4–10 placas `:907` | Confirmado | ApiMart |
| Rehacer una placa | `servidor.py:845` `carrusel_una` | Confirmado | ApiMart |
| Historias: asistente, objetivos, etapas | `carruseles.js:52-61` `OBJETIVOS`; `servidor.py:836` `etapas_de` (3–9) | **C** | **8 objetivos** (4 + 4 en "Más objetivos", incluido "Otro"), no 7. Ver §3 |
| Sticker sugerido | `servidor.py:877,933-934` | Confirmado | Solo texto |
| Reordenar / sacar historias | `carruseles.js:298,308-309` | Confirmado | Mínimo 3 historias; no existe en carruseles |
| ZIP | — | Confirmado: no existe | |
| Mi marca | `servidor.py:719` `marca`; `:188-198` | Confirmado | JSON por huella de llave |
| Biblioteca | `estudio-mce/recursos.py:18` (8 GB), `:15-16` (60 MB foto, 2 GB video); rutas `servidor.py:981,1124,1151,1170` | Confirmado | |
| HEIC → JPEG | `recursos.py:23-30` (pillow-heif) | Confirmado | |
| Etiquetado con visión | `estudio-mce/formatos_ia.py:119` `llm_vision`; `servidor.py:45` | Confirmado | ApiMart |
| Subida hasta 4 GB | `servidor.py:422` `subir`, `:30` | Confirmado | Extensión validada por nombre `:434-435` |
| Transcripción | WhisperX en `motor-edicion/recepcion.py:26-47`; fallback faster-whisper en `formatos_ia.py:69-77` | **C** | `estudio-mce/transcripcion.py` **no** es WhisperX: son los modos CapCut "rápida/calidad" |
| Transcripción con CapCut | `estudio-mce/transcripcion.py:16-103`, `estudio-mce/capcut/*`, `servidor.py:243` | Confirmado → Descartar | El modo "calidad" usa ApiMart (`servidor.py:270`) |
| Corte en bruto | Retomas `motor-edicion/recepcion.py:95-141`; fuera de cámara `:153-173`; murmullos `:174-179`; silencios `:58-78,185`; mirada `motor-edicion/corte_bruto.py:24-67` | **C** (precisado) | Solo la mirada vive en `corte_bruto.py`; el resto en `recepcion.py` |
| "Mi video ya viene editado" | `servidor.py:614-622` (detección), `:311-313`, `:451-454`; `recepcion.py:222,262-266` (`--respetar`) | Confirmado | |
| Revisión del corte | `servidor.py:493` `frases`, `:503` `aprobar`, `:536` `crudo` | Confirmado | Rutas reales `/api/trabajos/{tid}/frases` y `/aprobar` |
| Estilos Básico, Básico con fotos, Cine, Charla limpia | `formatos_ia.py:301-392`; `motor-edicion/apoyo/subtitular_reel.py`, `apoyo/broll_reel.py`; `estilos/E5-cine/cine.py`; `estilos/E8-charla-limpia/charla.py` | **C** | Básico y Básico con fotos llaman a ApiMart (`formatos_ia.py:312`) y "con fotos" genera imágenes: en el motor nuevo el texto llega por EDL/params y las fotos son del negocio. `estudio-mce/motor/*.py` = copias idénticas de `motor-edicion` |
| Música con ducking | `servidor.py:160-185` `mezclar_musica` (sidechaincompress), `:992` | Confirmado | Los `.sh` de `motor-edicion` no se usan |
| Música desde link | `servidor.py:1073`, `:1056` | Confirmado → Descartar | |
| Probar otro estilo | `servidor.py:557` → `:625` `derivar` | Confirmado | |
| Pedí cambios | `servidor.py:576` → `derivar` | Confirmado (parcial) | No recorta |
| Control automático | `servidor.py:335-338` lee `control.md`; lo genera `motor-edicion/corte_bruto.py:125-172` | **C** | **No re-transcribe** (`corte_bruto.py:126-128`): detecta repeticiones, palabras partidas y faltantes sobre la transcripción existente |
| Limpieza de audio | `servidor.py:121-145` (DeepFilterNet) | Confirmado | |
| Textos para publicar | `servidor.py:753`, redes `:747` | Confirmado | IG, TikTok, YouTube |
| E1 neón / E2 puntos | `formatos_ia.py:394-435`, `motor-edicion/tarjetas_neon.py`, `subs_*.py` | **C** | Sus carpetas en `estilos/` solo tienen README y prompts, sin script |
| E3 Paneles / E4 Explicador | E3: `formatos_ia.py:465-493`, `estudio-mce/armar_e3_plan.py`, `npx --yes hyperframes` `:492`. E4: `formatos_ia.py:437-463` → script fuera de este bloque (`estudio-ia/…`) por ruta absoluta del servidor | **C** | No existe `motor-edicion/estilos/E4-*` |
| Mecánicos | `motor-edicion/estilos/mecanicos.py` (ejecutado, `servidor.py:47-49,347-350`) + copia idéntica en `estudio-mce/motor/` | Confirmado | |
| E6 | `motor-edicion/estilos/E6-amarillo-iconos/` | Confirmado: descartado | Scripts existen, fuera de `FORMATOS` |
| E7 | `estilos/E7-lista-de-etapas/README.md` | Confirmado: no existe script | |
| Publicación de reels | `orbita/orbita.py:93` `ig_crear`, `:122` `ig_publicar`, `:132-170` FB; `orbita/conectar.py` | Confirmado | Tokens en `.env` del servidor (no versionado) |
| Imágenes, carruseles, historias | — | Confirmado: no existe | |
| YouTube | `orbita/yt.py:67` | Confirmado → fuera de alcance | |
| Landing | `estudio-mce/web/landing-mce.js:99-100` (CDN sin versión, `dangerouslyAllowBrowser`) | Confirmado → fuera de alcance | |
| Servidor Starlette | `servidor.py:1224-1256` | **C** | **30 `Route` + 1 `Mount`**, no 28 |
| Llaves, licencias, instalador, PWA | `servidor.py:66-94`; `licencias/`; `estudio-mce/licencia*.py`; `instalar/`; `estudio-mce/local/`; `web/sw.js` | Confirmado → Descartar | |
| Cola en memoria | `servidor.py:218` `COLA`, `:379` `obrero`, `:388` | Confirmado | |
| Dashboard, cerebro, MCP, anuncios | carpetas raíz | Confirmado → fuera del repo de integración | |
| Maquetas y demos | `maqueta-app-estudio/`, `estudio-mce/tema/demo/` | **C** | Falta en el spec `estudio-mce/demo/` (otra copia de la app con la landing) → también sale |
| Piel actual | `estudio-mce/web/index.html`, `estudio-mce/tema/` | Confirmado → Descartar | |

## 2. Hallazgos de seguridad del spec (§14, líneas 1054-1060)

| Hallazgo | Evidencia | Estado |
|---|---|---|
| Llave en la URL | `servidor.py:86-88` (`llave_de` acepta `?k=`); usos en `extras.js:116-117`, `musica.js:8`, `recursos.js:8-9`, `carruseles.js:417`, `index.html:615,645` | Confirmado |
| Llave en `localStorage` | `index.html:449,455` | Confirmado |
| Llaves completas como clave | `servidor.py:73` | Confirmado |
| Sin rate limit | Ninguna ruta | Confirmado |
| Tokens de Meta/YouTube junto al procesamiento | `orbita/.env`, `orbita/yt.py:17` | Confirmado |
| `pkill -f` | `servidor.py:551` | Confirmado |
| Extensión por nombre | `servidor.py:434-435` | Confirmado |
| PIL sin tope | `MAX_IMAGE_PIXELS` no se fija en ningún lado; `recursos.py:30` | Confirmado |
| `npx --yes hyperframes` sin versión | `formatos_ia.py:492` | Confirmado |
| SDK por CDN sin pin | `landing-mce.js:99-100` | Confirmado |
| `innerHTML` ~70 | 56 en `web/*.js` + 15 en `index.html` = 71, más 11 `insertAdjacentHTML`/`outerHTML` | Confirmado |
| Error con rutas internas (`servidor.py:376`) | `t["detalle"]` guarda el final del log en `estado.json`; `publico()` (`:115-118`) no lo expone por la API | **C**: fuga en disco, no hacia la persona |
| `curl \| sudo bash` en el instalador | Está en `licencias/instalar.sh:5`, `licencias/licencias.py:79` y copias; `instalar/instalar.py` baja binarios y modelos en ejecución (`:102,123,176,178`) | **C**: otra ubicación |
| Dominios de otro producto | `dashboard/`, `*/licencias/`, `estudio-mce/tema/landing/`, `estudio-mce/demo/` | Confirmado |
| Bug `formatos_ia.py` | `:90`: el `#` comenta `temperature` y `stream` | Confirmado (desaparece con el reemplazo) |
| ApiMart en ajustes | `servidor.py:668-703`; además devuelve los 4 últimos caracteres de la llave (`:715`) | Confirmado |

## 3. Diferencias con el spec (para el reporte a MCE)

1. Rutas del servidor: 30 + 1 mount, no 28.
2. Historias: 8 objetivos, no 7. El kit (`STORY_OBJECTIVES`) gana; si trae 7, "Otro" se resuelve como texto libre del brief. Se revisa en E3.
3. Control automático: no re-transcribe.
4. WhisperX vive en `motor-edicion/recepcion.py`; `transcripcion.py` es CapCut.
5. E4 no tiene carpeta en `estilos/`; E1/E2 sin script propio.
6. Básico y Básico con fotos dependen de ApiMart hoy.
7. Fuga de log interno en disco, no por la API.
8. `curl | sudo bash` está en `licencias/`, no en `instalar/`.
9. `estudio-mce/demo/` no figura en el spec y también sale.
10. `editor-app/` vs `estudio-mce/`: `servidor.py`, `formatos_ia.py`, `recursos.py`, `transcripcion.py` sin diferencias funcionales (solo textos de marca). Solo en `editor-app/`: `subir.sh` (deploy propio, no se rescata) y `web/logo.svg` (marca de otro producto, no se rescata). **Nada que rescatar** antes de sacarla.

## 4. Identidad ajena y datos personales (insumo de T-04)

| Término | Dónde aparece (archivos/apariciones) |
|---|---|
| `sinapsis` | dashboard 28/158, cerebro-sinapsis 24/124, estudio-mce 21/41, editor-app 17/33, docs 11/22, pack-anuncios 8/29, orbita 4/6, licencias 3/7, skills-claude 2/2, motor-edicion 2/2, maqueta 2/3, README 1/3 |
| `apimart` | estudio-ia 15/79, estudio-mce 7/57, editor-app 6/48, docs 8/23, motor-edicion 4/20, instalar 1/14, dashboard 1/5, cerebro 2/3, skills 1/1 |
| `capcut` | estudio-mce 15/149, editor-app 12/129, docs 4/11, motor-edicion 1/2, instalar 1/2 |
| Datos personales | `motor-edicion/marca/*.json` (nombre y usuario real), `motor-edicion/subs_*.py` (nombre real), `estudio-mce/web/muestras/` (17 archivos de personas reales), nombres de personas en comentarios de `estudio-mce/`, `motor-edicion/` y `editor-app/`, valores por defecto con nombre de persona en `formatos_ia.py:416,426,449` |

Lo que pasa a `legacy/` conserva comentarios con nombres: `legacy/` no se entrega, pero antes del primer tag se limpian
los nombres de personas en comentarios de `legacy/` para que el repo no los arrastre.
