# MCE Studio · Roadmap de implementación

`contract v1.0.0` · 2026-12-16 · **vigente para desarrollar**

Primero se protege y se ordena el repo, después un **corte vertical** completo (carrusel manual de
punta a punta), y recién después IA, historias, reels y publicación. Ningún corte empieza sin que el
anterior pase su control.

---

## 1. Cómo leerlo

| Campo | Valores |
|---|---|
| Prioridad | **P0** bloquea la integración · **P1** MVP · **P2** después |
| Responsable | **A** = Alex + su IA · **B** = equipo de MCE Business · **X** = proveedor externo |
| Complejidad / riesgo | Baja, media, alta |
| Esfuerzo | **Estimación, no compromiso.** Jornadas de Alex trabajando con su IA. Sin medir: ajustala después de la entrega 1 |
| Rutas | De tu repo actual salvo que empiecen con `business-module/`, `engine/`, `harness/`, `kit/` o `docs/integration/` (estructura nueva) |

| Entrega | Contenido | Tareas | Esfuerzo estimado (A) |
|---|---|---|---|
| **E0** Base segura | Respaldo, limpieza, estructura, kit, harness, motor con CLI, modelo de datos | T-01 a T-12 | 15–27 |
| **E1** Carrusel manual | Corte 1 | T-13 a T-18 | 14–23 |
| **E2** Carrusel con IA | Corte 2 + marca | T-20 a T-22 | 7–12 |
| **E3** Historias | Corte 3 + biblioteca + ZIP + versiones | T-23 a T-26 | 9–14 |
| **E4** Reels | Corte 4 + procesos | T-27 a T-33 | 22–37 |
| **E5** Publicación | Corte 5, cuentas propias | T-34 a T-36 | 5–9 (sin T-36) |
| **E6+** | P2 | T-40 en adelante | Se estima al llegar |

```mermaid
flowchart LR
  E0["E0 Base segura (P0)"] --> E1["E1 Carrusel manual (P0)"]
  E1 --> E2["E2 Carrusel con IA (P1)"]
  E1 --> E3["E3 Historias (P1)"]
  E0 --> E4a["Motor: CLI y contenedor (P0)"]
  E4a --> E4["E4 Reels (P1)"]
  E2 --> E4
  E2 --> E5["E5 Publicación propia (P1)"]
  E3 --> E5
  E5 --> E6["P2: clientes, programación, estilos extra"]
```

**Control de cada entrega** (siempre el mismo):

1. Checklist `04_…` del corte en verde, con evidencia.
2. Actualizás `docs/integration/COMPATIBILITY_REPORT.md` y `DECISIONS.md`.
3. Revisión con el prompt de `06_…` §3 en una sesión nueva de tu IA. Corregís todo lo bloqueante y lo importante.
4. Tag `studio-integration-vX.Y.Z`. Le mandás el reporte a MCE **como aviso**: no esperás respuesta.
5. Con 1 a 4 cumplidos, el corte está aprobado y arrancás el siguiente.

MCE integra en paralelo. Si encuentra algo, lo recibís como issue y lo sumás al corte en curso; si es de seguridad o de
aislamiento entre negocios, va primero.

---

## 2. E0 · Base segura (P0)

| Tarea | Depende | Resp. | Complejidad | Riesgo | Esfuerzo |
|---|---|---|---|---|---|
| T-01 Respaldo y rama | — | A | Baja | Bajo | 0,25 |
| T-02 Escaneo de secretos del historial | T-01 | A | Baja | Alto | 0,5–1 |
| T-03 Auditoría y plan | T-01 | A | Media | Medio | 1–2 |
| T-04 Sacar identidad ajena y datos personales | T-02 | A | Media | Medio | 1–2 |
| T-05 Reestructurar el repo | T-04 | A | Media | Medio | 1–2 |
| T-06 Adoptar el kit | T-05 | A | Baja | Bajo | 0,5–1 |
| T-07 Harness | T-06 | A | Media | Medio | 3–5 |
| T-08 CLI del motor | T-05, T-06 | A | Alta | Medio | 3–5 |
| T-09 Contenedor del motor | T-08 | A | Media | Medio | 1,5–3 |
| T-10 Modelo de datos propuesto | T-06 | A, revisa B | Media | Alto | 1,5–2,5 |
| T-11 Base de seguridad | T-07, T-08 | A | Media | Alto | 1–2 |
| T-12 Licencias y autoría | T-04 | A | Media | Alto | 1–1,5 |

