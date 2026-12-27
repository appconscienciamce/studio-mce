# MCE Studio · Especificación maestra de integración

`contract v1.0.0` · 2026-12-16 · **vigente para desarrollar**

Studio deja de ser una app aparte y pasa a ser **un módulo nativo de MCE Business**: mismas
personas, mismos negocios, mismos permisos, misma IA, mismos archivos y el mismo diseño. Vos
entregás dos piezas desde tu repo: el **módulo TypeScript** (`business-module/`) y el **motor de
media en Python** (`engine/`, una imagen de contenedor con un CLI estable). El equipo de MCE
Business los revisa, los integra y los despliega.

Este documento es la fuente de verdad funcional y técnica. Los tipos exactos están en `kit/contracts`
(si un texto de este documento y un tipo del kit no coinciden, gana el kit y lo reportás).

---

## 1. Lo esencial en una pantalla

| Tema | Decisión |
|---|---|
| Forma | Un módulo `studio` dentro del monolito de Business + **un** worker de media (`studio-engine`). Nada de microservicios, auth, organizaciones, billing, design system, runtime de IA, almacenamiento ni sistema de agentes propios. |
| Entregables | `business-module/` (TS, reglas de Business, migraciones propuestas, tests contra mocks del kit) y `engine/` (contenedor Python + ffmpeg, CLI `studio-engine run`). `harness/` es tu app de desarrollo y **no se entrega**. |
| Aislamiento | Unidad = **negocio** (`workspace`). Todo use case recibe `ctx: AccessContext`, llama `authorize()` primero y filtra por `workspace_id`. El negocio se deriva de la fila, nunca del body. |
| Historias y carruseles | Documento JSON `StudioDocumentV1` + renderer puro Canvas 2D portado de tu `carruseles.js`. Export JPEG en el navegador, subida directa, validación en servidor. |
| Reels | Jobs en `studio_jobs` ejecutados por `studio-engine` fuera del servidor web. Progreso por polling. |
| IA | Dos agentes (`studio_planner`, `reel_editor`) corridos por el runtime de Business. Salida = propuesta `studio_draft` que una persona acepta. Sin llaves, sin modelos por nombre, sin IA en el navegador. ApiMart se elimina. |
| Publicación | MVP = exportar y descargar. P1 = cuentas propias de MCE. P2 = cuentas de clientes (depende de Meta). Siempre con aprobación humana. |
| Diseño | El de Business ("Tinta y señal"). Ni la piel actual de Studio ni la app de identidad. Ver `02_MCE_STUDIO_DESIGN_SYSTEM.md`. |
| Orden | Corte vertical primero: carrusel manual de punta a punta (P0), después IA, historias, reels y publicación. Ver `03_MCE_STUDIO_IMPLEMENTATION_ROADMAP.md`. |

---

## 2. Contexto del ecosistema (lo que necesitás saber)

| Pieza | Qué es | Relación con Studio |
|---|---|---|
| **MCE Business** | Sistema operativo del negocio: equipo interno, negocios propios y de clientes, agentes de IA bajo aprobación humana | **Es la casa de Studio.** Studio usa sus personas, negocios, permisos, archivos, IA, consumo, auditoría y shell. |
| Proveedor de identidad | Servicio externo. Solo dice **quién** es la persona | Tu módulo nunca lo importa. Tener cuenta no da acceso a nada: el acceso lo da el modelo de permisos de Business. |

Studio no lee ni escribe datos de ninguna otra aplicación.

Vocabulario de Business que vas a ver en todo el paquete:

| Término | Significado |
|---|---|
| Organización (`organization`) | Dueña administrativa. Studio no decide nada por organización salvo topes de consumo (los resuelve Business). |
| Negocio (`workspace` con `kind = 'business'`) | **Unidad de aislamiento.** Todo dato de Studio pertenece a un negocio. En la UI se dice "negocio". |
| Negocio activo | Preferencia de UI (una cookie). **Nunca** es autorización: cada acción lleva el id explícito y se re-autoriza. |
| Pieza (`content_pieces`) | Unidad de producción del módulo Contenido: `reel`, `carousel`, `story` o `long_video` con estados `idea → … → published`. Un proyecto de Studio puede vincularse a una pieza. |
| ADN de marca (`brand_dna`) | Datos de marca del negocio, con un bloque visual (logo, colores, tipografías, notas). Studio lo lee por un puerto. |
| Propuesta (`proposal`) | Lo que produce un agente. Una persona la aprueba o la rechaza en la Bandeja. Los agentes nunca escriben tablas de negocio. |

---

## 3. Propósito y alcance del producto

**Para qué existe Studio:** que una persona de un negocio produzca piezas de Instagram listas para
publicar (historias, carruseles y reels) con la marca de ese negocio, con ayuda de IA bajo su
control, sin salir de Business.

| Área | MVP (P0 + P1) | Después (P2) |
|---|---|---|
| **Historias** | Secuencias 9:16 con objetivo y etapas, estilos Impacto y Suave, paletas, fotos del negocio, sugerencia de sticker (solo como pista), export JPEG por historia y ZIP | Render en servidor, publicación de historias en cuentas de clientes |
| **Carruseles** | 4:5 o 1:1, hasta 20 placas, portada/desarrollo/cierre, caption con hashtags, rehacer una placa con IA, export JPEG y ZIP | Render en servidor para publicación programada sin navegador |
| **Reels** | Subida directa, transcripción, corte en bruto (retomas, silencios), revisión del corte, estilos Básico, Básico con fotos, Cine y Charla limpia, música propia, subtítulos, render MP4 | Paneles, Explicador, estilos con imágenes IA, "Pedí cambios" sobre el corte |
| **Publicación** | Descargar y publicar a mano (MVP); cuentas propias de MCE (P1) | Cuentas de clientes, programación |
| **Futuro (E)** | — | Imágenes generadas con IA (proveedor autorizado, detrás de un puerto), landings, creativos de anuncios, kits de marca avanzados, YouTube |

Fuera de alcance, explícito: módulo Landing actual, CapCut, descarga de música por link, licencias
por máquina, panel/dashboard propio, cerebro/kit de Claude Code para clientes, MCP de skills,
instalador local, anuncios de Meta.

---

## 4. Qué te da Business (y qué tenés que respetar)

### 4.1 Stack

| Capa | Versión | Nota para vos |
|---|---|---|
| Next.js (App Router) | 15.5.x (se queda en 15) | Server Components + Server Actions. Sin pages router. |
| React | 19.2.x | Sin librerías de estado global ni de fetching (no SWR, no react-query): server components + `router.refresh()` + `useTransition`. |
| TypeScript | 5.9.x, `strict` | Sin `any` salvo justificación escrita. |
| Node | ≥ 20.9 (CI en 20) | |
| pnpm | 9.15.9 | `pnpm install --frozen-lockfile` |
| Tailwind | 4.3.x con `@theme` | Sin `tailwind.config`. Tokens en `kit/tokens/tokens.css`. |
| UI | Primitivas propias estilo shadcn sobre `radix-ui` (paquete único `^1.8`), `class-variance-authority`, `lucide-react`, `sonner`, `cmdk`, `tailwind-merge` | Ver `02_MCE_STUDIO_DESIGN_SYSTEM.md`. |
| Validación | zod 4.x | En toda frontera: input de acción, input de use case, salida de IA, cuerpos externos. |
| Base de datos | Postgres 17 vía `pg` (SQL parametrizado, sin ORM) | Regla de diseño: toda consulta filtra por negocio por sí misma (defensa en profundidad). Las FK compuestas y RLS son una red extra. |
| Archivos | Almacenamiento de objetos privado con subida directa desde el navegador y lectura por URL firmada corta | Nunca pasa un archivo por una función del servidor. |
| IA | Runtime de agentes propio de Business | Vos escribís specs de agentes; no llamás proveedores. |
| Hosting | Plataforma serverless (funciones con límite de duración) | El servidor web **nunca** procesa media. |
| Tests | vitest 3 (unit y DB), pgTAP (SQL), Playwright (QA visual) | |
| Lint | ESLint 9 flat + reglas propias | Ver 4.2. |

### 4.2 Reglas de módulo (no negociables)

| # | Regla | Cómo se verifica |
|---|---|---|
| R1 | Todo use case recibe `ctx: AccessContext` primero y llama `authorize()` antes de tocar datos | Test por use case + revisión |
| R2 | Toda consulta de negocio filtra por `workspace_id` (dos excepciones, abajo); referencias entre entidades con FK compuesta `(workspace_id, id)` | Tests cross-tenant + revisión de SQL |
| R3 | Dentro de `src/modules/studio` no se importa `next`, `next/*`, `server-only`, `react` `cache`, ni el SDK de identidad | ESLint `no-restricted-imports` |
| R4 | Tablas nuevas: RLS activado, sin policies, `revoke all ... from anon, authenticated` | Check automático de RLS + pgTAP |
| R5 | Sin borrados físicos: `archived_at` + `on delete restrict`. Nunca SQL manual en producción | Revisión de migraciones |
| R6 | Los agentes nunca escriben tablas: crean propuestas | Tests del applier |
| R7 | Contenido externo (transcripciones, captions, descripciones, texto de imágenes, archivos) es dato, nunca instrucción | Tests de inyección |
| R8 | No se importan internals de otro módulo; solo el `index.ts` público, y lo que necesitás de otros módulos llega por puertos inyectados | ESLint |
| R9 | No inventar datos del negocio; lo desconocido se marca pendiente | Revisión |
| R10 | `modules/studio/index.ts` exporta solo tipos, schemas y helpers puros. El adaptador Postgres vive en `modules/studio/server/` y **no** se re-exporta desde `index.ts` | ESLint `local/no-server-in-client` |
| R11 | Un archivo `"use client"` no importa nada de `server/` ni del cliente de base | ESLint |
| R12 | Código, identificadores y comentarios en inglés. UI y docs de producto en español rioplatense | Revisión |

**Únicas excepciones a R2:** (a) el lookup mínimo `select id, workspace_id … where id = $1`, que solo sirve para
derivar el negocio antes de `authorize()`; la consulta siguiente ya filtra; (b) `listWorkspacesToSweep`, que usa el
cron y devuelve solo ids de negocios. Cualquier otra se considera una falla.

### 4.3 AccessContext y `authorize()`

Tipos exactos en `kit/contracts/access.ts`. Semántica:

| Situación | Resultado |
|---|---|
| La persona no tiene rol en el negocio | `NotFoundError` → **404** (no se revela que existe) |
| Tiene rol, pero el rol no tiene el permiso | `ForbiddenError` → **403** |
| Tiene el permiso con alcance `own` | `authorize()` pasa; el use case verifica después que la fila es suya (`created_by_user_id`) |
| Principal `job` sobre otro negocio o fuera de su techo | 404 |
| Callback de job (`markRunning`, `completeFromEngine`…) | No usa `authorize()` con un permiso: usa `assertJobPrincipal` + la corrida vigente (§12.1). Una persona o un agente reciben 404 |
| Id malformado en la URL | 404 (nunca 500) |

```ts
// Patrón obligatorio de un use case que recibe un id
async function getProject(ctx: AccessContext, projectId: string): Promise<StudioProject> {
  if (!isUuid(projectId)) throw new NotFoundError();
  const row = await findProjectRow(db, projectId);           // excepción (a) de R2: solo id + workspace_id
  if (!row) throw new NotFoundError();
  deps.authorize(ctx, 'workspace:read_internal', row.workspace_id);  // el negocio sale de la FILA
  return loadProject(db, row.workspace_id, projectId);       // la consulta real filtra por workspace_id
}
```

### 4.4 Aislamiento por negocio

- Toda tabla `studio_*` lleva `workspace_id not null` y `unique (workspace_id, id)`.
- Toda referencia a otra fila (proyecto, asset, job, pieza, archivo) es **FK compuesta**, así la base
  rechaza un vínculo entre negocios aunque el código falle.
- Ningún `select`, `update` o `insert` sin `workspace_id` en la condición o en los valores.
- Listas siempre paginadas por cursor (máximo 100 por página).

### 4.5 Convenciones

