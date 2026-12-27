# Plan de integración · MCE Studio

`contract v1.0.0` · rama `feat/mce-integration` · actualizado 2026-12-23

Orden del roadmap (`specs/03_…`). Cada entrega cierra con: checklist `CHECKLIST_vX.Y.Z.md` con evidencia →
`COMPATIBILITY_REPORT.md` → revisión en sesión nueva (`06_…` §3) → tag `studio-integration-vX.Y.Z` (push con OK de
Alex) → aviso a MCE. No se arranca la entrega siguiente sin ese control.

## Entorno (S-007, aprobado)

| Pieza | Dónde | Versión a fijar |
|---|---|---|
| Código, `business-module/`, `harness/` (Next 15.5, React 19.2, TS 5.9) | PC de Alex | Node 20 LTS vía `.nvmrc` + `engines` (la PC tiene Node 26: CI y pruebas de entrega en 20) · pnpm 9.15.9 |
| Postgres 17 + pgTAP para `test:integration` y `test:db` | VPS de desarrollo, contenedor | `postgres:17.12-bookworm` + pgTAP 1.3.4 (`harness/db/Dockerfile`, S-020) |
| `engine/`, ffmpeg, pytest, `docker build` | VPS de desarrollo | Python 3.12, imagen base por digest |
| gitleaks | PC (portable) y CI | 8.30.1 |
| CI | GitHub Actions en el repo | Node 20, Python 3.12 |

## E0 · Base segura (en curso)

| Orden | Tarea | Qué se hace acá | Se prueba con | Estado |
|---|---|---|---|---|
| 1 | T-01 Respaldo y rama | Tag, rama y bundle de respaldo; rama `feat/mce-integration`; commit del paquete | `git bundle verify` OK; `main` sin cambios | Hecho (push pendiente de OK) |
| 2 | T-02 Secretos | gitleaks sobre todo el historial y todas las ramas | `SECRET_SCAN.md`: 105 coincidencias, 0 reales | Hecho |
| 3 | T-03 Auditoría y plan | `AUDIT.md` (matriz §15 con `archivo:línea`), este plan | Control de Alex | En revisión |
| 4 | T-04 Identidad ajena y datos personales | Sacar del árbol: `dashboard/`, `licencias/`, `cerebro-sinapsis/`, `estudio-ia/`, `pack-anuncios/`, `instalar/`, `skills-claude/`, `maqueta-app-estudio/`, `editor-app/` (antes: diff con `estudio-mce/` y rescate), `estudio-mce/{capcut,local,licencias,paquete}/`, `estudio-mce/licencia*.py`, `motor-edicion/marca/*.json`, `motor-edicion/subs_*.py`, `estudio-mce/web/muestras/`. `orbita/` → `legacy/orbita/` (S-006). Limpiar prompts de `formatos_ia.py` y `servidor.py` | Antes de cada borrado: comprobar que el bundle lo contiene. `rg -i "sinapsis\|SNP-\|apimart\|capcut" business-module engine` vacío | Hecho: bundle verificado por carpeta, 5 commits, prompts neutros |
| 5 | T-05 Reestructura | `git mv estudio-mce motor-edicion legacy/`; crear `business-module/`, `engine/`, `harness/`; README raíz nuevo | Test: nada de lo entregable importa de `legacy/` | Hecho: `legacy/`, esqueleto y `tools/check-boundaries.mjs` (verde y rojo con caso plantado) |
| 6 | T-06 Kit | `kit/` sin cambios (`.gitattributes` eol=lf, S-008); alias `@studio-kit/contracts`; tests de fixtures contra schemas y de `engine.ts` contra JSON Schema | `pnpm typecheck` + tests del kit; diff del kit vacío | Hecho: alias, 34 tests de fixtures y de `engine.ts` contra JSON Schema; kit idéntico |
| 7 | T-07 Harness | Next 15 con shell falso marcado, `kit/ui` por alias, selector de persona y negocio (8 personas del fixture), mocks de puertos que comprueban el negocio, Postgres con `business-stub.sql`, archivos en disco; ESLint con R3, R8, R10, R11 | `pnpm dev`; cambiar persona cambia permisos; ESLint rechaza `next/*` en el módulo | Hecho: `next build` OK; por persona en navegador y con curl (ws_admin todo, contributor lo propio, viewer sin crear, client/ajeno/otro negocio "No tenés acceso"); CSP con nonce; 11 tests de reglas de ESLint, 7 de mocks (S-014, S-015) |
| 8 | T-08 CLI del motor | `studio-engine run\|selftest\|--version`; validar `job.json`; descarga con allowlist, sin redirecciones ajenas, sin IP internas, tope; NDJSON; salidas 0–4 por `ENGINE_ERROR_POLICY`; SIGTERM. Kinds `probe` y `thumbnail`; el resto `invalid_input` hasta E4 | Tests de contrato contra `kit/engine/*.schema.json`; un test por código; `selftest` sin red; SIGTERM limpia y sale 4 | Hecho: `probe` y `thumbnail`; 94 tests en el VPS (commit 5ef3669); selftest 3,3 s / 70 MB sin red |
| 9 | T-09 Contenedor | Dockerfile en dos etapas, base por digest, `requirements.lock` con hashes, usuario 10001, modelos y fuentes adentro | `docker run --read-only --tmpfs /tmp --network none --cap-drop ALL --user 10001 … selftest` | Hecho: imagen 868 MB (S-021, 0 HIGH/CRITICAL en trivy); selftest endurecido 2,4–3,8 s; uid 10001, disco de solo lectura, sin gcc/make/pip; red bloqueada → `input_fetch_failed`, salida 2 (`tools/engine-container-check.sh`). Sin modelos ni fuentes propias en E0 |
| 10 | T-10 Datos | `…_studio_core.sql` (§8.1), pgTAP, adaptador Postgres, `harness/db/business-stub.sql` con `stored_files` ya ampliada | Aplicar dos veces; PS-STUDIO-07, 08, 16, 29 en base; `explain` con 50 000 filas | Hecho: migración aplicada dos veces; pgTAP 22/22 y `explain` 8/8 (`tools/db-test.sh`, también en CI); adaptador = `Queryable` del kit (S-015) |
| 11 | T-11 Seguridad base | CI que falla con `shell=True`, `innerHTML`, `dangerouslySetInnerHTML`, `dangerouslyAllowBrowser` o secretos; CSP estricta en el harness; `pnpm audit` y `pip-audit` | CI en verde y en rojo con un caso plantado | Hecho en local y VPS: `.github/workflows/ci.yml` (5 jobs); escáner rojo con 7 casos plantados (test); gitleaks verde en el historial y rojo con un token plantado; `pnpm audit` y `pip-audit` sin hallazgos (S-016, S-017, S-018). Primera corrida en GitHub al pushear |
| 12 | T-12 Licencias | Inventario Node, Python, ffmpeg, modelos, fuentes; `AUTHORSHIP_AND_LICENSES.md`; `engine/LICENSES/` | Checklist §15 | Hecho: `AUTHORSHIP_AND_LICENSES.md` (declaración en borrador para Alex; ffmpeg GPL como pregunta a MCE, S-019) |