### T-01 Respaldo y rama
- **Objetivo:** que nada de lo actual se pueda perder.
- **Descripción:** `git tag backup/pre-integration-AAAA-MM-DD`, rama `backup/pre-integration` y `git bundle create … --all` fuera del repo. Después, rama de trabajo `feat/mce-integration` con hasta dos commits iniciales: lo que tenías sin commitear y este paquete (`docs/integration/specs/`, `kit/`). Nada se pushea sin tu OK, y nunca a `main`.
- **Archivos:** ninguno.
- **Aceptación:** `git bundle verify` OK; tag y rama de respaldo creados (en el remoto, si lo aprobaste); árbol limpio en la rama de trabajo; ningún `.env` ni clave en esos commits; `main` sin cambios.

### T-02 Escaneo de secretos de todo el historial
- **Objetivo:** saber si alguna vez se subió una clave.
- **Descripción:** `gitleaks git --redact --log-opts="--all" .` (o trufflehog) sobre **todas** las ramas, incluidas `descargador-mce` y `transcriptor`. Cada hallazgo real se rota en el proveedor **primero** y después se documenta, sin escribir el valor.
- **Archivos:** todo el historial; foco en `estudio-mce/servidor.py`, `orbita/`, `licencias/`, `instalar/`, `estudio-ia/`.
- **Aceptación:** reporte sin valores en `docs/integration/SECRET_SCAN.md`; cada hallazgo dice rotado, falso positivo o pendiente con responsable. El historial no se reescribe: la clave se rota y queda sin efecto.

### T-03 Auditoría y plan
- **Objetivo:** confirmar con código la matriz del master spec §15.
- **Descripción:** correr lo que hoy funciona, comparar con los documentos, listar diferencias y escribir el plan de migración por cortes.
- **Archivos:** `estudio-mce/`, `motor-edicion/`, `docs/01-arquitectura.md`, `docs/02-motor-y-formatos.md`, `docs/08-pendientes.md`.
- **Aceptación:** `docs/integration/AUDIT.md` y `docs/integration/PLAN.md`; toda fila de la matriz confirmada o corregida con `archivo:línea`.

### T-04 Sacar identidad ajena y datos personales
- **Objetivo:** que lo entregable no tenga otra marca ni datos de nadie.
- **Descripción:** sacar del árbol de trabajo lo que es de otro producto; limpiar prompts, textos y dominios; sacar archivos personales y muestras con personas reales.
- **Archivos:** salen: `dashboard/`, `licencias/`, `cerebro-sinapsis/`, `estudio-ia/`, `pack-anuncios/`, `instalar/`, `orbita/` (queda como referencia del flujo de Meta), `skills-claude/`, `maqueta-app-estudio/`, `editor-app/` (casi igual a `estudio-mce/`: hacé un diff y rescatá lo que solo esté ahí), `estudio-mce/{capcut,local,licencias,paquete}/`, `estudio-mce/licencia*.py`. Se limpian: `estudio-mce/formatos_ia.py`, `estudio-mce/servidor.py` (prompts). Salen por datos personales: `motor-edicion/marca/*.json`, `motor-edicion/subs_*.py`, `estudio-mce/web/muestras/`.
- **Aceptación:** `rg -i "sinapsis|SNP-|apimart|capcut" business-module engine` sin resultados; ninguna cara, nombre ni usuario real en esas carpetas.

### T-05 Reestructurar el repo
- **Objetivo:** separar lo que se entrega de lo que no.
- **Descripción:** crear `business-module/`, `engine/`, `harness/`, `kit/`, `docs/integration/` y `legacy/`. Lo viejo que sirve de referencia va a `legacy/` con `git mv` (conserva historia).
- **Archivos:** `estudio-mce/` y `motor-edicion/` → `legacy/`; README raíz nuevo.
- **Aceptación:** estructura del master spec §5.1; nada en `business-module/` ni `engine/` importa de `legacy/` (test que lo comprueba).