| Tema | Convención |
|---|---|
| Errores | Los use cases **lanzan** (`kit/contracts/errors.ts`); las acciones devuelven `ActionResult` vía el wrapper de Business. Mensajes en inglés estables + tabla de textos en español (`STUDIO_MESSAGES_ES`). |
| Concurrencia optimista | Input `expectedVersion`; versión vieja → `ConflictError` (409). |
| Fechas | `timestamptz` en base, ISO con offset en DTOs, UI en `es-AR` y zona `America/Argentina/Buenos_Aires`. |
| Dinero | Lo calcula Business. Studio reporta unidades (segundos de CPU, segundos de audio, bytes). |
| Logs | Sin texto de transcripciones, sin datos personales, sin URLs firmadas, sin tokens. |
| Migraciones | `supabase/migrations/YYYYMMDDHHMM_studio_<slug>.sql`, idempotentes, dentro de `begin; … commit;`, solo aditivas. Vos las **proponés**; MCE las revisa, renumera y aplica. Nunca corrés nada contra una base de Business. |
| Commits | Conventional commits, en inglés, sin atribución a IA. |
| Tamaño de cambios | Cortes de hasta ~400 líneas cambiadas, un commit por unidad de trabajo. |

### 4.6 Protocolo de archivos

```
navegador                        servidor (módulo + Business)               almacenamiento
   │ beginStudioUploadAction ──────▶ authorize(studio:use; video y audio además studio:generate)
   │                                 + rate limit
   │                                 FileStorage.beginUpload → stored_files (pending)
   │ ◀────────── { fileId, clientUpload } 
   │ subida directa con token ──────────────────────────────────────────────▶ objeto privado
   │                                 (callback del store → stored_files = ready, lo hace Business)
   │ registerStudioUploadAction ───▶ getFile (mismo negocio) + readRange (magic bytes)
   │                                 imagen: dimensiones y píxeles
   │                                 video/audio: registra `pending` + encola `probe` con los MISMOS
   │                                 controles que cualquier job (§12.1); si niegan, no se crea nada
   │ ◀────────── StudioAsset (ready | pending)
   │ vista previa ──────────────────▶ assetReadUrl → 302 a URL firmada corta
```

Reglas: el tipo se valida por **magic bytes** en el servidor (nunca por extensión ni por lo que dice
el navegador); tamaño máximo por tipo; nombre original solo para mostrar; nunca un archivo de usuario
en una ruta del almacenamiento; nunca un archivo por el body de una acción (hay límite de cuerpo en
las funciones). Archivos grandes: subida multipart.

`probe` OK → el asset pasa a `ready` con medidas y duración. `probe` falla sin reintento → el asset y el archivo
quedan `rejected` con un motivo en palabras. Si el tope o el permiso frenan el registro, la persona ve el motivo y
puede registrar el mismo archivo más tarde, sin volver a subirlo.

### 4.7 IA como abstracción

Vos entregás, por agente: `instructions.md` + un `StudioAgentSpec` (`kit/contracts/ai.ts`) con
schemas de entrada y salida, `buildPrompt` y `postValidate`. Business corre la spec con su runtime:
compuerta de presupuesto, idempotencia, elección de modelo por **tier** (`deep` o `fast`),
reintentos por error de schema, registro de consumo, auditoría y creación de la propuesta.
Detalle en §10.

### 4.8 Patrón de jobs

Estado en la fila (`studio_jobs`), claim atómico (`update … where status in (…) returning`),
idempotencia por clave única **atada al contenido** (`input_hash`), latido (`heartbeat_at`), progreso con escrituras
espaciadas, polling desde la UI cada 2,5–5 s, cancelación confirmada por el runner, barrido por cron, finalización
atómica y promoción automática del siguiente en la cola. Detalle en §12.

---

## 5. Arquitectura objetivo

```mermaid
flowchart LR
  subgraph B["Navegador"]
    UI["Páginas de Studio dentro del shell de Business"]
    RND["Renderer Canvas 2D (puro)"]
  end
  subgraph BIZ["MCE Business"]
    SA["Server actions de Studio"]
    SVC["modules/studio: StudioService"]
    DB[("Postgres: studio_* + tablas de Business")]
    AIRT["Runtime de agentes"]
    WRAP["Wrapper del motor (TS)"]
    CRON["Cron: vencidos y publicaciones programadas"]
    PUB["SocialPublisher + TokenProvider"]
  end
  STORE[("Almacenamiento privado")]
  ENG["studio-engine: contenedor Python + ffmpeg"]
  LLM["Proveedor de IA"]
  META["API de Instagram (P1/P2)"]

  UI --> SA --> SVC --> DB
  UI -- "subida directa con token" --> STORE
  RND --> UI
  SVC -- "StudioAi" --> AIRT --> LLM
  SVC -- "EngineRunner" --> WRAP
  WRAP -- "job.json + URLs firmadas" --> ENG
  ENG -- "GET firmado" --> STORE
  ENG -- "eventos NDJSON" --> WRAP
  WRAP -- "outputs" --> STORE
  WRAP -- "callbacks (principal job)" --> SVC
  CRON --> SVC
  SVC -- "P1/P2" --> PUB --> META
```

### 5.1 Tu repo (estructura objetivo)

```
studio-mce/
  business-module/                 ← ENTREGABLE (a) — espeja rutas de Business
    src/modules/studio/            → index.ts, domain/, render/, validators/, server/
    src/app/(app)/marketing/studio/→ páginas
    src/app/(app)/_actions/studio.ts → server actions
    src/shared/ui/                 → SOLO primitivas genéricas nuevas que proponés (slider, popover, dropzone…)
    agents/studio_planner|reel_editor/ → instructions.md, spec.ts, eval/*.json
    supabase/migrations/           → YYYYMMDDHHMM_studio_*.sql (propuestas)
    supabase/tests/studio.test.sql → pgTAP
    tests/studio/                  → unit (renderer, validadores, contratos, use cases con mocks)
    tests/access/studio-permissions.test.ts → PS-STUDIO puras
    tests/db/studio.test.ts        → PS-STUDIO contra Postgres local, rollback por test
  engine/                          ← ENTREGABLE (b)
    studio_engine/                 → paquete Python (cli.py, jobs/, media/, rules/)
    Dockerfile, requirements.lock, LICENSES/, tests/, fixtures/
  harness/                         ← NO se entrega: Next.js de desarrollo con mocks del kit
    shims/ (solo lo que kit/ui no trae, p. ej. CrumbTitle), mocks/ (puertos), db/business-stub.sql
  kit/                             ← copia sin cambios del kit de MCE
  docs/integration/                → specs/ (este paquete), AUDIT.md, PLAN.md, DECISIONS.md, SECRET_SCAN.md,
                                     AUTHORSHIP_AND_LICENSES.md, COMPATIBILITY_REPORT.md, CHECKLIST_vX.Y.Z.md
  legacy/                          → código anterior solo como referencia de port; fuera de la entrega
```

### 5.2 Dónde termina cada cosa en Business

| En tu repo | En Business | Quién copia |
|---|---|---|
| `business-module/src/modules/studio/**` | `src/modules/studio/**` | MCE |
| `business-module/src/app/(app)/marketing/studio/**` | `src/app/(app)/marketing/studio/**` | MCE |
| `business-module/src/app/(app)/_actions/studio.ts` | `src/app/(app)/_actions/studio.ts` | MCE |
| `business-module/supabase/migrations/*` | `supabase/migrations/*` (renumeradas) | MCE |
| `business-module/agents/<key>/` | Registradas en el runtime de agentes de Business | MCE |
| `business-module/src/shared/ui/*` (primitivas nuevas) | `src/shared/ui/*`, después de una revisión de diseño aparte | MCE |
| `business-module/tests/**`, `business-module/supabase/tests/**` | Mismas rutas | MCE |
| `engine/` | Imagen construida por MCE desde tu `Dockerfile` en un tag | MCE |
| Wiring de puertos, nav, permisos, cron, wrapper del motor, conexiones de Meta | Código de Business | MCE |

---

## 6. Límites del módulo

| Permitido en `business-module/src/modules/studio` | Prohibido |
|---|---|
| `zod`, tipos y schemas del kit | `next`, `next/*`, `server-only`, `react` `cache`, SDK de identidad |
| Puertos inyectados (`StudioDeps`) | Leer variables de entorno (la config llega por `StudioDeps.config`) |
| `Queryable` + SQL parametrizado en `server/` | ORM, `supabase-js`, conexiones propias, service keys |
| Renderer puro sobre `Canvas2D` | SDKs de proveedores de IA, de almacenamiento o de Meta |
| Helpers puros propios | Internals de otros módulos de Business |
| `fetch` inyectado (solo el adaptador de publicación) | `fetch` directo a internet desde use cases |

| Permitido en páginas (`src/app/(app)/marketing/studio`) | Prohibido |
|---|---|
| Primitivas `@/shared/ui/*`, `Page`/`PageHeader`/`Section`, `cn`, `lucide-react`, `sonner` | Un sidebar, topbar, selector de negocio o design system propios |
| Server actions de Studio | Llamar al proveedor de IA o al almacenamiento desde el cliente |
| Componentes cliente de editor (canvas, capas, timeline…) | `innerHTML` / `dangerouslySetInnerHTML` con datos del usuario |
| Librerías nuevas que cumplan §18.1 | Cargar scripts o SDKs desde CDNs en runtime |

| Permitido en `engine/` | Prohibido |
|---|---|
| Python 3.12, ffmpeg/ffprobe, Pillow, numpy, OpenCV headless, faster-whisper (fallback con flag), MediaPipe (detección de mirada) | Secretos, acceso a base, red saliente fuera de la allowlist de entrada |
| Leer `job.json`, bajar inputs firmados, escribir en `<workdir>/out/` | Escribir fuera del workdir, `shell=True`, `pkill`, rutas fijas en el código (las rutas de la imagen son valores por defecto de las variables de §17) |
| Modelos y fuentes horneados en la imagen | Bajar modelos o paquetes en runtime (`npx --yes`, `pip install`) |

---

## 7. Contratos

Fuente: `kit/contracts/*.ts` y `kit/engine/*.schema.json`. Abajo, ejemplos concretos con datos
sintéticos de `kit/fixtures`.

### 7.1 Server actions (UI → módulo)

Cada acción: `'use server'`, parsea con zod, corre el use case dentro del wrapper de Business
(resuelve `ctx` en el servidor, traduce errores), hace `revalidatePath` y devuelve `ActionResult`.

```ts
// business-module/src/app/(app)/_actions/studio.ts (forma; el wrapper real es de Business)
export async function createStudioProjectAction(raw: unknown): Promise<ActionResult<{ id: string }>> {
  return runAction(async ({ ctx, services }) => {           // RunAction: kit/contracts/actions.ts
    const { workspaceId, ...input } = createProjectInputSchema.extend({ workspaceId: uuidSchema }).parse(raw);
    const p = await services.studio.createProject(ctx, workspaceId, input);
    revalidatePath('/marketing/studio');
    return { id: p.id };
  });
}
```

