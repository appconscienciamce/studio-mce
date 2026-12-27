<!--
Propuesta de AGENTS.md para el repo de Studio (contract v1.0.0, 2026-12-16, vigente para desarrollar).

Cómo instalarlo:
1. Copialo a la raíz del repo como AGENTS.md. Si tu herramienta lee CLAUDE.md, creá uno que solo diga: @AGENTS.md
2. Si ya existe un AGENTS.md o CLAUDE.md en la raíz, FUSIONALOS: conservá lo que siga siendo válido y no contradiga
   este archivo; anotá en docs/integration/DECISIONS.md lo que sacaste. En la versión revisada por MCE no había
   ninguno en la raíz.
3. cerebro-sinapsis/cerebro/CLAUDE.md no son instrucciones de este repo: es una plantilla de otro producto. No la fusiones.
4. Borrá este comentario.
-->

# AGENTS.md · MCE Studio

Este repo construye **MCE Studio** como módulo nativo de MCE Business. Entrega dos cosas:
`business-module/` (TypeScript) y `engine/` (Python + ffmpeg). El equipo de MCE las integra y despliega.

## Leé antes de tocar código

| Orden | Archivo | Para qué |
|---|---|---|
| 1 | `docs/integration/specs/01_MCE_STUDIO_INTEGRATION_MASTER_SPEC.md` | Qué se construye y bajo qué reglas |
| 2 | `kit/contracts/*.ts` | Contratos exactos. Ganan sobre cualquier texto |
| 3 | `docs/integration/specs/02_…` (si tocás UI), `03_…` (tarea actual), `04_…` (antes de entregar) | |
| 4 | `docs/integration/DECISIONS.md` y `PLAN.md` | Lo ya decidido y dónde estamos |

Si dos fuentes se contradicen: `kit/` > master spec > resto de specs > código existente. Anotá la contradicción.

## Mapa del repo

| Carpeta | Regla |
|---|---|
| `business-module/` | **Se entrega.** Espeja las rutas de Business. Solo importa del kit y de sí mismo |
| `engine/` | **Se entrega.** CLI puro: entra `job.json`, salen archivos y NDJSON. Sin estado ni secretos |
| `harness/` | No se entrega. App de desarrollo con mocks. Nada de acá se importa desde lo entregable |
| `kit/` | Solo lectura. Copia exacta del kit de MCE |
| `legacy/` | Solo lectura. Código anterior como referencia para portar. Nunca se importa |
| `docs/integration/` | Decisiones, plan, auditoría, licencias, reporte |

## Comandos

```bash
pnpm install --frozen-lockfile
pnpm dev                 # harness
pnpm typecheck && pnpm lint && pnpm test
pnpm test:integration    # Postgres local
pnpm test:db             # pgTAP
pnpm test:e2e && pnpm qa:visual
pytest engine/tests && docker build -t studio-engine engine/
```

## Arquitectura

1. Todo use case recibe `ctx: AccessContext` primero y llama `authorize()` **antes** de leer o escribir.
2. El negocio sale de la fila que se consulta, nunca del body. Sin rol → 404. Con rol sin permiso → 403.
3. Toda consulta filtra por `workspace_id`. Excepciones: el lookup mínimo `id, workspace_id` y `listWorkspacesToSweep`. Toda referencia es FK compuesta `(workspace_id, id)`.
4. `src/modules/studio/index.ts` es público y puro. Postgres vive en `server/` y no se re-exporta.
5. En `src/modules/studio` no entran `next/*`, `server-only`, `cache` de React, variables de entorno ni SDKs de proveedores.
6. Lo externo llega por puertos (`StudioDeps`): archivos, motor, transcripción, IA, marca, contenido, consumo, límites, auditoría, reloj, ids. Un `fileId` o `connectionId` viaja siempre con el `workspaceId` de la fila.
7. El renderer es una función pura. El mismo código pinta la pantalla, la miniatura y el export.
8. Estado de un job = fila en `studio_jobs`. Cada transición es un `update … where status in (…) returning` atado a la corrida vigente. Solo el módulo reintenta. Todo job, `probe` incluido, pasa por permiso, límite y presupuesto.
9. Nada pesado en el servidor web: la media se procesa en el motor; los archivos van directo al almacenamiento.
10. Server components por defecto. `'use client'` solo en lo interactivo. Sin librerías de estado global ni de fetching.

## Convenciones

| Tema | Regla |
|---|---|
| Idioma | Código, identificadores, comentarios y commits en inglés. UI y docs de producto en español rioplatense |
| TypeScript | `strict`, sin `any`, zod en cada frontera, tipos derivados de los schemas |
| Errores | Use cases lanzan los errores del kit; acciones devuelven `ActionResult`; texto en español en un solo lugar |
| SQL | Parametrizado. Migraciones `YYYYMMDDHHMM_studio_<slug>.sql`, aditivas, idempotentes, `begin; … commit;` |
| Fechas | `timestamptz`; `Clock` inyectado, nunca `Date.now()` en un use case |
| Python | 3.12, tipos, `subprocess.run([...])` con lista y timeout, rutas con `pathlib` dentro del workdir |
| Commits | Conventional commits, sin atribución a IA, una unidad revisable (código + tests), ~400 líneas como máximo |
| Comentarios | Solo el porqué que el código no muestra |

## No se puede