### T-06 Adoptar el kit
- **Objetivo:** compilar contra los contratos reales desde el primer día.
- **Descripción:** copiar `kit/` sin cambios, alias `@studio-kit/contracts`, test que valida todos los fixtures contra los schemas, test que compara `engine.ts` con los JSON Schema.
- **Archivos:** `kit/`, `tsconfig` raíz, `tests/kit/`.
- **Aceptación:** `pnpm typecheck` y los tests del kit en verde; `git diff` del kit contra el original, vacío.

### T-07 Harness
- **Objetivo:** ver y probar el módulo como si estuviera en Business.
- **Descripción:** Next.js 15 con un shell falso marcado como tal, primitivas reales de `kit/ui` por alias (`@/shared/ui/*` y `Page`), selector de persona y negocio (de `kit/fixtures`), mocks de todos los puertos **que comprueban el negocio** de cada id, Postgres local con `business-stub.sql`, almacenamiento en disco.
- **Archivos:** `harness/**`. Reglas de ESLint de Business replicadas para `business-module/` (master spec §4.2).
- **Aceptación:** `pnpm dev` abre Studio con cualquiera de las 8 personas del fixture; cambiar de persona cambia permisos; ESLint rechaza `next/*` dentro de `src/modules/studio`.

### T-08 CLI del motor
- **Objetivo:** un motor sin servidor, sin estado y sin secretos.
- **Descripción:** `studio-engine run|selftest|--version`. Validar `job.json`, bajar entradas con allowlist y tope, emitir NDJSON, códigos 0/1/2/3/4 según `ENGINE_ERROR_POLICY`, SIGTERM. Primeros kinds: `probe` y `thumbnail`. Los demás responden `invalid_input` hasta E4.
- **Archivos:** nuevo `engine/studio_engine/{cli,contract,fetch,ffmpeg,workdir}.py`. Referencia: `motor-edicion/apoyo/`, `estudio-mce/motor/recepcion.py`.
- **Aceptación:** tests de contrato contra `kit/engine/*.schema.json`; `selftest` corre sin red; un test por código de error; SIGTERM limpia el workdir, emite `canceled` y sale con 4.

### T-09 Contenedor del motor
- **Objetivo:** que MCE lo construya y lo corra igual que vos.
- **Descripción:** `Dockerfile` de dos etapas, imagen base fijada por digest, `requirements.lock` con hashes, usuario no root, modelos y fuentes adentro, build de ffmpeg documentado.
- **Archivos:** `engine/Dockerfile`, `engine/requirements.lock`, `engine/.dockerignore`, `engine/README.md`.
- **Aceptación:** `docker run --read-only --tmpfs /tmp --network none --user 10001 … selftest` en verde; reporte de tamaño de imagen, tiempo y RAM.

### T-10 Modelo de datos propuesto
- **Objetivo:** migraciones listas para revisión.
- **Descripción:** `…_studio_core.sql` del master spec §8.1 + pgTAP + adaptador Postgres. La ampliación de `stored_files` la escribe MCE: en tu stub creás la tabla ya ampliada (§8.3).
- **Archivos:** `business-module/supabase/migrations/`, `business-module/supabase/tests/studio.test.sql`, `harness/db/business-stub.sql`.
- **Aceptación:** aplican dos veces sin error; PS-STUDIO-07, 08, 16 y 29 pasan en base; `explain` de cada listado usa índice con 50 000 filas sintéticas. **B** revisa, renumera y aplica.

### T-11 Base de seguridad
- **Objetivo:** que la primera línea ya sea segura.
- **Descripción:** controles del master spec §14 que aplican a E0: validación de archivos por bytes, ffmpeg con argumentos en lista, límites, mensajes seguros, CSP estricta en el harness, auditoría de dependencias en CI.
- **Archivos:** `engine/studio_engine/`, `harness/next.config.*`, CI.
- **Aceptación:** CI falla con `shell=True`, `dangerouslySetInnerHTML`, `innerHTML`, `dangerouslyAllowBrowser` o un secreto; `pnpm audit` y `pip-audit` sin críticos ni altos sin justificar.

