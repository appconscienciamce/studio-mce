# Reporte de compatibilidad · MCE Studio

| Dato | Valor |
|---|---|
| Versión entregada | `studio-integration-v0.1.0` (E0) · `studio-integration-v0.2.0` (motor E4, §12 bis) · `studio-engine-v0.3.0` (motor híbrido, §12 ter) |
| Commit | ver `CHECKLIST_v0.1.0.md` |
| Contrato del kit | 1.0.0 (kit idéntico al paquete, `diff -r` vacío) |
| Fecha | 2026-12-17 |
| Entrega (E0–E5) | E0 · Base segura |
| Resultado | **Listo con pendientes declarados**: dos revisiones externas; todos sus hallazgos corregidos (S-022, S-025, S-026). CI en verde en GitHub (run 50160744396). Pendiente: firma de autoría de Alex |

## 1. Resumen

E0 no tiene funciones para la persona usuaria: deja la base sobre la que se construyen E1–E5. Hoy hay estructura
nueva del repo, kit integrado y probado, migración de Studio con pgTAP, motor CLI (`probe` y `thumbnail`) en contenedor
endurecido, un harness que imita el shell de Business con 8 personas y CI con controles de seguridad. Una persona
entra a `/marketing/studio` y ve la pantalla vacía según su permiso; todavía no puede crear nada (E1).

## 2. Funcionalidades

| Funcionalidad | Estado | Evidencia | Notas |
|---|---|---|---|
| Inicio de Studio con permisos por rol | parcial | Harness: ws_admin ve todo, contributor lo propio, viewer sin crear, client/ajeno "No tenés acceso" | El botón "Nuevo proyecto" queda deshabilitado hasta E1 |
| Carrusel manual | no iniciada | — | E1 |
| Carrusel con IA | no iniciada | — | E2 |
| Historias | no iniciada | — | E3 |
| Reels | parcial | Motor E4 completo en `feat/engine-e4` (§12 bis) | Pantallas y cola de jobs del módulo: E4 en la rama de integración |
| Publicación | no iniciada | — | E5 |

## 3. Integraciones

**real** = probado contra el servicio verdadero · **mock** = simulado en `harness/` · **pendiente** = sin código.

| Puerto | Estado | Qué se probó | Qué falta para que sea real | Dueño |
|---|---|---|---|---|
| Base (`Queryable` / `WithTransaction`) | **parcial**: Postgres 17 real, pero las tablas de Business son el stub `harness/db/business-stub.sql` y el adaptador es el del harness (`harness/src/harness/db.ts`) | Migración dos veces, pgTAP 30 aserciones, 4 tests de integración con rollback | Correr la migración contra el esquema real de Business y con su adaptador | MCE |
| FileStorage | mock (`DiskFileStorage`, comprueba el negocio de cada id) | 7 tests de mocks | Storage de Business | MCE |
| EngineRunner | mock en el módulo. El motor (CLI y contenedor) corre de verdad, sin mocks, en `selftest`, en `engine-container-check.sh` y en `tests/test_real_download.py` (descarga con el opener y el resolver reales contra un servidor TLS local) | Imagen endurecida, 92 tests, un test por código de salida | El runner de jobs de Business que lanza el contenedor | MCE |
| TranscriptionRunner | mock | `transcribe_local` en el motor, apagado y sin modelo (S-034) | Que MCE elija proveedor o modelo local | MCE |
| StudioAi | mock (apagado) | — | E2; siempre por el puerto, sin claves propias | MCE |
| BrandContextPort | mock | — | E2 | MCE |
| ContentLink | mock | — | E1 | MCE |
| UsageRecorder / BudgetGate | mock (`SwitchBudget`) | Tests de mocks | E4 | MCE |
| RateLimiter | mock (ventana en memoria) | Tests de mocks | E1 | MCE |
| AuditPort | mock (en memoria) | — | E1 | MCE |
| SocialPublisher | pendiente | — | E5 | Alex |
| TokenProvider / PublicMedia | pendiente | — | E5 | MCE |

## 4. Desvíos del contrato

Ninguno. `kit/` no se tocó. Decisiones que no son desvíos pero conviene mirar: S-010 (nombre `media.py`), S-011
(variable nueva `STUDIO_ENGINE_MAX_MEDIA_MS`), S-014 (página del harness), S-015 (shims del harness).

## 5. PS-STUDIO