| Acción | Request (ejemplo) | Respuesta OK | Errores típicos |
|---|---|---|---|
| `createStudioProjectAction` | `{ "workspaceId": "00000000-0000-4000-8000-000000000011", "kind": "carousel", "title": "5 errores al empezar", "contentPieceId": "00000000-0000-4000-8000-000000000201" }` | `{ "ok": true, "data": { "id": "00000000-0000-4000-8000-000000000301" } }` | 404 sin rol; 403 viewer; pieza de otro negocio → error |
| `saveStudioDocumentAction` | `{ "projectId": "…0301", "expectedVersion": 4, "document": { "schema": "studio-doc@1", … } }` | `{ "ok": true, "data": { "documentVersion": 5 } }` | `{ "ok": false, "error": "Alguien guardó una versión más nueva. Recargá para ver los cambios." }` |
| `beginStudioUploadAction` | `{ "workspaceId": "…0011", "projectId": "…0301", "contentType": "image/jpeg", "sizeBytes": 2483112, "originalName": "taller.jpg" }` | `{ "ok": true, "data": { "fileId": "…0501", "pathname": "w/…0011/…0501", "clientUpload": { "handleUploadUrl": "/api/<ruta-de-subida>", "maximumSizeInBytes": 26214400, "allowedContentTypes": ["image/jpeg","image/png","image/webp"], "multipart": false } } }` | tipo no permitido; tope; rate limit |
| `registerStudioUploadAction` | `{ "projectId": "…0301", "storedFileId": "…0501", "kind": "image" }` | `{ "ok": true, "data": { "id": "…0401", "kind": "image", "status": "ready", "width": 2160, "height": 2700, … } }` | magic bytes no coinciden → archivo rechazado |
| `registerStudioExportAction` | `{ "projectId": "…0301", "storedFileId": "…0510", "pageId": "p1", "documentVersion": 5 }` | `StudioAsset` con `kind: "image"`, `origin: "export"` | versión distinta, dimensiones ≠ lienzo, tipo no permitido, archivo ya registrado en otro proyecto. No se verifican los píxeles: los genera el navegador |
| `setStudioProjectReadyAction` | `{ "projectId": "…0301", "expectedVersion": 5, "ready": true }` | `StudioProject` en `ready` | 409 versión vieja |
| `enqueueStudioJobAction` | `{ "projectId": "…0303", "kind": "render_reel", "documentVersion": 2, "inputs": { "source.mp4": "…0411", "transcript.json": "…0412", "music.mp3": "…0413" }, "params": { "style": "basic", … }, "idempotencyKey": "render:0303:v2:basic" }` | `StudioJob` en `queued` | 403 sin `studio:generate`; tope de consumo; versión vieja; asset no `ready`; misma clave con otro contenido → 409. Si hay otro en curso **no** es error: queda en cola |
| `getStudioJobAction` | `{ "jobId": "…0605" }` | `StudioJob` (`status`, `progress`, `stage`) | 404 de otro negocio |
| `cancelStudioJobAction` | `{ "jobId": "…0605" }` | Sin despachar: `canceled`. En curso: sigue `running` con `cancelRequestedAt` hasta que el runner confirma | 403 si es de otra persona y sos contributor |
| `requestStudioDraftAction` | `{ "projectId": "…0301", "agent": "studio_planner", "input": { … }, "idempotencyKey": "draft:0301:v5:a" }` | `{ "ok": true, "data": { "status": "proposed", "proposalId": "…0951", "payload": { "target": "document", "baseVersion": 5, … } } }` | Los demás estados de `StudioAiOutcome` llegan con `ok: true` y se muestran con `STUDIO_AI_OUTCOME_ES` |
| `decideStudioDraftAction` | `{ "proposalId": "…0951", "decision": "accept" }` | `{ "ok": true, "data": { "documentVersion": 6 } }` (`discard` → `null`) | 409 si `baseVersion` quedó vieja |

**Quién decide un borrador.** Tu acción llama `StudioService.decideDraft`, que delega en `StudioAi.decideDraft`
(Business). Business registra la decisión y, si es `accept`, llama **tu** `applyDraft`. Vos nunca escribís propuestas.

**Estado del proyecto.** `draft → ready` lo marca una persona. `ready → exported` es automático cuando cada placa de la
versión actual tiene su export (o el render de esa versión terminó bien). Cualquier cambio guardado vuelve a `draft`.
Exportar en `draft` está permitido y no cambia el estado.

### 7.2 Motor: entrada y salida

```bash
studio-engine run --job /work/0605/job.json --workdir /work/0605
```

`job.json` (ver `kit/fixtures/engine-job-render-reel.json`):

```json
{
  "schema": "studio-engine/job@1",
  "jobId": "00000000-0000-4000-8000-000000000605",
  "kind": "render_reel",
  "inputs": [
    { "name": "source.mp4", "url": "https://files.example/signed/source.mp4?sig=PLACEHOLDER", "contentType": "video/mp4", "sizeBytes": 18874368 },
    { "name": "edl.json", "url": "https://files.example/signed/edl.json?sig=PLACEHOLDER", "contentType": "application/json", "sizeBytes": 812 },
    { "name": "transcript.json", "url": "https://files.example/signed/transcript.json?sig=PLACEHOLDER", "contentType": "application/json", "sizeBytes": 1420 },
    { "name": "music.mp3", "url": "https://files.example/signed/music.mp3?sig=PLACEHOLDER", "contentType": "audio/mpeg", "sizeBytes": 2457600 }
  ],
  "params": { "style": "basic", "title": "Cómo arranco el día", "cta": null, "fixedPhrase": null,
              "captions": { "enabled": true, "emphasisWordIndexes": [7] },
              "music": { "input": "music.mp3", "level": "soft" }, "photos": [] },
  "limits": { "maxSeconds": 900, "maxOutputBytes": 314572800, "maxInputBytes": 2147483648 }
}
```

stdout (NDJSON, una línea por evento; la última es terminal):

```
{"type":"progress","pct":0,"stage":"fetching"}
{"type":"log","level":"info","message":"inputs fetched: 4"}
{"type":"progress","pct":55,"stage":"rendering"}
{"type":"result","outputs":[{"name":"final.mp4","path":"out/final.mp4","contentType":"video/mp4","sizeBytes":7340032,"sha256":"<64 hex>","width":1080,"height":1920,"durationMs":2200},{"name":"cover.jpg","path":"out/cover.jpg","contentType":"image/jpeg","sizeBytes":184320,"sha256":"<64 hex>","width":1080,"height":1920}],"metrics":{"cpuSeconds":41.7,"wallSeconds":19.3}}
```

Códigos de salida (`ENGINE_EXIT` y `ENGINE_ERROR_POLICY` en `kit/contracts/engine.ts`; un test de contrato por código):

| Salida | Códigos de error | `retryable` | Qué hace el runner | Qué hace tu módulo |
|---|---|---|---|---|
| 0 | — (último evento `result`) | — | Sube outputs, `completeFromEngine` | `succeeded` |
| 1 | `internal`, o no hubo evento terminal | no | `failFromEngine(internal)` | `failed` |
| 2 | `input_fetch_failed` · `resource_exhausted` · `timeout` | sí | `failFromEngine` | Vuelve a `queued` si quedan intentos: hasta 2 reintentos · 1 · 1 |
| 3 | `invalid_input` · `input_too_large` · `unsupported_media` · `decode_failed` · `media_too_long` · `output_too_large` | no | `failFromEngine` | `failed`; nunca reintenta |
| 4 | `canceled` (SIGTERM) | no | Si hubo pedido de cancelación: `failFromEngine(canceled)`. Si no, la plataforma cortó el proceso: `failFromEngine(runner_error, retryable)` | `canceled` · o reintento |

Ni el motor ni el runner reintentan solos: **el único que decide un reintento es el módulo**, y cada reintento es un
despacho nuevo con `attempt + 1`.

Contratos por `kind`:

| kind | Inputs | Outputs | Notas |
|---|---|---|---|
| `probe` | `source.*` | `probe.json` (`ProbeReportV1`), `thumb.jpg` | Rechaza lo que no decodifica (`unsupported_media`) |
| `extract_audio` | `source.*` | `audio.flac` o `audio.mp3` (16 kHz mono por defecto) | Insumo de la transcripción |
| `transcribe_local` | `audio.*` | `transcript.json` (`TranscriptV1`, `source: "engine_local"`) | Solo con flag; CPU |
| `rough_cut` | `transcript.json`, `source.*` (si `gazeDetection`) | `edl.json` (`EdlV1`) | Determinista: tus reglas de retomas y silencios |
| `render_reel` | `source.*`, `transcript.json`, `edl.json` (si no viene `params.edl`), `music.*`?, `photo_<n>.jpg`? | `final.mp4` (H.264/AAC, 1080x1920, 30 fps, faststart), `cover.jpg` | Respeta límites de Instagram (§12.3) |
| `thumbnail` | `source.*` | `thumb.jpg` | |

`source.*`, `audio.*` y `music.*` significan **exactamente un** input cuyo nombre empieza con ese prefijo. Si falta uno
obligatorio o hay más de uno: `invalid_input`.

`transcribe` (no es del motor): tu módulo lo despacha por `TranscriptionRunner`, que implementa MCE con un proveedor
externo. Entrada: el asset de audio. Salida: un solo `transcript.json` (`TranscriptV1`, `source: "provider"`). Usa los
mismos callbacks, reintentos y límites que los demás jobs, pero no ocupa el lugar del motor en la cola.

Dónde termina cada output (lo hace `completeFromEngine`; los JSON se validan con su schema antes de registrar):

| Output | Destino |
|---|---|
| `probe.json` | No es un asset: completa medidas, duración y `metadata` del asset fuente y lo pasa a `ready` |
| `thumb.jpg`, `cover.jpg` | Asset `image` |
| `audio.*` | Asset `audio` |
| `transcript.json` | Asset `transcript` |
| `edl.json` | Asset `edl`. El editor lo propone; pasa al documento cuando la persona aprueba el corte y guarda |
| `final.mp4` | Asset `render` |

Al encolar `render_reel`, el servidor arma `params.edl` desde el **documento guardado** en `documentVersion`. Lo que el
cliente mande en `params.edl` se ignora.

### 7.3 IA: borrador en el editor

```json
{
  "status": "proposed",
  "runId": "00000000-0000-4000-8000-000000000901",
  "proposalId": "00000000-0000-4000-8000-000000000951",
  "payload": {
    "target": "document",
    "projectId": "00000000-0000-4000-8000-000000000301",
    "baseVersion": 5,
    "document": { "schema": "studio-doc@1", "kind": "carousel", "canvas": "carousel_4x5", "…": "…" },
    "notes": "Usé la foto del taller en la portada."
  }
}
```

### 7.4 Puertos

`kit/contracts/ports.ts`. Resumen:

| Puerto | Implementa | Para qué |
|---|---|---|
| `Queryable`, `WithTransaction` | Business | SQL parametrizado y transacciones (savepoints en tests) |
| `FileStorage` | Business | Intención de subida, metadatos, bytes iniciales, URL firmada, rechazo |
| `EngineRunner` | Business | Despachar y cancelar jobs del motor. Idempotente por `(jobId, attempt)`; no reintenta solo |
| `TranscriptionRunner` | Business | Lo mismo para `transcribe`, con un proveedor externo |
| `StudioJobCallbacks` | **Vos** (parte de `StudioService`) | `markRunning`, `reportProgress`, `completeFromEngine`, `failFromEngine`, `expireOverdue` |
| `StudioSweepQueries` | **Vos** (desde `server/`) | `listWorkspacesToSweep`: qué negocios tiene que barrer el cron |
| `StudioAi` | Business | Correr un agente, devolver la propuesta y registrar la decisión |
| `ApplyStudioDraft` | **Vos** | Applier de la propuesta `studio_draft` |
| `BrandContextPort` | Business | ADN de marca visual + texto para agentes |
| `ContentLink` | Business | Leer piezas de Contenido del mismo negocio |
| `UsageRecorder`, `BudgetGate` | Business | Registrar unidades y chequear topes antes de gastar |
| `RateLimiter` | Business | Límites por persona y negocio |
| `AuditPort` | Business | Registro de acciones sensibles |
| `SocialPublisher` | **Vos** (adaptador TS puro, P1) | Flujo oficial contenedor → estado → publicar |
| `PublicMedia` | Business | URL que Meta puede bajar |
| `TokenProvider` | Business | Token de la cuenta conectada, solo en servidor |
| `PageRenderer` | **Vos** | `renderPage(doc, page, assets, ctx2d)` |
| `Clock`, `IdGenerator`, `StudioConfig` | Business | Tiempo, ids y configuración inyectados |
| `RunAction`, `StudioServices` (`actions.ts`) | Business | Borde de las server actions |
| `CreateStudioService`, `CreateInstagramPublisher` | **Vos** | Las dos fábricas que exportás |

**Ids que cruzan un puerto.** Todo método que recibe un `fileId` o `connectionId` recibe también el `workspaceId` de la
fila ya autorizada. Quien implementa el puerto comprueba que coincidan y responde `NotFoundError`. Tus mocks hacen lo mismo.

---

## 8. Modelo de datos (propuesta D5)