### T-12 Licencias y autoría
- **Objetivo:** dejar claro quién es autor de cada pieza y con qué licencia.
- **Descripción:** inventario de dependencias, binarios, modelos, fuentes, imágenes y código de terceros, con licencia y fuente. Declaración de autoría.
- **Archivos:** `docs/integration/AUTHORSHIP_AND_LICENSES.md`, `engine/LICENSES/`.
- **Aceptación:** cada componente tiene licencia y versión; lo dudoso figura como dudoso (ffmpeg con libx264, pillow-heif con x265, HyperFrames, pesos de modelos). Escribís la declaración vos; los términos de entrega se firman aparte y no frenan el desarrollo.

> **Control E0.** Estructura, escaneo, licencias y migraciones con su checklist en verde y la revisión hecha. Con eso arrancás E1.

---

## 3. E1 · Corte 1: carrusel manual (P0)

*Una persona con sesión elige un negocio, entra a Studio, crea un carrusel, sube una foto, edita,
guarda y exporta JPEG; el export queda registrado.*

| Tarea | Depende | Resp. | Complejidad | Riesgo | Esfuerzo |
|---|---|---|---|---|---|
| T-13 Renderer puro en TypeScript | T-06 | A | Alta | Medio | 3–5 |
| T-14 Use cases de proyecto y documento | T-10 | A | Media | Alto | 2–3 |
| T-15 Subida y registro de archivos | T-14 | A | Media | Alto | 1,5–2,5 |
| T-16 Inicio, lista y crear | T-07, T-14 | A | Media | Bajo | 1,5–2,5 |
| T-17 Editor de carrusel | T-13, T-14, T-15 | A | Alta | Medio | 4–7 |
| T-18 Exportar JPEG y registrar | T-13, T-15 | A | Media | Medio | 2–3 |
| T-19 Integrar E1 en Business (en paralelo, no te frena) | Tag de E1 | **B** | Media | Medio | Lo estima MCE |

### T-13 Renderer puro en TypeScript
- **Descripción:** portar el dibujo a `renderPage(doc, page, assets, ctx2d)` sin DOM ni red. Medir y partir texto es una función aparte, reutilizada por el QC de desborde.
- **Archivos:** de `estudio-mce/web/carruseles.js` (`pintarImpacto`, `pintarSuave`, `pintarHistFoto`, combinaciones) a `business-module/src/modules/studio/render/`.
- **Referencia:** antes de portar, generá las imágenes con el código de `legacy/` en un navegador y versión fijados y guardalas en `business-module/tests/studio/reference/`.
- **Aceptación:** mismas entradas, mismo resultado que la referencia, en ese mismo navegador (≤ 0,5 % de píxeles distintos) para los 2 estilos y las 8 combinaciones; corre en Node y en el navegador; cero imports de React o Next.

### T-14 Use cases de proyecto y documento
- **Descripción:** `createProject`, `getProject`, `listProjects`, `saveDocument`, `renameProject`, `setProjectReady`, `archiveProject` + server actions con `RunAction` (`kit/contracts/actions.ts`).
- **Archivos:** `business-module/src/modules/studio/{index.ts,domain/,server/}`, `business-module/src/app/(app)/_actions/studio.ts`. Reemplaza `/api/carruseles` de `estudio-mce/servidor.py`.
- **Aceptación:** PS-STUDIO-01 a 08, 27, 28, 31, 32, 39, 50 y 55 en verde (puros y en base).

### T-15 Subida y registro de archivos
- **Descripción:** `beginUpload` → subida directa → `registerUpload` con bytes iniciales, tipo, píxeles. Tope de imagen: 25 MB. Solo imágenes; video y audio entran con T-31.
- **Archivos:** `business-module/src/modules/studio/server/assets.ts`, `_components/upload-zone.tsx`. Reemplaza `/api/subir` y `estudio-mce/recursos.py`.
- **Aceptación:** PS-STUDIO-09 a 11, 33, 38 (subida), 40, 42 y 49; un PNG renombrado a `.jpg` se guarda con su tipo real o se rechaza; un SVG se rechaza.