| Caso | Test | Puro | Base | Resultado |
|---|---|---|---|---|
| PS-STUDIO-07 (FK compuesta) | `studio.test.sql` + `studio-db.int.test.ts` | — | sí | ok |
| PS-STUDIO-08 (FK compuesta en assets) | `studio.test.sql` | — | sí | ok |
| PS-STUDIO-16 (un job de motor por negocio, índice) | `studio.test.sql` | — | sí | ok (la lógica de cola llega en E4) |
| PS-STUDIO-29 (RLS sin policies ni grants) | `studio.test.sql` | — | sí | ok |
| Resto | — | — | — | E1–E5 |

## 6. Migraciones propuestas

| Archivo | Qué hace | Toca tablas de Business | Probada dos veces |
|---|---|---|---|
| `business-module/supabase/migrations/202612171200_studio_core.sql` | Tablas `studio_*` de §8.1, índices, RLS sin policies, revoke a `anon`/`authenticated` | No; referencia `workspaces`, `users`, `stored_files`, `content_pieces` con FK compuestas. Supone `stored_files` ya ampliada (§8.1), como hace `harness/db/business-stub.sql` | Sí (pgTAP + integración) |

MCE renumera el archivo al aplicarlo. El stub de Business (`harness/db/business-stub.sql`) es solo para desarrollo.

## 7. Motor

| kind | 30 s | 60 s | 3 min | RAM máx. | CPU·s |
|---|---|---|---|---|---|
| `selftest` (probe + thumbnail de un clip sintético de 10 s) | 2,4–3,2 s de punta a punta | — | — | ~70 MB | — |
| Medición por duración | Ver §12 bis (motor E4) | | | | |

Imagen: 868 MB, base `python:3.12-slim-bookworm@sha256:44cf1793…8c64`, ffmpeg de Debian `7:5.1.9-0+deb12u1`
(build GPL, ver §11). Medido en el VPS de desarrollo (4 vCPU, 15 GB, Ubuntu), contenedor con `--cpus 4 --memory 8g`.

## 8. Dependencias nuevas

`business-module/` no suma dependencias (usa lo que Business ya tiene: zod, `lucide-react`, primitivas de `kit/ui`).
El motor suma `jsonschema` 4.25.1 (MIT) y sus dependencias MIT/PSF. Detalle en `AUTHORSHIP_AND_LICENSES.md`.

## 9. Seguridad

| Control | Resultado |
|---|---|
| Secretos en todo el historial (gitleaks 8.30.1) | 105 coincidencias, 0 reales (`SECRET_SCAN.md`); en CI con lista de huellas revisadas |
| `pnpm audit --audit-level high` | Sin vulnerabilidades (tras S-016) |
| `pip-audit` del lock del motor | Sin vulnerabilidades |
| Escaneo de la imagen (trivy 0.66.0) | 0 HIGH/CRITICAL con parche tras S-021 (antes 18 de Debian); sin secretos; en CI |
| Escáner propio (`shell=True`, `innerHTML`, `eval`, claves…) | Verde en lo entregable; rojo con 7 casos plantados |
| CSP del harness | Scripts: nonce + `strict-dynamic`, sin `unsafe-inline`. Estilos: `style-src 'self' 'unsafe-inline'` (estilos en línea de Next y de las primitivas); se revisa en E1 con la pantalla real |
| Motor | uid 10001, disco de solo lectura, sin capacidades, sin red en selftest; solo https a hosts permitidos; solo direcciones globales (`is_global`, IPv4 mapeadas incluidas); sin playlists (`-format_whitelist`); todos los streams validados (códec y tope de píxeles) y el cuadro sale del stream validado; plazo cumplido durante la descarga; tamaño por entrada. Riesgo conocido: entre la verificación de DNS y la conexión hay una ventana (rebinding); se cierra con la política de salida de red del contenedor (§12, nota 3) |

## 10. Problemas conocidos y riesgos

| Problema | Impacto | Cómo reproducirlo | Plan |
|---|---|---|---|
| El harness no usa la base en E0 | Ninguno hoy | `pnpm dev` | E1 conecta los use cases |
| El adaptador Postgres de T-10 se corre a E1 | E0 entrega la migración, pgTAP y el `Queryable` del kit; el SQL de los use cases llega con ellos | S-015 | Corrimiento de alcance declarado: E1 |
| La página de Business para Studio no está definida | La ruta vive en el harness | S-014 | Pregunta abajo |

## 11. Avisos para MCE (no frenan el trabajo)