Convenciones: PK `uuid default gen_random_uuid()`; `workspace_id` + `unique (workspace_id, id)`; FKs
compuestas; enums como `text` + `CHECK`; `created_at`/`updated_at` con el trigger `set_updated_at()`
de Business; `archived_at` en vez de borrar; `on delete restrict`; RLS activo sin policies y `revoke
all` para `anon` y `authenticated`; todo FK indexado.

| Tabla | Para qué | Columnas clave | Restricciones e índices |
|---|---|---|---|
| `studio_projects` | Un proyecto (historia, carrusel o reel) | `kind`, `title`, `status`, `content_piece_id`, `document jsonb`, `document_version`, `created_by_user_id`, `updated_by_user_id`, `archived_at` | `status='archived' ⇔ archived_at not null`; documento ≤ 512 KB; FK compuesta a `content_pieces`; índice `(workspace_id, updated_at desc) where archived_at is null` |
| `studio_project_versions` (P1) | Snapshots append-only | `project_id`, `version`, `document`, `created_by_user_id` | `unique (workspace_id, project_id, version)`; trigger append-only |
| `studio_assets` | Toda media de Studio | `stored_file_id`, `project_id`, `kind`, `origin`, `status`, `content_type`, `size_bytes`, `width`, `height`, `duration_ms`, `sha256`, `source_job_id`, `metadata` | `unique (workspace_id, stored_file_id)`; FK compuesta a `stored_files`, `studio_projects`, `studio_jobs`; `kind` coherente con `content_type`; metadata ≤ 16 KB |
| `studio_jobs` | Jobs de motor y transcripción | `kind`, `status`, `progress`, `stage`, `idempotency_key`, `input_hash`, `input`, `result`, `error_code`, `error_message`, `attempts`, `max_attempts`, `cancel_requested_at`, `dispatched_at`, `heartbeat_at`, `deadline_at`, `runner_ref`, `started_at`, `finished_at` | `unique (workspace_id, idempotency_key)`; **un solo job de motor en vuelo por negocio** (despachado o corriendo; índice único parcial); índice de barrido por `deadline_at` |
| `studio_publications` (P1/P2) | Publicaciones y su máquina de estados | `project_id`, `connection_id`, `media_type`, `caption`, `status`, `scheduled_for`, `approved_by_user_id`, `approved_at`, `approved_content_sha256`, `external_container_id`, `external_media_id`, `permalink`, `error_code`, `attempts`, `locked_until` | Los estados que salen del sistema exigen aprobación completa; caption y fecha solo cambian en `draft`; cuenta, tipo y proyecto nunca (trigger) |
| `studio_publication_items` (P1/P2) | Assets de una publicación, ordenados | `publication_id`, `asset_id`, `position` | `unique (workspace_id, publication_id, position)`; FKs compuestas; se agregan solo en `draft` y no cambian |

Consumo y agentes **no** tienen tablas nuevas: van al registro de consumo y a las corridas de
agentes de Business, a través de los puertos.

`createProject` comprueba además que el negocio sea `kind = 'business'`: la FK acepta cualquier `workspace`.

### 8.1 SQL de referencia: núcleo

```sql
-- supabase/migrations/YYYYMMDDHHMM_studio_core.sql  (PROPUESTA; MCE revisa, renumera y aplica)
begin;

create table if not exists studio_projects (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  kind text not null check (kind in ('story_sequence', 'carousel', 'reel')),
  title text not null check (char_length(btrim(title)) between 1 and 200),
  status text not null default 'draft' check (status in ('draft', 'ready', 'exported', 'archived')),
  content_piece_id uuid,
  document jsonb,                                   -- null only for a reel before its first upload
  document_version int not null default 1 check (document_version >= 1),
  created_by_user_id uuid not null references users (id) on delete restrict,
  updated_by_user_id uuid not null references users (id) on delete restrict,
  archived_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  foreign key (workspace_id, content_piece_id) references content_pieces (workspace_id, id) on delete restrict,
  check ((status = 'archived') = (archived_at is not null)),
  check (document is not null or kind = 'reel'),
  -- safety net only: the 512 KB limit is checked in the use case over JSON.stringify bytes (jsonb text is longer)
  check (document is null or octet_length(document::text) <= 1048576)
);
create index if not exists studio_projects_list_idx on studio_projects (workspace_id, updated_at desc) where archived_at is null;
create index if not exists studio_projects_kind_idx on studio_projects (workspace_id, kind, updated_at desc) where archived_at is null;
create index if not exists studio_projects_piece_idx on studio_projects (workspace_id, content_piece_id) where content_piece_id is not null;
create index if not exists studio_projects_created_by_idx on studio_projects (created_by_user_id);
create index if not exists studio_projects_updated_by_idx on studio_projects (updated_by_user_id);

create table if not exists studio_jobs (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  project_id uuid,
  kind text not null check (kind in ('probe', 'extract_audio', 'transcribe', 'transcribe_local', 'rough_cut', 'render_reel', 'thumbnail')),
  status text not null default 'queued' check (status in ('queued', 'running', 'succeeded', 'failed', 'canceled', 'expired')),
  progress smallint not null default 0 check (progress between 0 and 100),
  stage text check (stage is null or stage ~ '^[a-z_]{1,40}$'),
  idempotency_key text not null check (idempotency_key ~ '^[A-Za-z0-9:_-]{8,128}$'),
  input_hash text not null check (input_hash ~ '^[0-9a-f]{64}$'),   -- sha256 of canonicalJson({projectId, kind, inputs, params, documentVersion})
  input jsonb not null check (octet_length(input::text) <= 1048576),   -- params.edl of a long video is large
  result jsonb check (result is null or octet_length(result::text) <= 65536),
  error_code text check (error_code is null or char_length(error_code) <= 40),
  error_message text check (error_message is null or char_length(error_message) <= 500),
  attempts int not null default 0 check (attempts >= 0),
  max_attempts int not null default 3 check (max_attempts between 1 and 5),
  cancel_requested_at timestamptz,
  dispatched_at timestamptz,                        -- set by the atomic claim; null = waiting for its turn
  heartbeat_at timestamptz,
  deadline_at timestamptz not null,
  runner_ref text check (runner_ref is null or char_length(runner_ref) <= 200),
  started_at timestamptz,
  finished_at timestamptz,
  created_by_user_id uuid not null references users (id) on delete restrict,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  unique (workspace_id, idempotency_key),
  foreign key (workspace_id, project_id) references studio_projects (workspace_id, id) on delete restrict,
  check ((finished_at is not null) = (status in ('succeeded', 'failed', 'canceled', 'expired'))),
  check (status <> 'running' or (dispatched_at is not null and heartbeat_at is not null and runner_ref is not null))
);
-- one engine job in flight (claimed or running) per business; transcription runs elsewhere and does not count
create unique index if not exists studio_jobs_one_in_flight_idx on studio_jobs (workspace_id)
  where dispatched_at is not null and status in ('queued', 'running') and kind <> 'transcribe';
create index if not exists studio_jobs_active_idx on studio_jobs (workspace_id, status, created_at) where status in ('queued', 'running');
create index if not exists studio_jobs_sweep_idx on studio_jobs (deadline_at) where status in ('queued', 'running');
create index if not exists studio_jobs_project_idx on studio_jobs (workspace_id, project_id, created_at desc);
create index if not exists studio_jobs_created_by_idx on studio_jobs (created_by_user_id);

create table if not exists studio_assets (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  project_id uuid,
  stored_file_id uuid not null,
  kind text not null check (kind in ('image', 'video', 'audio', 'subtitle', 'transcript', 'edl', 'render')),
  origin text not null check (origin in ('upload', 'export', 'engine', 'ai')),
  status text not null default 'pending' check (status in ('pending', 'ready', 'rejected')),
  content_type text not null check (char_length(content_type) between 3 and 100),
  size_bytes bigint not null check (size_bytes >= 1),
  width int check (width is null or width between 1 and 20000),
  height int check (height is null or height between 1 and 20000),
  duration_ms int check (duration_ms is null or duration_ms >= 0),
  sha256 text check (sha256 is null or sha256 ~ '^[0-9a-f]{64}$'),
  source_job_id uuid,
  metadata jsonb not null default '{}'::jsonb check (octet_length(metadata::text) <= 16384),
  created_by_user_id uuid references users (id) on delete restrict,   -- null when the engine created it
  archived_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  unique (workspace_id, stored_file_id),
  foreign key (workspace_id, stored_file_id) references stored_files (workspace_id, id) on delete restrict,
  foreign key (workspace_id, project_id) references studio_projects (workspace_id, id) on delete restrict,
  foreign key (workspace_id, source_job_id) references studio_jobs (workspace_id, id) on delete restrict,
  check (origin <> 'engine' or source_job_id is not null),
  check (case kind
    when 'image' then content_type like 'image/%'
    when 'video' then content_type like 'video/%'
    when 'audio' then content_type like 'audio/%'
    when 'render' then content_type = 'video/mp4'
    when 'subtitle' then content_type = 'text/vtt'
    else content_type = 'application/json' end)
);
create index if not exists studio_assets_list_idx on studio_assets (workspace_id, kind, created_at desc) where archived_at is null;
create index if not exists studio_assets_project_idx on studio_assets (workspace_id, project_id) where project_id is not null;
create index if not exists studio_assets_job_idx on studio_assets (workspace_id, source_job_id) where source_job_id is not null;
create index if not exists studio_assets_created_by_idx on studio_assets (created_by_user_id) where created_by_user_id is not null;

-- updated_at triggers (Business function)
drop trigger if exists studio_projects_set_updated_at on studio_projects;
create trigger studio_projects_set_updated_at before update on studio_projects for each row execute function set_updated_at();
drop trigger if exists studio_jobs_set_updated_at on studio_jobs;
create trigger studio_jobs_set_updated_at before update on studio_jobs for each row execute function set_updated_at();
drop trigger if exists studio_assets_set_updated_at on studio_assets;
create trigger studio_assets_set_updated_at before update on studio_assets for each row execute function set_updated_at();

-- deny-all for the browser roles
alter table studio_projects enable row level security;
alter table studio_jobs enable row level security;
alter table studio_assets enable row level security;
revoke all on table studio_projects, studio_jobs, studio_assets from anon, authenticated;

commit;
```

Otras migraciones:

| Archivo | Contenido | Quién |
|---|---|---|
| `…_studio_versions.sql` (P1) | `studio_project_versions` + trigger append-only | La proponés vos |
| Ampliación de `stored_files` | Propósito `'studio_media'`, tipos de `STUDIO_MEDIA_TYPES` y tope de tamaño para ese propósito | **La escribe MCE**: cambia reglas de una tabla de Business (hay que reemplazar CHECKs, así que no es solo aditiva). Vos no la proponés; en tu stub creás la tabla ya ampliada (§8.3) |

### 8.2 SQL de referencia: publicaciones (P1)