### T-16 Inicio, lista y crear
- **Archivos:** `business-module/src/app/(app)/marketing/studio/{page,loading,error}.tsx`, `proyectos/page.tsx`.
- **Aceptación:** pantallas §6.1, §6.2 y §6.9 del design system; paginación por cursor; capturas 1440 y 390.

### T-17 Editor de carrusel
- **Descripción:** lienzo, capas, propiedades, filmstrip, deshacer, guardado automático, conflicto 409, avisos de QC.
- **Archivos:** `business-module/src/app/(app)/marketing/studio/[id]/page.tsx`, `_components/editor/`.
- **Aceptación:** flujo completo solo con teclado; dos pestañas guardando no se pisan; 20 placas sin perder cuadros (§8 del design system).

### T-18 Exportar JPEG y registrar
- **Descripción:** render a tamaño real en el navegador, JPEG sRGB calidad 0,92 (baja sola si pasa 8 MB), subida directa, `registerExport`.
- **Archivos:** `business-module/src/modules/studio/render/export.ts`, `_components/export-dialog.tsx`.
- **Aceptación:** PS-STUDIO-12, 34, 38 (export) y 52; el proyecto `ready` pasa a `exported` con la última placa; 1080x1350 exactos; cancelar a mitad no deja assets; E2E de Playwright de todo el corte en verde.

### T-19 Integrar E1 en Business (B)
- Copia, puertos reales, permisos, menú, flag, migraciones. Vos respondés hallazgos; no tocás Business.

> **Control E1.** El corte completo en el harness, con Postgres real y mocks que comprueban el negocio. Con eso arrancás E2 y
> E3. Cuando MCE lo corra con puertos reales, los ajustes del kit llegan como versión nueva con sus notas.

---

## 4. E2 · Corte 2: carrusel con IA (P1)

| Tarea | Depende | Resp. | Complejidad | Riesgo | Esfuerzo |
|---|---|---|---|---|---|
| T-20 Agente `studio_planner` | E1 | A | Alta | Medio | 3–5 |
| T-21 Borrador en el editor | T-20 | A | Media | Medio | 2,5–4 |
| T-22 Marca desde el ADN de marca | E1 | A | Media | Bajo | 1,5–3 |

| Tarea | Objetivo y descripción | Archivos | Aceptación |
|---|---|---|---|
| T-20 | Propuesta de carrusel o de una placa. `instructions.md` limpio, spec, `postValidate`, `buildDocumentFromPlan` determinista, ≥ 3 evals (uno de inyección) | `business-module/agents/studio_planner/`, `modules/studio/domain/plan.ts`. Base: `estudio-mce/servidor.py` (`/api/carrusel`, `/api/carrusel/una`) y `formatos_ia.py` | PS-STUDIO-21 a 23 y 36; evals con `untrusted-cases.json`; mismo plan → mismo documento; con `AI_MODE=mock` pasa todo sin red |
| T-21 | Pedir, ver, aceptar, descartar; consumo antes del clic | `_components/ai-draft-sheet.tsx`, `ApplyStudioDraft` en `server/` | PS-STUDIO-13 y 38 (IA), 30, 37, 45 (IA) y 54; aceptar crea versión nueva; todos los estados de `StudioAiOutcome` |
| T-22 | Colores, logo y fuentes por `BrandContextPort`. Sin marca cargada, la paleta del estilo y un link a cargarla | `modules/studio/domain/brand.ts`. Reemplaza `/api/marca` | Con `brandEmpty` nada se rompe ni se inventa; el documento guarda la foto de la marca usada |

**B:** registra el agente, el tipo de propuesta y los topes.

---

## 5. E3 · Corte 3: historias (P1)