| Tema | Valor que usé | Recomendación |
|---|---|---|
| Cómo recibe una página de Business el `ctx` y el negocio activo | La página del harness arma `ctx` y le pasa todo por props al componente del módulo | Que MCE diga el helper; la página pasa al módulo sin tocar el componente |
| ffmpeg GPL (Debian incluye x264/x265) | Se usa como proceso aparte | Seguir así mientras la imagen no se distribuya fuera de MCE; si no, build LGPL (`AUTHORSHIP_AND_LICENSES.md` §5) |
| Tope de duración de media | `STUDIO_ENGINE_MAX_MEDIA_MS` = 1 200 000 (igual a `rawVideoMaxDurationMs` dev) | Fijar el valor de producción |
| Hosts de descarga del motor | `STUDIO_ENGINE_INPUT_HOSTS` (lista separada por comas) | Poner solo el host de las URLs firmadas del storage de Business |

## 12. Notas para Laureano (cómo integrar lo de E0)

1. **Qué copiar.** `business-module/src/...` espeja las rutas de Business: se copia tal cual. `business-module/supabase/migrations/` se renumera y se aplica con el flujo de MCE. Nada de `harness/`, `legacy/` ni `tools/` viaja.
2. **Reglas que ya chequea el repo.** `pnpm lint` aplica R3/R5/R8/R10/R11 y bloquea HTML inseguro; `pnpm test` incluye `tools/check-boundaries.mjs` (nada entregable importa `legacy/` o `harness/`, tampoco por los alias `@harness/*` del tsconfig de desarrollo; S-026) y `tools/security-scan.mjs`. Conviene sumar las mismas reglas de ESLint al config de Business para la carpeta del módulo.
3. **Motor.** `docker build -t studio-engine engine/`. Se ejecuta por job: `docker run --rm --read-only --tmpfs /tmp --network <red con salida solo al storage> --cap-drop ALL --security-opt no-new-privileges --user 10001 --cpus 4 --memory 8g --tmpfs /work:uid=10001,gid=10001 -v job.json:/job.json:ro -e STUDIO_ENGINE_INPUT_HOSTS=<host del storage> studio-engine run --job /job.json --workdir /work`. Sale NDJSON por stdout y el código de salida sigue `ENGINE_ERROR_POLICY`. `tools/engine-container-check.sh` deja todo eso probado. La red del contenedor tiene que permitir salida **solo** al storage: el motor ya rechaza hosts fuera de la lista y direcciones no globales, pero la política de red es la que cierra la ventana entre DNS y conexión. `--tmpfs /tmp` es obligatorio con `--read-only` (sin él, `selftest` sale con `scratch space`).
4. **Variables del motor.** `STUDIO_ENGINE_WORKDIR_ROOT` (`/work`), `STUDIO_ENGINE_INPUT_HOSTS`, `STUDIO_ENGINE_THREADS` (4), `STUDIO_ENGINE_FFMPEG_PATH`, `STUDIO_ENGINE_MODELS_DIR`, `STUDIO_ENGINE_FONTS_DIR`, `STUDIO_ENGINE_LOCAL_TRANSCRIPTION` (0), `STUDIO_ENGINE_LOG_LEVEL` (info), `STUDIO_ENGINE_MAX_MEDIA_MS`. Ninguna es secreta.
5. **Base.** Para correr lo mismo que el CI: `docker build -t studio-mce-pg:17 harness/db`, levantarlo en `127.0.0.1` y `pnpm test:db` + `pnpm test:integration` (README).
6. **Versión fijada del paquete de media.** `engine/Dockerfile` fija `MEDIA_TOOLS_VERSION=7:5.1.9-0+deb12u1`. Cuando Debian publique una actualización de seguridad, esa versión sale del archivo y el build **falla a propósito**: se sube el valor al nuevo `+deb12uN` y se vuelve a correr `tools/engine-container-check.sh` y el escaneo de la imagen.
7. **Cómo reproducir todo.** El README tiene los comandos; se probaron en un clon limpio con contenedores nuevos de Node 20 y Python 3.12 (evidencia en el checklist).

## 12 bis. Motor E4 · `studio-integration-v0.2.0` (rama `feat/engine-e4`, 2026-12-23)

Esta sección cubre solo el **motor** de E4. La parte del módulo (cola de jobs, subida de video, editor de reel,
`reel_editor`) sigue en `feat/mce-integration`.