```sql
-- supabase/migrations/YYYYMMDDHHMM_studio_publications.sql  (PROPUESTA)
begin;

create table if not exists studio_publications (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  project_id uuid not null,
  connection_id uuid not null,                      -- MCE adds the composite FK (workspace_id, connection_id)
  media_type text not null check (media_type in ('image', 'carousel', 'reel', 'story')),
  caption text check (caption is null or char_length(caption) <= 2200),
  status text not null default 'draft' check (status in
    ('draft', 'pending_approval', 'approved', 'scheduled', 'publishing', 'published', 'failed', 'canceled')),
  scheduled_for timestamptz,
  approved_by_user_id uuid references users (id) on delete restrict,
  approved_at timestamptz,
  approved_content_sha256 text check (approved_content_sha256 is null or approved_content_sha256 ~ '^[0-9a-f]{64}$'),
  external_container_id text check (external_container_id is null or char_length(external_container_id) <= 200),
  external_media_id text check (external_media_id is null or char_length(external_media_id) <= 200),
  permalink text check (permalink is null or permalink ~ '^https://'),
  error_code text check (error_code is null or char_length(error_code) <= 40),
  attempts int not null default 0 check (attempts >= 0),
  locked_until timestamptz,                         -- claim of one advancePublication step
  created_by_user_id uuid not null references users (id) on delete restrict,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (workspace_id, id),
  foreign key (workspace_id, project_id) references studio_projects (workspace_id, id) on delete restrict,
  check (status not in ('approved', 'scheduled', 'publishing', 'published')
    or (approved_at is not null and approved_by_user_id is not null and approved_content_sha256 is not null)),
  check (status <> 'scheduled' or scheduled_for is not null)
);
create index if not exists studio_publications_list_idx on studio_publications (workspace_id, created_at desc);
create index if not exists studio_publications_due_idx on studio_publications (scheduled_for) where status = 'scheduled';
create index if not exists studio_publications_active_idx on studio_publications (workspace_id) where status = 'publishing';
create index if not exists studio_publications_project_idx on studio_publications (workspace_id, project_id);
create index if not exists studio_publications_created_by_idx on studio_publications (created_by_user_id);
create index if not exists studio_publications_approved_by_idx on studio_publications (approved_by_user_id) where approved_by_user_id is not null;

create table if not exists studio_publication_items (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references workspaces (id) on delete restrict,
  publication_id uuid not null,
  asset_id uuid not null,
  position smallint not null check (position between 1 and 20),
  created_at timestamptz not null default now(),
  unique (workspace_id, publication_id, position),
  foreign key (workspace_id, publication_id) references studio_publications (workspace_id, id) on delete restrict,
  foreign key (workspace_id, asset_id) references studio_assets (workspace_id, id) on delete restrict
);
create index if not exists studio_publication_items_asset_idx on studio_publication_items (workspace_id, asset_id);

-- what was approved cannot change: caption and schedule only in draft; account, type, project and assets never
create or replace function studio_publications_guard() returns trigger language plpgsql set search_path = '' as $$
begin
  if (new.workspace_id, new.project_id, new.connection_id, new.media_type)
     is distinct from (old.workspace_id, old.project_id, old.connection_id, old.media_type) then
    raise exception 'Studio publication identity is immutable';
  end if;
  if (new.caption, new.scheduled_for) is distinct from (old.caption, old.scheduled_for) and new.status <> 'draft' then
    raise exception 'Studio publication changed after approval';
  end if;
  if new.status = 'draft' then
    new.approved_at := null; new.approved_by_user_id := null; new.approved_content_sha256 := null;
  end if;
  return new;
end $$;
drop trigger if exists studio_publications_guard on studio_publications;
create trigger studio_publications_guard before update on studio_publications for each row execute function studio_publications_guard();

create or replace function studio_publication_items_guard() returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_op <> 'INSERT' then raise exception 'Studio publication items are immutable'; end if;
  if not exists (select 1 from public.studio_publications p
                 where p.workspace_id = new.workspace_id and p.id = new.publication_id and p.status = 'draft') then
    raise exception 'Studio publication items can only be added in draft';
  end if;
  return new;
end $$;
drop trigger if exists studio_publication_items_guard on studio_publication_items;
create trigger studio_publication_items_guard before insert or update or delete on studio_publication_items
  for each row execute function studio_publication_items_guard();

drop trigger if exists studio_publications_set_updated_at on studio_publications;
create trigger studio_publications_set_updated_at before update on studio_publications for each row execute function set_updated_at();

alter table studio_publications enable row level security;
alter table studio_publication_items enable row level security;
revoke all on table studio_publications, studio_publication_items from anon, authenticated;

commit;
```

### 8.3 Tablas de Business que referenciás (stub para tu harness)

Solo estas, y solo estas columnas. Creá `harness/db/business-stub.sql` con ellas para correr tus
migraciones y tests de base en local:

| Tabla | Columnas que podés usar | Cómo la usás |
|---|---|---|
| `workspaces` | `id`, `org_id`, `kind`, `slug`, `name`, `archived_at`; `unique (org_id, id)` | FK de toda tabla `studio_*` |
| `users` | `id`, `archived_at` | FKs `*_user_id` |
| `stored_files` | `id`, `org_id`, `workspace_id`, `owner_user_id`, `purpose`, `pathname`, `content_type`, `size_bytes`, `original_name`, `status`, `archived_at`; `unique (workspace_id, id)`. Copiá en el stub estas reglas: `status in ('pending','ready','rejected')`; para `purpose = 'studio_media'`, `org_id` y `workspace_id` obligatorios y `content_type` de `STUDIO_MEDIA_TYPES`; imágenes ≤ 26214400 bytes | FK compuesta desde `studio_assets`. **Solo lectura** para vos: la escribe Business por `FileStorage` |
| `content_pieces` | `id`, `workspace_id`, `title`, `format`, `status`, `target_date`, `archived_at`; `unique (workspace_id, id)` | FK compuesta desde `studio_projects`. **Solo lectura** (por `ContentLink`) |
| función `set_updated_at()` | trigger `before update` que pone `updated_at = now()` | Triggers de `studio_*` |

---

## 9. Permisos (D6)

Permisos nuevos que MCE suma a la tabla de Business (propuestos):

| Permiso | client | viewer | contributor | editor | ws_admin |
|---|---|---|---|---|---|
| `workspace:read_internal` (ver Studio) | — | todo | todo | todo | todo |
| `studio:use` (crear/editar proyectos, subir imágenes, exportar) | — | — | **propio** | todo | todo |
| `studio:generate` (IA y **todo** job: también `probe`, por eso subir video o audio lo pide) | — | — | **propio**, dentro de topes | todo | todo |
| `studio:publish` (crear y aprobar publicaciones) | — | — | — | todo | todo |

- `client` no ve Studio en el MVP: el ítem de menú no aparece y las páginas responden 403.
- "Propio" = filas con `created_by_user_id` = la persona. Un contributor ve todo el negocio (lectura)
  pero solo modifica lo suyo.
- Las acciones de un agente se limitan a la intersección de su techo y los permisos de la persona por
  la que actúa. Ningún agente tiene `studio:publish` ni dispara jobs del motor.
- Los principals `studio_engine` y `studio_sweep` son de **un** negocio y su techo es de solo lectura. Escriben
  únicamente a través de los callbacks, que exigen esa identidad y la corrida vigente (§12.1).
- "Propio" también vale para el proyecto destino: un contributor no sube ni exporta a un proyecto ajeno.

### 9.1 Suite obligatoria PS-STUDIO

Usá `kit/fixtures/access-contexts.json`. Cada caso es un test automatizado (puro con mocks y, si toca datos, también
contra Postgres). Para los casos con un permiso quitado, usá una variante de `authorize` en el test.

| Id | Caso | Esperado |
|---|---|---|
| PS-STUDIO-01 | `outsider` (sin rol) lista, lee o crea en Negocio Demo | 404 |
| PS-STUDIO-02 | `viewer` lee un proyecto; intenta crear, guardar, subir o exportar | lee OK; escribir 403 |
| PS-STUDIO-03 | `client` abre Studio | 403 en páginas y acciones; ítem de menú oculto |
| PS-STUDIO-04 | `contributor` edita su proyecto; edita el de `contributor_2` | OK; 403 |
| PS-STUDIO-05 | `editor` edita cualquier proyecto del negocio | OK |
| PS-STUDIO-06 | `projectId` de un negocio con `workspaceId` de otro en el body | 404: el negocio sale de la fila |
| PS-STUDIO-07 | Insertar un `studio_assets` de otro negocio en un proyecto | Rechazo por FK compuesta |
| PS-STUDIO-08 | Vincular una pieza (`content_piece_id`) de otro negocio | Error; la FK compuesta también lo rechaza |
| PS-STUDIO-09 | Pedir una subida sin `studio:use` | 403 o 404, sin crear fila |
| PS-STUDIO-10 | Subir un tipo o tamaño fuera de regla, o bytes que no coinciden con el tipo declarado | Rechazo; nunca queda un archivo `ready` |
| PS-STUDIO-11 | Persona de otro negocio pide leer un asset | 404 |
| PS-STUDIO-12 | Registrar un export con magic bytes o dimensiones inválidas | `ValidationError`, sin asset |
| PS-STUDIO-13 | Encolar un job o pedir IA sin `studio:generate` | 403, sin gasto |
| PS-STUDIO-14 | Encolar con `BudgetGate` denegando | Error de tope; **no** se crea el job ni se despacha ni se registra consumo |
| PS-STUDIO-15 | Encolar dos veces con la misma `idempotencyKey` y el mismo contenido | Mismo job, un solo `dispatch` |
| PS-STUDIO-16 | Segundo job de motor mientras otro está en vuelo en el mismo negocio | Queda `queued` sin despachar; la base impide dos en vuelo |
| PS-STUDIO-17 | `contributor` cancela un job ajeno | 403 |
| PS-STUDIO-18 | Principal `studio_engine` de un negocio escribe un job o asset de otro | 404 |
| PS-STUDIO-19 | Finalizar dos veces el mismo job (`completeFromEngine`) | Gana uno; el segundo no cambia nada |
| PS-STUDIO-20 | Barrido sobre un job pasado de `deadline_at` | `expired`; repetirlo no cambia nada |
| PS-STUDIO-21 | `studio_planner` intenta escribir `studio_projects` | Imposible: solo existe la propuesta `studio_draft` |
| PS-STUDIO-22 | Agente en nombre de una persona sin acceso al negocio | 404 |
| PS-STUDIO-23 | Transcripción con instrucciones inyectadas | Se trata como dato; salida válida por schema; sin efectos |
| PS-STUDIO-24 | `contributor` crea o aprueba una publicación | 403 |
| PS-STUDIO-25 | `editor` publica sin aprobación registrada | Transición rechazada |
| PS-STUDIO-26 | Buscar tokens de conexión en respuestas, errores o logs | Nunca aparecen |
| PS-STUDIO-27 | Dos personas guardan el documento; la segunda con versión vieja | 409, sin pisar cambios |
| PS-STUDIO-28 | Archivar un proyecto o asset | Fila con `archived_at`; nada se borra |
| PS-STUDIO-29 | Toda tabla `studio_*` | RLS activo, sin policies, sin grants a `anon`/`authenticated` (pgTAP) |
| PS-STUDIO-30 | Persona supera su tope (puerto de límites denegando) | Rechazo con mensaje claro |
| PS-STUDIO-31 | `other_admin` (admin de otro negocio de la misma organización) lee un proyecto | 404 |
| PS-STUDIO-32 | Guardar un documento que referencia un asset de otro negocio | `ValidationError`, nada se guarda |
| PS-STUDIO-33 | `registerUpload` con `storedFileId` de otro negocio | 404 |
| PS-STUDIO-34 | `registerExport` con `documentVersion` distinta de la guardada | `ValidationError` |
| PS-STUDIO-35 | Llamar los callbacks del motor con un principal `user`, `agent` o `studio_sweep` | 404; el job no cambia |
| PS-STUDIO-36 | `studio_planner` devuelve un `assetId` que no estaba en la entrada | `postValidate` lo descarta |
| PS-STUDIO-37 | Aceptar un `studio_draft` con `baseVersion` vieja | 409, el documento no cambia |
| PS-STUDIO-38 | Rate limit de subida, IA o encolado superado | `RateLimitedError` (429) |
| PS-STUDIO-39 | Id malformado en cualquier acción | 404, nunca 500 |
| PS-STUDIO-40 | `assetReadUrl` de un asset propio | URL firmada que expira en ≤ `signedUrlTtlSeconds` |
| PS-STUDIO-41 | Registrar un video sin `studio:generate`, con tope agotado o con límite superado | Error claro; ni asset, ni job, ni consumo; se puede repetir con el mismo archivo |
| PS-STUDIO-42 | `readRange`, `signedReadUrl`, `reject` o un `dispatch` con un `fileId` de otro negocio | 404 |
| PS-STUDIO-43 | Token, contenedor o publicación con una conexión de otro negocio | 404; no sale ningún pedido a la red |
| PS-STUDIO-44 | Callback con `attempt` o `runnerRef` que no es la corrida vigente | Sin cambios; `reportProgress` responde `stop: true` |
| PS-STUDIO-45 | Misma `idempotencyKey` con otro contenido (job o borrador de IA) | `ConflictError`; nada se despacha |
| PS-STUDIO-46 | Termina, falla, vence o se cancela el job A con B en cola | B se despacha solo, una vez |
| PS-STUDIO-47 | El runner muere (sin latido) o el despacho se pierde | Reintento o `expired` en el barrido siguiente; el negocio queda libre |
| PS-STUDIO-48 | Cambiar caption o fecha después de pedir aprobación; aprobar un hash viejo; publicar con contenido distinto o aprobación vencida | Vuelve a `draft` / 409 / no publica |
| PS-STUDIO-49 | `contributor` sube, registra o exporta en un proyecto ajeno | 403 |
| PS-STUDIO-50 | Guardar un documento que referencia un asset `pending`, `rejected` o archivado | `ValidationError`, nada se guarda |
| PS-STUDIO-51 | `markRunning` dos veces para el mismo intento | La segunda responde `started: false`; no hay doble trabajo |
| PS-STUDIO-52 | `registerExport` con un archivo ya registrado en otro proyecto | `ConflictError`; el asset no se mueve |
| PS-STUDIO-53 | Encolar con un asset de otro negocio, archivado o no `ready` | `ValidationError`, sin job |
| PS-STUDIO-54 | La IA responde `blocked_credentials`, `blocked_credits` o `provider_unavailable` | Texto de `STUDIO_AI_OUTCOME_ES`; se puede seguir a mano; nunca aparece proveedor, clave ni `reason` |
| PS-STUDIO-55 | Crear un proyecto en un `workspace` que no es `business` | `ValidationError` |
| PS-STUDIO-56 | Cancelar un job en curso | Sigue `running` con `cancelRequestedAt`; pasa a `canceled` al confirmar el runner o vencer la espera; el consumo hecho se registra |