| Tarea | Depende | Resp. | Complejidad | Riesgo | Esfuerzo |
|---|---|---|---|---|---|
| T-23 Secuencias 9:16 | E1 (IA: E2) | A | Media | Bajo | 3–5 |
| T-24 Biblioteca | E1 | A | Media | Medio | 2,5–4 |
| T-25 ZIP | E1 | A | Baja | Bajo | 0,5–1 |
| T-26 Versiones | E1 | A | Media | Medio | 2,5–4 |

| Tarea | Objetivo y descripción | Archivos | Aceptación |
|---|---|---|---|
| T-23 | Asistente de 3 pasos, etapas, zona segura, sticker como pista, mismo renderer | `_components/story-wizard.tsx`. Base: `carruseles.js`, `servidor.py` (`etapas_de`) | Los 7 objetivos; guías nunca en el export; 1080x1920 |
| T-24 | Fotos, videos, audio, exports; `Sheet` dentro del editor; miniaturas chicas | `marketing/studio/biblioteca/`. Reemplaza `web/recursos.js` | Cursor con 5 000 assets; archivar no borra; la grilla no baja originales |
| T-25 | ZIP en el navegador, en orden, con `caption.txt` | `modules/studio/render/zip.ts` | 20 placas; nombres `01.jpg`…; sin dependencia nueva sin aprobar |
| T-26 | Historial: ver y restaurar (restaurar crea versión nueva) | Migración `…_studio_versions.sql`, `server/versions.ts` | Append-only en base; retención según `[PENDIENTE]` |

---

## 6. E4 · Corte 4: reels (P1)

| Tarea | Depende | Resp. | Complejidad | Riesgo | Esfuerzo |
|---|---|---|---|---|---|
| T-27 Servicio de jobs y pantalla de procesos | T-08, E1 | A | Alta | Alto | 3–5 |
| T-28 Motor: audio y transcripción local | T-09 | A | Media | Medio | 2–3 |
| T-29 Motor: corte en bruto | T-28 | A | Alta | Medio | 4–6 |
| T-30 Motor: render y 4 estilos | T-29 | A | Alta | Alto | 6–10 |
| T-31 Subida de video y audio | T-15, T-27 | A + B | Media | Alto | 1–2 |
| T-32 Editor de reel | T-27, T-29 | A | Alta | Medio | 4–7 |
| T-33 Agente `reel_editor` | T-20, T-29 | A | Media | Medio | 2–4 |

| Tarea | Objetivo y descripción | Archivos | Aceptación |
|---|---|---|---|
| T-27 | Ciclo completo del master spec §12.1: encolar, reclamar, despachar, latido, cancelar, reintentar, vencer, finalizar una vez y promover el siguiente. Despacha también `transcribe` por `TranscriptionRunner` | `modules/studio/server/jobs.ts`, `procesos/`. Reemplaza la cola en memoria de `servidor.py` | PS-STUDIO-13 a 20, 35, 38 y 45 (encolado), 44, 46, 47, 51, 53 y 56; matar el runner a mitad termina en reintento o `expired`, y el negocio queda libre |
| T-28 | `extract_audio`; `transcribe_local` con flag | `engine/studio_engine/jobs/`. Base: `motor-edicion/apoyo/transcribir.py`, `estudio-mce/transcripcion.py` | `TranscriptV1` válido; marcas por palabra ordenadas |
| T-29 | Retomas, silencios, fuera de cámara, murmullos, mirada → `EdlV1` | Base: `motor-edicion/corte_bruto.py`, `mapa_tiempos.py`, `estudio-mce/motor/recepcion.py` | Misma entrada → mismo EDL; fixtures sintéticos con retomas conocidas; reglas documentadas |
| T-30 | Básico, Básico con fotos, Cine, Charla limpia; subtítulos; música con ducking | Base: `estudio-mce/motor/{editar_corto,broll_reel,cine}.py`, `motor-edicion/estilos/E5-cine/`, `E8-charla-limpia/`, `apoyo/subtitular_reel.py`, `mezclar_musica*.sh` (reescritos sin shell) | Salida dentro de `INSTAGRAM_LIMITS` verificada con ffprobe; tiempos y RAM con clips de 30 s, 60 s y 3 min |
| T-31 | Multipart, reintento por parte, registro que encola `probe` con los mismos controles que cualquier job | `server/assets.ts` | PS-STUDIO-41; 2 GB sin pasar por el servidor; un archivo no decodificable queda `rejected` |
| T-32 | Los 5 pasos del design system §6.5 | `_components/reel/` | Se puede cerrar y volver en cada paso; todo con teclado |
| T-33 | Propuesta sobre el EDL: frases, énfasis, fotos, título | `business-module/agents/reel_editor/` | `kit/fixtures/reel-editor-input.json` como entrada base; nunca referencia frases, palabras o fotos inexistentes; evals con `untrusted-cases.json` en el texto de las frases |