| kind | Estado | Evidencia | Notas |
|---|---|---|---|
| `extract_audio` | hecho | Tests FLAC y MP3; sin audio → `unsupported_media` | |
| `rough_cut` | hecho, sin mirada | 9 reglas portadas del editor actual (`ROUGH_CUT_RULES.md`); determinista; fixture del kit; transcripciones fuera de contrato → `invalid_input` | `gazeDetection` emite aviso y sigue (S-029) |
| `render_reel` | hecho | 4 estilos; fotos y música; fuente apaisada y sin audio; textos hostiles salen literales; cada salida comprobada contra `INSTAGRAM_LIMITS.reel` (H.264 1080x1920 30 fps, AAC ≤ 48 kHz y ≤ 128 kb/s, `moov` antes de `mdat`, audio y video arrancan en 0 y difieren < 50 ms) | S-030 a S-033 |
| `transcribe_local` | código hecho, **no disponible en la imagen** | Bandera apagada → `invalid_input`; conversión de palabras a `TranscriptV1` probada | Sin faster-whisper ni modelo en la imagen (S-034). `TranscriptionRunner` sigue **mock** en el módulo |

Integración: el motor corre de verdad en el contenedor endurecido (selftest de los cinco kinds disponibles,
`tools/engine-container-check.sh` en verde). `EngineRunner` del módulo sigue **mock** hasta que Business lance el
contenedor.

Medición en el VPS de desarrollo, contenedor `--cpus 4 --memory 8g --read-only --network none`, fuente sintética
1080x1920 30 fps H.264 8 Mb/s con AAC (`tools/engine-measure.sh`). El reel dura ~80 % de la fuente porque el corte saca
las pausas.

| kind | 30 s | 60 s | 3 min | RAM máx. | CPU·s (3 min) |
|---|---|---|---|---|---|
| `extract_audio` (FLAC 16 kHz mono) | 0,3 s | 0,4 s | 0,6 s | 62 MB | 0,9 |
| `rough_cut` | < 0,1 s | < 0,1 s | < 0,1 s | 31 MB | 0,4 |
| `render_reel` `basic` | 7,0 s | 13,7 s | 44,3 s | 467 MB | 133 |
| `render_reel` `cinema` + música | 7,9 s | 17,6 s | 52,0 s | 758 MB | 127 |

La RAM no crece con la cantidad de cortes (una sola pasada, S-030). Imagen: 869 MB (las fuentes suman 0,6 MB).

## 12 ter. Motor híbrido 0.3.0 · `studio-engine-v0.3.0` (rama `feat/engine-hybrid`, 2026-12-23)

Responde a MCE: S-034 (transcripción local), S-029 (mirada), ARM, modo local sin Docker, modelo de Whisper y
estimación. Detalle de modelos y licencias en `ENGINE_ASSETS.md`; estimación en `ENGINE_NEXT_JOBS.md`.

| Pedido | Estado | Evidencia |
|---|---|---|
| Transcripción local (S-035) | hecho | Imagen `ml`, contenedor endurecido sin red y modelos de solo lectura: 72 s de habla real en 60,7 s (4 vCPU), 171 palabras |
| Mirada con modelo de licencia comercial (S-036) | hecho, detrás de bandera | MediaPipe Face Landmarker, Apache-2.0 (fichas comprobadas). `rough_cut` con mirada: 14,8 s para 72 s, 289 de 289 caras. Test con el modelo real (`STUDIO_ENGINE_TEST_ML=1`, 20 tests) |
| Bajada en el primer uso con checksum (S-037) | hecho | sha256 fijado por archivo y comprobado en cada uso; en contenedor nunca durante un job. Tests de descarga, sha256 cambiado, red caída y archivo adulterado |
| Igual en local y en servidor | hecho | Mismo código y modelos; el CI corre los tests con ffmpeg 6.1 y 9.1 |
| ARM (S-041) | hecho | Imagen multiplataforma; CI `engine-arm64` en `ubuntu-24.04-arm` en verde: construye `runtime` y `ml`, selftest endurecido, baja el modelo de caras |
| Modo local, un comando, Windows y Mac (S-038) | hecho | Linux (VPS): instalación en 15 s con caché, baja ffmpeg 9.1, selftest de los cinco kinds, `doctor` listo. CI `engine-local` en Windows, Mac arm64, Mac Intel y Linux ARM. En Mac Intel, solo el motor base, sin transcripción ni mirada (S-045) |
| Recomendación de Whisper | hecho | `large-v3-turbo` (MIT) por defecto, `small` (MIT) para máquinas chicas. Medición en `ENGINE_ASSETS.md` |
| Estimación de lo del editor actual | hecho | `ENGINE_NEXT_JOBS.md`: 13,5 a 18,5 días de motor, CapCut directo no recomendado |