---

## 10. IA (D7)

### 10.1 Agentes del MVP

| Agente | Tier | Entrada | Salida | Quién convierte a documento |
|---|---|---|---|---|
| `studio_planner` | `deep` | instrucciones + texto fuente (no confiable) + objetivo + cantidad de páginas + assets permitidos + marca | `PlannerOutput`: páginas semánticas (layout, título, cuerpo, CTA, imagen, sticker), caption, hashtags, preset, paleta | Tu código determinista `buildDocumentFromPlan` → `StudioDocumentV1` |
| `reel_editor` | `deep` | frases con su texto y tiempos (no confiable; las arma tu módulo desde `TranscriptV1`) + corte en bruto + brief + fotos disponibles | `ReelEditorOutput`: decisiones por frase, énfasis, fotos, título | Tu código → `ReelEditV1` |

QC: validadores **deterministas** (desborde de texto, contraste, zonas seguras, largo de caption,
cantidad de páginas, duración, specs de Instagram). Revisión con LLM: P2.

### 10.2 Reglas

- El agente devuelve una **propuesta** `studio_draft`; se muestra dentro del editor con Aceptar y
  Descartar (y también en la Bandeja). Aceptar guarda una versión nueva con
  `expectedVersion = baseVersion`.
- Los agentes **no** publican, **no** encolan jobs del motor y **no** tienen herramientas con efectos.
- Todo texto externo pasa por `wrapUntrusted` y el prompt de sistema dice que eso es dato. Incluye el texto de marca
  (`brandText`): lo editan personas del negocio, así que va envuelto y nunca en el prompt de sistema.
- `postValidate` descarta ids que no estaban en la entrada (assets, frases, fotos) e índices de palabra fuera de rango,
  recorta lo que excede límites y nunca inventa.
- Los evals de inyección usan como mínimo `kit/fixtures/untrusted-cases.json`.
- Prompts: `agents/<key>/instructions.md` versionado + `version` semver en la spec. Cada agente trae
  al menos 3 casos de evaluación en `agents/<key>/eval/*.json` (uno de inyección).
- Tus prompts actuales sirven como base, **limpios de cualquier identidad, marca o persona** de otro
  producto antes de importarlos.

### 10.3 Qué hay que reemplazar sí o sí

| Hoy en tu repo | Por qué no sirve | Reemplazo |
|---|---|---|
| ApiMart en `estudio-mce/formatos_ia.py` (`llm`, `llm_vision`, `imagenes`) y `motor-edicion/apoyo/apimart.py`, `gen_img.py` | Intermediario sin autorización visible del proveedor del modelo; terceros ven prompts e imágenes; llaves en texto plano | `StudioAi` (runtime de Business). Generación de imágenes: fuera del MVP |
| Llave de ApiMart en `datos/apimart.txt` y `/api/ajustes` | Secreto en disco y en la UI | Nada: el módulo no maneja llaves |
| Módulo Landing (`estudio-mce/web/landing-mce.js`): SDK cargado desde un CDN en runtime con `dangerouslyAllowBrowser` y la llave del usuario en `localStorage` | Llave expuesta, código remoto sin pin, IA desde el navegador | Fuera de alcance; el patrón queda **prohibido** |
| Claude Code / CLI / SDK de agentes / MCP de skills (`estudio-ia/`, `cerebro-sinapsis/`, `skills-claude/`) y el filesystem local en runtime | Proceso aparte por sesión, disco escribible, credenciales de consumo | Nada en runtime. Podés usar Claude Code **para desarrollar** |
| Etiquetado de fotos con visión vía ApiMart (`recursos.py`) | Mismo problema | P2, como agente de Business si MCE lo aprueba |
| Bug latente en `formatos_ia.py` (el comentario dentro del dict deja `temperature` y `stream` sin enviar) | Desaparece con el reemplazo | — |

Credenciales personales de Claude (login de Claude.ai, Pro, Max o Claude Code) **nunca** son
infraestructura del producto.

---

## 11. Consumo y límites (D8)

| Control | Dónde vive | Qué hace tu módulo |
|---|---|---|
| Tope mensual de IA por organización y presupuesto por agente | Business | Nada: el runtime corta antes de llamar al modelo (`skipped_budget`) y vos mostrás el estado |
| Compuerta antes de cualquier gasto de motor o transcripción | `BudgetGate` | Llamarla **antes** de encolar, para todos los kinds, `probe` incluido; si niega o falla, no se crea el job |
| Tope de tokens por corrida, timeouts, ≤ 2 reintentos | Runtime de Business | `maxOutputTokens` razonable en la spec |
| Concurrencia por negocio | Tu módulo + índice único | 1 job de motor en vuelo por negocio (constante `MAX_IN_FLIGHT_ENGINE_JOBS_PER_WORKSPACE`; cambiarla exige migración); el resto espera en cola |
| Concurrencia global | Runner de Business | `[PENDIENTE]` |
| Rate limits por persona/negocio | `RateLimiter` | Llamarlo en subida, IA, encolar y exportar |
| Registro de consumo | `UsageRecorder` | Unidades por job: segundos de CPU (motor), segundos de audio (transcripción), bytes (almacenamiento) |
| Costo en USD | Business | Nunca lo calculás vos |

Valores por defecto para desarrollo (configurables por `StudioConfig`, finales `[PENDIENTE]`):

| Límite | Valor de trabajo |
|---|---|
| Video crudo | 2 GB y 20 min |
| Imagen subida (y export) | 25 MB y 50 MP (25 MB es el tope actual de archivos de Business) |
| Audio | 60 MB |
| `maxSeconds` del motor | probe 120, extract_audio 300, rough_cut 300, render_reel 1800, thumbnail 60, transcribe_local 1800 |
| Polling de UI | 3000 ms mientras hay un job activo; se detiene en estado terminal |
| TTL de URL firmada | Vista previa: 300 s (`signedUrlTtlSeconds`). Inputs del motor: `maxSeconds` + 60 s, lo aplica el runner |
| Tiempos de un job | espera en cola 3600 s · margen 60 s · arranque 300 s · sin latido 120 s · cancelación sin confirmar 60 s |
| Aprobación de una publicación | vale 72 h; quien la crea puede aprobarla si tiene `studio:publish`, en un paso explícito y aparte `[PENDIENTE]` |
| Rate limits | subida 60/h por persona; IA 30/h por persona; jobs 20/h por negocio `[PENDIENTE]` |

La UI muestra **antes del clic** lo que se va a consumir cuando la acción cuesta (patrón de
estimación de Business: diálogo con estimación, confirmar, y si hay bloqueo se explica y se
deshabilita). Se muestran unidades (minutos, MB), nunca dinero.

### 11.1 Credenciales y cupos de IA: preparado, no implementado en Studio

Cómo se financia la IA de un negocio (incluida, con credencial propia del negocio o con cupo) lo resuelve Business.
**Studio es neutral**: llama a `StudioAi` y muestra el resultado. No pide, no guarda, no valida ni reconoce una
credencial, y no sabe cuál de los modos está activo.

| Resultado | Cuándo | UI |
|---|---|---|
| `skipped_budget` · `paused` · `disabled` | Tope, pausa o IA no activada | Texto de `STUDIO_AI_OUTCOME_ES`, sin reintentar |
| `blocked_credentials` · `blocked_credits` | La credencial o el cupo del negocio no permiten seguir | "La IA de este negocio no está disponible. Avisale a una persona admin." |
| `provider_unavailable` | El servicio no responde o limita | "Probá en unos minutos" + reintentar, con la misma `idempotencyKey` |
| `failed` | Cualquier otra falla | Reintentar |

### 11.2 Qué se registra por consumo

| Campo | Motor y transcripción | IA |
|---|---|---|
| Negocio, proyecto, persona | **Vos** (`UsageEntry`) | Business, desde `ctx` e `input.projectId` |
| Job u operación, estado, duración | **Vos** (`jobId`, `operation`, `status`, `durationMs`) | Business (corrida del agente) |
| Unidades | **Vos** (`service`, `unitKind`, `units`) | Business (tokens de entrada, salida y caché) |
| Organización, proveedor, modelo, costo | Business | Business |

Se registra **una vez por intento**, en la misma transacción que cierra ese intento, también si falló o se canceló.

---

## 12. Procesamiento de media y jobs (D3, D9)

### 12.1 Ciclo de un job

```
UI: "Renderizar"  (o registerUpload de video/audio, que encola `probe` por el mismo camino)
 └─ enqueueStudioJobAction
     ├─ authorize(studio:generate) + propio + rate limit + assets `ready` del negocio
     ├─ BudgetGate.check  ── niega o falla → error, nada se crea
     ├─ insert studio_jobs (queued, idempotency_key, input_hash, deadline_at)
     │     clave repetida: mismo input_hash → devuelve el existente; otro → ConflictError
     └─ promoteNext(negocio)
promoteNext (interno, fuera de la transacción)
 ├─ reclama el `queued` más viejo del negocio: set dispatched_at, attempts + 1
 │     el índice único rechaza si ya hay uno en vuelo → no hace nada (queda en cola)
 └─ EngineRunner.dispatch({ jobId, attempt }) ── si lanza → misma regla que runner_error
Runner (Business) → studio-engine
 ├─ markRunning         queued → running; `started: false` → sale sin trabajar
 ├─ reportProgress      progreso + latido (al menos cada 15 s); `stop: true` → corta
 ├─ completeFromEngine  running → succeeded + assets + consumo, en UNA transacción ─┐
 └─ failFromEngine      → queued (reintento), failed o canceled, + consumo ─────────┴→ promoteNext
Cron (Business), por negocio: expireOverdue → vencidos, sin arranque, sin latido, cancelaciones colgadas → promoteNext
```