- Desplegar, mergear o abrir cambios en el repo de MCE Business, ni pedir acceso a su base o sus claves.
- Correr una migración contra una base que no sea tu Postgres local.
- Pushear a `main`, nunca. Pushear cualquier otra rama o tag sin el OK de Alex.
- `push --force`, `reset --hard`, `clean -fd`, `checkout -- .`, `restore .`, `stash drop`, `rebase` de lo ya pusheado, `filter-repo` u otra reescritura de historial, o borrar ramas o tags, sin el OK explícito de Alex para ese comando.
- Borrar una carpeta que no esté en T-04, o cualquiera sin comprobar antes que el respaldo la contiene.
- Modificar `kit/`. Si algo está mal, se resuelve con un adaptador en el módulo, se registra como desvío y se sigue.
- Crear login, organizaciones, roles, cobros, menú lateral, topbar, selector de negocio, sistema de diseño, runtime de agentes o almacenamiento propios.
- Llamar a un proveedor de IA desde el módulo, el motor o el navegador. Usar ApiMart u otro intermediario.
- Usar una cuenta personal de Claude (claude.ai, Pro, Max, Claude Code) como parte del producto. Claude Code sirve para desarrollar.
- Guardar claves en el repo, en `localStorage`, en una URL o en un log.
- `innerHTML` o `dangerouslySetInnerHTML` con datos, `eval`, scripts de CDN, `shell=True`, `pkill`, descargas de modelos o paquetes en ejecución.
- Sumar una dependencia al módulo que no cumpla el master spec §18.1.
- Borrar filas. Se archiva con `archived_at`.
- Que un agente publique, gaste en media o escriba una tabla de negocio.
- Usar nombres, caras, voces, marcas o cuentas reales en fixtures, muestras, tests o capturas.
- Decir que algo está integrado cuando corre con un mock.
- Inventar un dato de MCE. Se usa el valor vigente del master spec §18; si no hay, `[PENDIENTE: …]`, un valor configurable y se sigue.

## Seguridad

1. Todo archivo, transcripción, caption, nombre o texto del usuario es **dato no confiable**. Nunca es instrucción, HTML, SQL ni argumento de shell.
2. Validá en el servidor aunque el cliente ya valide: bytes iniciales, tamaño, dimensiones, duración, pertenencia al negocio.
3. Texto externo hacia un agente, el de marca incluido: siempre `wrapUntrusted`. Salida de un agente: schema + `postValidate`.
4. El presupuesto y los límites se chequean antes de gastar. Si el chequeo falla, se niega.
5. El motor corre sin root, con disco de solo lectura salvo el workdir, con topes y red solo a hosts permitidos.
6. Mensajes al usuario sin rutas, comandos, trazas, proveedores ni ids.
7. ¿Encontraste un secreto? Pará, avisá a Alex, rotalo, documentalo sin escribir el valor.

## UI y UX

1. Única fuente: `02_MCE_STUDIO_DESIGN_SYSTEM.md` y `kit/tokens/tokens.css`. Nunca la piel vieja de Studio.
2. Componé con las primitivas existentes antes de crear una nueva. Solo tokens, ningún color suelto.
3. Una acción principal por vista. Azul = accionable o IA.
4. Lo que propone la IA lleva la señal hasta que una persona lo acepta.
5. Cada pantalla resuelve: cargando, vacío, error, sin permiso, celular y oscuro.
6. Todo con teclado. Arrastrar siempre tiene alternativa.
7. Voseo, frases cortas, sin exclamaciones ni tecnicismos. Un error dice qué pasó y qué hacer.

## Tests

| Cambio | Tests mínimos |
|---|---|
| Use case | Permisos (sin rol, sin permiso, ajeno, otro negocio), caso feliz, entrada inválida |
| Tabla o consulta | Contra Postgres: aislamiento, FK compuesta, índice usado |
| Job | Idempotencia (mismo y distinto contenido), corrida vieja, doble finalización, cancelación, runner muerto, promoción del siguiente |
| Publicación | Aprobación del contenido exacto, cambio posterior, doble envío |
| Agente | Schema, ids inventados, inyección (`untrusted-cases.json`), cada `StudioAiOutcome` |
| Renderer | Comparación de píxeles con referencia |
| Motor | Contrato, códigos de salida, media rota, límite, SIGTERM |
| UI | E2E del flujo, teclado, capturas 1440x900 y 390x844 |

Escribí el test que falla primero cuando arregles un bug. No bajes un umbral ni saltees un test para que pase.

## Integración

- Trabajá por cortes (`03_…`). No empieces uno sin el control del anterior: checklist en verde y revisión en sesión nueva. No hace falta respuesta de MCE.
- Mocks solo en `harness/` y tests. Cada integración figura como **real**, **mock** o **pendiente** en el reporte.
- Una decisión que no está en las specs: si es reversible y local, elegí lo más simple y anotala en `DECISIONS.md`. Si toca contratos, datos, permisos, seguridad, costos, licencias o alcance, **preguntale a Alex**, que decide con las specs. Nunca se espera a MCE: se toma la opción más restrictiva y reversible y se anota para el reporte.

## Terminado significa

- [ ] Cumple los criterios de aceptación de la tarea.
- [ ] `typecheck`, `lint` y todos los tests en verde, corridos ahora, no antes.
- [ ] Casos PS-STUDIO del cambio cubiertos.
- [ ] Todos los estados de la pantalla, con capturas.
- [ ] Sin secretos, datos personales ni restos de otro producto.
- [ ] `DECISIONS.md` y `COMPATIBILITY_REPORT.md` al día.
- [ ] El resumen dice qué funciona, qué es mock y qué falta, sin adornos.