Comandos del modo local:

```sh
# Mac y Linux
curl -fsSL https://raw.githubusercontent.com/appconscienciamce/studio-mce/studio-engine-v0.3.0/engine/install/install.sh | sh
# Windows (PowerShell)
irm https://raw.githubusercontent.com/appconscienciamce/studio-mce/studio-engine-v0.3.0/engine/install/install.ps1 | iex
```

Después: `studio-engine doctor` (qué puede correr), `studio-engine run --job job.json --workdir <carpeta>` (el
contrato de E4). `STUDIO_ENGINE_ML=0` instala sin transcripción ni mirada. El instalador deja en
`<datos>/engine.json` la ruta del lanzador para el plugin.

Imagen del servidor: `docker build --target ml` para transcripción y mirada, y los modelos con
`docker run ... studio-engine assets fetch whisper-large-v3-turbo face-landmarker` sobre el volumen de
`/opt/studio/models`. El destino por defecto (`runtime`) queda como en E4. Trivy HIGH/CRITICAL: 0 en `ml`.

`EngineRunner` y `TranscriptionRunner` del módulo siguen **mock** hasta que Business lance el motor.

## 12 quater. Entrega completa · `engine-v1.1.0` y `studio-engine-v0.4.0` (rama `entrega-completa`, 2026-12-26)

| Integración | Estado | Evidencia |
|---|---|---|
| Editor local con el motor (transcripción y mirada por `studio-engine run`) | real (en la compu) | Tests del editor y CI `studio-install` |
| Instalación con un comando, fijada al Release `engine-v1.1.0` | real | CI en Windows, Mac Apple, Mac Intel y Linux; instalación desde el Release en el servidor de pruebas |
| Estilos Neón, Puntos, Paneles y Explicador sin red | real | CI en Linux dentro de un espacio sin red |
| IA del editor | va a Business (`ai_provider.py`); en los tests, mock | |
| Windows en ARM | pendiente | OpenCV no publica rueda (S-054) |

Detalle completo, con commits, mediciones y lo que falta: `ENTREGA_FINAL.md`.

## 12 quinquies. Versión 1.1.1 · `engine-v1.1.1` y `studio-engine-v0.4.1` (rama `entrega-completa`, 2026-12-26)

| Integración | Estado | Evidencia |
|---|---|---|
| El archivo del Release se instala solo (`<SOURCE>/install/install.sh` o `install.ps1`) | real | Prueba plugin → fetch → instalación → editor con api 2 en el servidor de pruebas (puerto 8899 con `STUDIO_PORT`, porque ahí el 8800 está ocupado); el 8800 por defecto, en el CI |
| Instalación de alumno desde la dirección raw de un commit fijo, sin `STUDIO_SOURCE` | real | CI `studio-release-install` en Windows, Mac Apple y Linux |
| Navegador de los estilos animados fijado por sha256 por plataforma | real | `pins.CHROME_HS`; `animados.instalar` frena si no coincide |
| Modelos de voz fijados por commit y sha256 de cada archivo | real | `pins.MODELOS_HF`; reinstalación en el servidor de pruebas |
| Once fuentes de subtítulos nuevas (SIL OFL 1.1) y `subtitulos.fuentes` en `GET /api/sesion` | real | Render de 3 s por fuente con libass, sin reemplazos |
| Clips de una toma larga con estilos de fotos | real | `ClipPhotoStyles` en `test_uploads.py` |
| API 2 | sin cambios de contrato | Todo cambio es aditivo (`LOCAL_API.md`) |

Detalle completo, con commits y sha256: sección «v1.1.1» de `ENTREGA_FINAL.md`.

## 13. Declaración

Confirmo que lo marcado como "real" fue probado contra el servicio verdadero (nada figura como real en E0: la base es parcial y el motor corre de verdad pero detrás de un runner mock; el motor en su
contenedor), que no se usan credenciales personales como infraestructura, que no hay secretos ni datos personales, y
que `AUTHORSHIP_AND_LICENSES.md` está completo con sus pendientes marcados.

Nombre y fecha: [PENDIENTE: firma de Alex]