**B:** `EngineRunner`, `TranscriptionRunner`, cron del barrido, plataforma del motor, proveedor de transcripción, topes.

---

## 7. E5 · Corte 5: publicación (P1)

| Tarea | Depende | Resp. | Complejidad | Riesgo | Esfuerzo |
|---|---|---|---|---|---|
| T-34 Máquina de estados y pantalla | E2, E3 | A | Media | Alto | 3–5 |
| T-35 Adaptador `SocialPublisher` | T-34 | A | Media | Alto | 2–4 |
| T-36 Conexión, tokens, URL pública de la media, app de Meta | — | **B + X** | Alta | Alto | Externo, sin fecha |

| Tarea | Objetivo y descripción | Archivos | Aceptación |
|---|---|---|---|
| T-34 | Borrador → aprobación del contenido exacto → envío por pasos (`advancePublication`) | Migración `…_studio_publications.sql` (master spec §8.2), `server/publications.ts`, `publicaciones/` | PS-STUDIO-24, 25 y 48; un doble clic publica una vez; caerse entre publicar y registrar no duplica |
| T-35 | Contenedor → estado → publicar, `fetch` inyectado | `modules/studio/publishing/instagram.ts`. Conocimiento: `orbita/orbita.py` | Tests contra respuestas grabadas: OK, en proceso, error, cuota, token vencido; PS-STUDIO-26 y 43 |

Hasta que T-36 exista, en el reporte esto figura como **mock**, y en la UI la salida es exportar y descargar.

---

## 8. P2 · Después del MVP

| Tarea | Qué | Depende de |
|---|---|---|
| T-40 | Publicar en cuentas de clientes y programar | Aprobación de Meta (X) y MCE (B) |
| T-41 | Render en servidor del documento (Node) | Decisión de MCE |
| T-42 | "Pedí cambios" sobre un reel | T-33 |
| T-43 | QC posterior al render (volver a transcribir y detectar repetición) | T-30 |
| T-44 | Limpieza de audio | Licencia y medición |
| T-45 | HEIC | Licencia del decodificador |
| T-46 | Paneles y Explicador (Node + Chrome, imagen aparte) | Licencia y costo de cómputo |
| T-47 | Etiquetado de fotos con IA; imágenes generadas | Proveedor autorizado por MCE |
| T-48 | Mecánicos sin documentar (`motor-edicion/estilos/mecanicos.py`) | Evaluación |

No son funcionalidades y no se planifican: E6 (descartado) y E7 (no existe).

---

## 9. Riesgos del plan

| Riesgo | Señal temprana | Qué hacer |
|---|---|---|
| El renderer portado no coincide con el original | Diferencia de píxeles > 0,5 % en T-13 | Parar y resolver fuentes y medición de texto antes del editor |
| El harness se parece a Business solo por fuera | Un permiso pasa en el harness y falla en MCE | Tests contra fixtures; MCE integra E1 en paralelo y devuelve los hallazgos como issues |
| Render más lento o pesado de lo viable | T-30 supera 4 vCPU / 8 GB o `maxSeconds` | Medir con un estilo antes de portar los otros tres |
| Una licencia bloquea un componente | T-12 lo marca dudoso | Resolver antes de construir encima |
| Cortes demasiado grandes para revisar | Más de ~400 líneas por unidad | Partir por caso de uso, con sus tests |
| Decisiones pendientes de MCE | Master spec §18 | El valor de trabajo es el vigente; queda configurable |