Unidades de commit de ≤ ~400 líneas con sus tests. T-08/T-09 pueden avanzar en paralelo a T-07 (dependen de T-05/T-06).

## E1 · Carrusel manual (P0)

T-13 renderer puro (referencias de píxeles generadas desde `legacy/` en navegador fijado, ≤ 0,5 %) → T-14 use cases y
acciones (PS-STUDIO-01–08, 27, 28, 31, 32, 39, 50, 55) → T-15 subida y registro de imágenes → T-16 inicio, lista y
crear → T-17 editor → T-18 export JPEG + `registerExport` + E2E. Control E1.

## E2–E5

| Entrega | Tareas | Nota |
|---|---|---|
| E2 Carrusel con IA | T-20 `studio_planner`, T-21 borrador en el editor, T-22 marca por `BrandContextPort` | IA en modo `mock`; sin ApiMart |
| E3 Historias | T-23 secuencias, T-24 biblioteca, T-25 ZIP, T-26 versiones | |
| E4 Reels | T-27 jobs, T-28 audio y transcripción local, T-29 corte en bruto, T-30 render y 4 estilos, T-31 subida de video, T-32 editor de reel, T-33 `reel_editor` | Medición del motor en el VPS limitado a 4 vCPU / 8 GB. **Motor hecho en `feat/engine-e4` (2026-12-23, v0.2.0)**: los seis kinds, T-28 (audio; transcripción local detrás de la bandera, sin modelo en la imagen, S-034), T-29 (`ROUGH_CUT_RULES.md`) y T-30 (4 estilos, fuentes en la imagen). Medición en `COMPATIBILITY_REPORT.md` §7 (`tools/engine-measure.sh`). La parte del módulo (cola de jobs en `studio_jobs`, T-31 a T-33) sigue en la rama de integración. **Motor híbrido 0.3.0 en `feat/engine-hybrid`** (pedido de MCE, 2026-12-23): transcripción local con modelo, mirada (MediaPipe), ARM, modo local sin Docker con instalador de un comando y estimación de trabajos nuevos (`ENGINE_NEXT_JOBS.md`) |
| E5 Publicación | T-34 máquina de estados, T-35 `SocialPublisher` contra respuestas grabadas | Queda **mock** hasta T-36 (MCE + Meta) |

## Riesgos propios de este repo

| Riesgo | Plan |
|---|---|
| Disco del VPS de desarrollo (27 GB libres tras la limpieza del 2026-12-16) | Imágenes y volúmenes de Docker medidos; limpiar capas intermedias; avisar si baja de 10 GB libres |
| La PC tiene 7 GB de RAM | Harness y tests en la PC; Postgres y motor en el VPS |
| El repo es público | Nada sensible entra; gitleaks en CI |