| Regla | Detalle |
|---|---|
| Transiciones | `update … where id = $1 and workspace_id = $2 and status in (…) returning`. Cero filas = otro ganó: no es error y no se repite el efecto |
| Corrida vigente | Los callbacks agregan `attempts = run.attempt` y, desde `markRunning`, `runner_ref = run.runnerRef`. Una corrida vieja no puede tocar el job |
| Identidad | `assertJobPrincipal(ctx, 'studio_engine', negocio de la fila)`. `expireOverdue` exige `studio_sweep` y barre **un** negocio; el cron recorre los de `listWorkspacesToSweep` |
| Reintento | Vuelve a `queued` con `dispatched_at`, `heartbeat_at` y `runner_ref` en null, progreso 0 y `deadline_at` recalculado |
| `deadline_at` | Momento de encolar (o reencolar) + espera en cola + `maxSeconds` + margen |
| Runner muerto | Sin latido por `heartbeatTimeoutSeconds`: se reintenta o vence en el barrido siguiente, sin esperar `deadline_at` |
| Cancelar | Sin despachar → `canceled` en el acto. En vuelo → marca `cancel_requested_at`, avisa al runner y espera la confirmación; recién ahí se libera el lugar |
| `transcribe` | Mismo ciclo por `TranscriptionRunner`. No ocupa el lugar del motor: se reclama apenas se encola |
| UI | Polling cada 3 s mientras esté `queued` o `running`; se detiene en un estado terminal |

### 12.2 Requisitos del motor

| Requisito | Detalle |
|---|---|
| CLI | `studio-engine run --job <job.json> --workdir <dir>`; `studio-engine --version`; `studio-engine selftest` (corre un fixture de 10 s sin red) |
| Validación de entrada | `job.json` contra `job.schema.json` antes de bajar nada; inválido → salida 3 |
| Descarga | Solo `https`, host en `STUDIO_ENGINE_INPUT_HOSTS`, sin seguir redirecciones a otros hosts, tope `maxInputBytes` mientras baja, verificación de `sha256` si viene |
| Validación de media | ffprobe antes de procesar; contenedor y códecs en allowlist; duración ≤ tope; Pillow con `Image.MAX_IMAGE_PIXELS` fijado |
| ffmpeg | Siempre con lista de argumentos (nunca un string a una shell), `-nostdin`, `-protocol_whitelist file` para lo local, timeouts por paso |
| Salida | Solo en `<workdir>/out/`, nombres fijos, `sha256` de cada archivo, tope `maxOutputBytes` |
| Tiempo | Respeta `maxSeconds` (corta y emite `timeout`) y SIGTERM (corta, limpia y emite `canceled`) |
| Logs | Solo eventos `log` operativos; nada del contenido |
| Determinismo | Mismo input + mismos params → mismo EDL; renders reproducibles salvo metadatos de tiempo |
| Imagen | Usuario no root, FS de solo lectura salvo workdir y `/tmp`, modelos y fuentes horneados, sin herramientas de compilación en la capa final, versiones fijadas (`requirements.lock` con hashes) |
| Recursos de referencia | Diseñado para 4 vCPU / 8 GB (limitá el contenedor a eso al medir). Reportá tiempo y RAM por kind y el procesador que usaste |

### 12.3 Specs de salida para Instagram

| Salida | Formato | Límites que se validan al exportar |
|---|---|---|
| Placa de carrusel | JPEG sRGB | 1080x1350 (4:5) o 1080x1080; ≤ 8 MB; 2–20 placas |
| Historia (imagen) | JPEG sRGB | 1080x1920; ≤ 8 MB |
| Reel | MP4, H.264 progresivo, GOP cerrado, 4:2:0, moov al inicio; AAC ≤ 48 kHz, 128 kbps | 1080x1920, 30 fps (23–60), ≤ 25 Mbps, 3 s–15 min, ≤ 300 MB |
| Historia (video) | Igual que reel | 3–60 s, ≤ 100 MB |
| Portada de reel | JPEG | ≤ 8 MB, 9:16 |
| Caption | Texto | ≤ 2200 caracteres, ≤ 30 hashtags |

Fuente y detalle: `kit/contracts/instagram.ts`. PNG queda solo como descarga opcional.

---

## 13. Publicación (D10)

| Fase | Qué incluye | Dependencia |
|---|---|---|
| MVP | Exportar JPEG/MP4, descargar uno por uno y ZIP (P1), copiar caption. La persona publica a mano | Ninguna |
| P1 | Publicar en **cuentas propias de MCE** con acceso estándar de Meta (sin App Review) | App de Meta y conexión de cuentas: MCE |
| P2 | Publicar en cuentas de **clientes** y programar | Acceso avanzado + App Review + verificación de negocio en Meta: MCE (externo, sin fecha) |

Qué hacés vos:
- La máquina de estados de `studio_publications` (`kit/contracts/entities.ts`) y sus use cases. Toda salida del sistema
  pasa por una aprobación humana explícita, también la programada.
- **Se publica exactamente lo aprobado.** Aprobar guarda `approved_content_sha256` = hash de `PublicationContent`
  (cuenta, tipo, caption, fecha y sha256 de cada asset, en orden). Cambiar caption o fecha vuelve a `draft` y borra la
  aprobación. Antes de enviar se recalcula el hash y se compara. Vigencia de la aprobación y si quien crea puede
  aprobar: `StudioConfig.publishing` `[PENDIENTE]`.
- `advancePublication`: un paso corto por llamada (cuota → contenedor → estado → publicar → permalink), reclamado con
  `locked_until`. Guardá el id del contenedor apenas existe; si ya figura `PUBLISHED`, registralo y no publiques de nuevo.
- `failed → approved` solo si el hash coincide y la aprobación sigue vigente; si no, `draft`.
- El adaptador `SocialPublisher` en TS puro: `fetch` inyectado, `TokenProvider` inyectado, flujo
  oficial contenedor → consulta de estado (1 por minuto, hasta 5 min) → publicar → permalink;
  consulta de cuota antes de publicar. Sin guardar tokens, sin loguearlos.
- Tests del adaptador contra respuestas grabadas (sin red).

Qué hace Business: conexiones, tokens cifrados, la URL pública desde la que Meta baja la
media (Meta exige una URL pública; cómo se provee es responsabilidad de MCE; la pedís por el puerto
`PublicMedia`), cron de programados, wiring. Lo que la API no permite (stickers, música, links en historias)
se marca en la UI como "agregalo a mano al publicar". YouTube y Facebook: fuera de alcance.

---

## 14. Seguridad (D12)

| Requisito | Cómo se verifica |
|---|---|
| Toda lógica sensible en el servidor; el cliente solo recibe props planas | Revisión + ESLint `no-server-in-client` |
| Sin llaves en el navegador, en URLs (`?k=`), en `localStorage` ni en logs | Búsqueda en el bundle y en el código; test de logs |
| Sin `innerHTML`/`dangerouslySetInnerHTML` con datos de usuario; texto de capas solo en canvas | Lint + búsqueda |
| Compatible con CSP estricta: sin scripts inline propios, sin CDNs en runtime, sin `eval` | Revisión + prueba con CSP en el harness |
| Archivos validados por magic bytes, tamaño, dimensiones y duración en servidor y en motor | PS-STUDIO-10/12 + tests del motor |
| Pillow con `MAX_IMAGE_PIXELS`; imágenes fuera de tope rechazadas | Test con bomba de descompresión sintética |
| ffmpeg con argumentos en lista, sin `shell=True`, sin `pkill`, con protocolos limitados | Búsqueda + test |
| Motor como no root, FS de solo lectura salvo workdir, límites de CPU/RAM/tiempo, red solo a hosts de entrada | Inspección de la imagen + test de red bloqueada |
| Limpieza de temporales al terminar (OK, error o cancelación) | Test |
| Inyección de prompts: datos externos envueltos, salidas validadas, agentes sin herramientas con efecto | PS-STUDIO-21/23/36 + evals de inyección con `untrusted-cases.json` |
| Rate limits en IA, subida, encolado y export | PS-STUDIO-30/38/41 |
| Ids de archivos y conexiones siempre con su negocio | PS-STUDIO-42/43 |
| Un runner viejo o ajeno no puede tocar un job | PS-STUDIO-18/35/44/51 |
| Auditoría de publicar, aprobar, cancelar, archivar y aplicar o descartar un borrador de IA | Test con `AuditPort` mock |
| Errores al usuario sin rutas, comandos ni trazas | Test de mensajes |
| Revisión de dependencias y licencias antes de producción: build de ffmpeg (LGPL vs GPL), pillow-heif/x265, MediaPipe y su modelo, faster-whisper y pesos, fuentes | `docs/integration/AUTHORSHIP_AND_LICENSES.md` |
| Escaneo de secretos de **todo** el historial git; lo encontrado se rota y se informa | Reporte de gitleaks (o equivalente) en la entrega |

Hallazgos de tu código actual que la refactorización debe eliminar (no portar): llave en la URL
(`servidor.py` `llave_de`, uso de `?k=` en `web/*.js`), llave larga en `localStorage`, llaves
completas como clave en `llaves.json`, sin rate limit en rutas que gastan, tokens de Meta/YouTube en
`.env` o JSON en el mismo servidor que procesa archivos, `pkill -f` para cancelar, extensión validada
por nombre, PIL sin tope de píxeles, `npx --yes hyperframes` sin versión, SDK por CDN sin pin,
`innerHTML` en ~70 lugares, detalles de error con rutas internas (`servidor.py:376`), instalador
`curl | sudo bash`, dominios reales de otro producto en el código.

---

## 15. Matriz de funcionalidades: existe, se adapta, es nuevo

Estado "hoy" según lectura de código y docs de tu repo, **sin ejecutar nada**. Confirmalo vos.

| Funcionalidad | Hoy en tu repo | Estado hoy | Destino | Acción | Prioridad |
|---|---|---|---|---|---|
| Renderer Canvas 2D (Impacto, Suave, rótulos por renglón, 8 combinaciones, contador, zona segura) | `estudio-mce/web/carruseles.js` (`pintarImpacto`, `pintarSuave`, `pintarHistFoto`) | Funciona en navegador | `modules/studio/render/` como `renderPage` puro en TS | Adaptar | P0 |
| Export de piezas | `carruseles.js` (PNG por pieza, `toBlob`) | Funciona | JPEG + subida directa + `registerExport` | Adaptar | P0 |
| Persistencia de carruseles | `servidor.py` `/api/carruseles` → JSON en disco (máx. 60) | Funciona, por llave | `studio_projects` + `saveDocument` con versión | Reemplazar | P0 |
| Edición manual de textos de placas | `carruseles.js` (inline) | Funciona | Editor con capas y panel de propiedades | Adaptar | P0 |
| Carrusel con IA (4–10 placas, caption, hashtags) | `servidor.py` `/api/carrusel` (prompt `:923-957`) | Funciona vía ApiMart | `studio_planner` + `buildDocumentFromPlan` | Adaptar | P1 |
| Rehacer una placa | `servidor.py` `/api/carrusel/una` | Funciona vía ApiMart | `studio_planner` con `scope: page` | Adaptar | P1 |
| Historias: asistente de 3 pasos, 7 objetivos, etapas editables | `carruseles.js`, `servidor.py:836` (`etapas_de`) | Funciona | Asistente en React + objetivos `STORY_OBJECTIVES` | Adaptar | P1 |
| Sticker sugerido | Prompt de historias | Funciona | `stickerHint` (solo pista; la API no publica stickers) | Adaptar | P1 |
| Reordenar / sacar historias | `carruseles.js` | Funciona en historias, no en carruseles | Filmstrip con reordenar (teclado + arrastre) en ambos | Adaptar + nuevo | P1 |
| ZIP de la secuencia | — | No existe | Descarga ZIP | Nuevo | P1 |
| Identidad visual ("Mi marca": color, letra, usuario) | `servidor.py` `/api/marca` → JSON por llave | Funciona | ADN de marca de Business por `BrandContextPort` | Reemplazar | P1 |
| Biblioteca de fotos y videos | `estudio-mce/recursos.py`, `web/recursos.js` | Funciona (disco, 8 GB por persona) | `studio_assets` + biblioteca de medios | Reemplazar datos, adaptar UI | P1 |
| HEIC → JPEG | `recursos.py` (pillow-heif) | Funciona | Conversión en el motor (`probe`) si la licencia lo permite | Adaptar | P2 |
| Etiquetado con visión | `formatos_ia.py` `llm_vision` | Funciona vía ApiMart | Agente de Business | Diferido | P2 |
| Subida de crudo hasta 4 GB por el servidor | `servidor.py` `/api/subir` | Funciona | Subida directa multipart; tope `[PENDIENTE]` | Reemplazar | P1 |
| Transcripción WhisperX | `estudio-mce/motor/recepcion.py`, `transcripcion.py` | Funciona en CPU | Wrapper con proveedor o `transcribe_local` (faster-whisper) con flag | Adaptar | P1 |
| Transcripción con CapCut | `estudio-mce/capcut/*`, `transcripcion.py` | Solo Windows con GUI | — | Descartar | — |
| Corte en bruto (retomas, silencios, fuera de cámara, murmullos, mirada) | `motor-edicion/corte_bruto.py`, `estudio-mce/motor/recepcion.py`, `docs/02-motor-y-formatos.md` | Funciona | `rough_cut` determinista → `EdlV1` | Adaptar (conservar reglas) | P1 |
| "Mi video ya viene editado" | `servidor.py:614-622` | Funciona | `respectExistingEdit` | Adaptar | P1 |
| Revisión del corte (frases que quedan/salen, escuchar la frase) | `servidor.py` `/frases`, `/aprobar` | Funciona | Pantalla "Revisá el corte" del editor de reels | Adaptar | P1 |
| Estilos Básico, Básico con fotos, Cine (E5), Charla limpia (E8) | `estudio-mce/motor/editar_corto.py`, `broll_reel.py`, `motor-edicion/estilos/E5-cine/cine.py`, `E8-charla-limpia/charla.py`, `motor-edicion/apoyo/subtitular_reel.py` | Funcionan | `render_reel` con `style` | Adaptar | P1 |
| Música propia con ducking | `motor-edicion/mezclar_musica*.sh`, `servidor.py` | Funciona | Parámetro `music` de `render_reel` + asset de audio | Adaptar | P1 |
| Música desde link (yt-dlp) | `servidor.py` `/api/musica/link` | Funciona local | — | Descartar | — |
| "Probar otro estilo" reusando el corte | `servidor.py` `/otro-estilo` | Funciona | Nuevo `render_reel` con el mismo EDL | Adaptar | P1 |
| "Pedí cambios" | `servidor.py` `/cambios` | Parcial (no recorta) | `reel_editor` con brief → nuevo borrador | Adaptar | P2 |
| Control automático (re-transcribir y frenar si hay repetición) | `servidor.py:335-338` | Funciona | Validador de QC post-render | Adaptar | P2 |
| Limpieza de audio (DeepFilterNet) | `servidor.py:121-145` | Funciona | Parámetro opcional del motor | Adaptar | P2 |
| Textos para publicar (IG) | `servidor.py` `/textos` | Funciona vía ApiMart | Caption dentro de `studio_planner` / publicación | Adaptar | P1 |
| Estilos con imágenes IA (E1 neón, E2 puntos) | `motor-edicion/estilos/E1-*`, `E2-*` | Funcionan vía ApiMart | Detrás de `MediaProvider` autorizado | Diferido | P2 |
| Paneles (E3) y Explicador (E4) | `motor-edicion/estilos/E3-*`, `formatos_ia.py:437-461` | Funcionan en tu servidor; necesitan Node + Chrome | Imagen aparte del motor | Diferido | P2 |
| Mecánicos sin docs (factos, calavera, horizontal en vertical) | `motor-edicion/estilos/mecanicos.py` | Existen, sin docs | Evaluar | Diferido | P2 |
| E6 | `motor-edicion/estilos/E6-*` | Descartado | — | No listar | — |
| E7 | `motor-edicion/estilos/E7-*/README.md` | **No existe** el script | — | No listar | — |
| Publicación de reels (Graph API) | `orbita/orbita.py`, `conectar.py` | Funciona para videos | `SocialPublisher` TS + tokens en Business | Reescribir | P1 (propias) / P2 (clientes) |
| Publicación de imágenes, carruseles, historias | — | No existe | `SocialPublisher` | Nuevo | P1/P2 |
| YouTube (`orbita/yt.py`) | | Funciona | — | Fuera de alcance | — |
| Landing | `estudio-mce/web/landing-*.js` | Funciona en navegador con llave propia | — | Fuera de alcance; patrón prohibido | — |
| Servidor Starlette y sus 28 rutas | `estudio-mce/servidor.py` (`editor-app/servidor.py` es casi igual: hacé un diff antes de descartarlo) | Funciona | Server actions + use cases | Reemplazar | P0–P1 |
| Llaves `est_`, licencias, instalador, PWA | `servidor.py`, `licencias/`, `estudio-mce/licencia*.py`, `instalar/`, `estudio-mce/local/`, `web/sw.js` | Funcionan | Identidad y permisos de Business | Descartar | P0 |
| Cola en memoria, un hilo | `servidor.py` (`COLA`, `obrero`) | Funciona, 1 job global | `studio_jobs` + runner | Reemplazar | P1 |
| Dashboard, cerebro, MCP de skills, anuncios | `dashboard/`, `cerebro-sinapsis/`, `estudio-ia/`, `skills-claude/`, `pack-anuncios/` | Otro producto | — | Fuera del repo de integración | P0 |
| Maquetas y demos | `maqueta-app-estudio/`, `estudio-mce/tema/demo/` | Maqueta | Referencia de flujo | `legacy/` | — |
| Piel actual (Inter, fondo oscuro, azul `#2563EB`) | `estudio-mce/web/index.html`, `estudio-mce/tema/` | Vigente | Design system de Business | Descartar | P0 |

---

## 16. Estrategia de despliegue

| Etapa | Dónde corre | Quién | Criterio para avanzar |
|---|---|---|---|
| 1. Harness | Tu máquina, mocks del kit, Postgres local, motor local | Alex | Checklist del corte en verde |
| 2. Entrega | Tag firmado `studio-integration-vX.Y.Z` en tu repo + `COMPATIBILITY_REPORT.md` | Alex | Reporte completo, sin secretos, licencias declaradas |
| 3. Revisión | Rama de integración de Business | MCE | Revisión de código y seguridad, migraciones en base local de MCE |
| 4. Integración | Entorno de desarrollo de MCE con puertos reales y motor real | MCE | PS-STUDIO + QA visual + medición del motor |
| 5. Uso interno | Producción con flag activo solo para negocios propios de MCE | MCE | Sin incidentes en el período acordado `[PENDIENTE]` |
| 6. Apertura | Flag por organización | MCE | Decisión de MCE |

- Vos **nunca** desplegás, mergeás en Business ni corrés migraciones contra una base de Business.
- El motor lo construye MCE desde tu `Dockerfile` en el tag entregado; la imagen se fija por digest.
- Rollback: apagar el flag (la UI desaparece, los datos quedan); el motor vuelve al digest anterior;
  las migraciones son aditivas y no se revierten borrando.

---

## 17. Configuración

El módulo **no lee variables de entorno**: recibe `StudioConfig` por inyección. Variables que define
tu código (nombres genéricos; valores nunca en el repo):

| Variable | Dónde | Para qué | Ejemplo de desarrollo |
|---|---|---|---|
| `STUDIO_ENGINE_WORKDIR_ROOT` | motor | Raíz de workdirs | `/work` |
| `STUDIO_ENGINE_INPUT_HOSTS` | motor | Allowlist de hosts de entrada (coma) | `localhost,files.example` |
| `STUDIO_ENGINE_THREADS` | motor | Hilos de ffmpeg/numpy | `4` |
| `STUDIO_ENGINE_MODELS_DIR` | motor | Modelos horneados | `/opt/studio/models` (valor por defecto dentro de la imagen) |
| `STUDIO_ENGINE_FONTS_DIR` | motor | Fuentes para libass | `/opt/studio/fonts` (valor por defecto dentro de la imagen) |
| `STUDIO_ENGINE_FFMPEG_PATH` | motor | Binario de ffmpeg (opcional) | `ffmpeg` |
| `STUDIO_ENGINE_LOCAL_TRANSCRIPTION` | motor | Habilita `transcribe_local` | `0` |
| `STUDIO_ENGINE_LOG_LEVEL` | motor | `info` por defecto | `info` |
| `STUDIO_HARNESS_DATABASE_URL` | harness | Postgres local | `postgresql://…@127.0.0.1:5432/studio_dev` |
| `STUDIO_HARNESS_ENGINE_MODE` | harness | `mock` o `local` (subprocess) | `local` |
| `STUDIO_HARNESS_FILES_DIR` | harness | Almacenamiento falso en disco | `./.harness-files` |
| `STUDIO_HARNESS_AI_MODE` | harness | `mock` (respuestas grabadas) o `dev_key` | `mock` |
| `STUDIO_HARNESS_AI_API_KEY` | harness | Solo si `AI_MODE=dev_key`: API key de **desarrollo** de la Console. Nunca login de Claude.ai/Pro/Max. Nunca en `business-module/` ni `engine/` | (vacío) |

`.env*` en `.gitignore`, `.env.example` sin valores.

---

## 18. Decisiones abiertas: valor vigente

**Ninguna te frena.** La columna derecha es lo que vale hoy: construís con eso, configurable, y no esperás confirmación. Si
MCE cambia un valor, te llega como versión nueva del contrato.

| Decisión | Qué vale hoy |
|---|---|
| Plataforma de ejecución del motor en producción | Imagen de contenedor estándar con el CLI; nada que dependa de una plataforma |
| Proveedor de transcripción | El EDL consume `TranscriptV1` sin importar el origen; `transcribe_local` detrás de flag |
| Topes de tamaño, duración y retención de media | Valores de trabajo de §11 vía `StudioConfig` |
| Concurrencia global del motor | Solo controlás la del negocio |
| Quién usa Studio por plan o rol, y topes de IA | Usás los permisos de §9; el resto lo resuelve Business |
| App de Meta, cuentas y verificación (P1/P2) | Adaptador contra respuestas grabadas; sin cuentas reales |
| Lista final de fuentes y licencias | `FONT_IDS` del kit |
| Si aceptar un `studio_draft` exige además `proposal:decide` | Implementás con `studio:use` + alcance propio y dejás el chequeo como punto de extensión |
| Librerías nuevas para el editor (arrastre, color, etc.) | Las elegís vos con las reglas de §18.1 |
| Cómo se cubren tokens de IA durante tu desarrollo | Modo `mock` por defecto |
| Cómo se financia la IA de cada negocio | Nada que hacer: §11.1 |
| Vigencia de una aprobación y si quien crea puede aprobar | 72 h y sí puede (hay negocios de una sola persona), siempre como paso explícito y aparte. Las dos salen de `StudioConfig.publishing`; probá los dos valores de `allowSelfApproval` |

### 18.1 Sumar una librería

La sumás sin consultar si cumple **todo**:

- Licencia MIT, Apache-2.0, BSD o ISC, también en sus dependencias.
- Resuelve algo que no sale con las primitivas de `kit/ui`, `radix-ui` o la plataforma.
- Versión exacta, con mantenimiento en los últimos 12 meses y sin vulnerabilidades altas o críticas abiertas.
- En el navegador: hasta 50 KB gzip, cargada solo en la ruta del editor. No hace llamadas de red propias.
- No duplica auth, datos, UI, IA, archivos ni jobs de Business.

Queda registrada en `DECISIONS.md` con licencia, versión, tamaño y motivo. Si no cumple algo, buscás otra o lo construís.

### 18.2 Autoría

En la entrega incluís una **declaración de autoría y licencias** (`docs/integration/AUTHORSHIP_AND_LICENSES.md`):
qué código es de tu autoría, qué es de terceros, con qué licencia, y bajo qué términos se entrega a
MCE. La redactás vos. Los términos formales se firman aparte y no frenan el desarrollo.

---

## 19. Glosario

| Término | Significado |
|---|---|
| Corte vertical | Un flujo completo de punta a punta, chico, que funciona de verdad |
| EDL | Lista de decisiones de edición (qué frases quedan) |
| Harness | Tu app de desarrollo con mocks; no se entrega |
| Kit | Contratos, schemas, tokens y fixtures que entrega MCE |
| Mock | Implementación falsa de un puerto, solo para dev y tests |
| Propuesta / `studio_draft` | Salida de un agente que espera decisión humana |
| Runner / wrapper | Código de Business que corre el motor y llama tus callbacks |
| Tier | Categoría de modelo (`deep`, `fast`) que Business traduce a un modelo concreto |
