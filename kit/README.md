# Kit de integración de MCE Studio

`contract v1.0.0` · 2026-12-16 · **vigente para desarrollar**

El kit es lo único de MCE Business que necesitás para construir el módulo y el motor sin acceso al
repo de Business. Copialo tal cual a `kit/` en tu repo y no lo edites: si algo no te cierra, lo
anotás en `docs/integration/DECISIONS.md` y lo resolvés con un adaptador en tu módulo.

## Qué hay adentro

| Ruta | Qué es | Real o mock |
|---|---|---|
| `contracts/common.ts` | Uuid, fechas ISO, `Clock`, `IdGenerator`, `ActionResult`, paginación por cursor | Contrato real |
| `contracts/errors.ts` | `NotFoundError` 404, `ForbiddenError` 403, `ValidationError` 400, `RateLimitedError` 429, `ConflictError` 409 y textos en español propuestos | Contrato real (mismos nombres y códigos que Business) |
| `contracts/access.ts` | `AccessContext`, `Principal`, roles, permisos `studio:*`, firma de `authorize()` | Tipos reales. `authorizeReference`, `permissionScopeReference` y la tabla de permisos son **mock de referencia** |
| `contracts/document.ts` | `StudioDocumentV1` (historias y carruseles), hallazgos de QC, zonas seguras | Contrato real |
| `contracts/reel.ts` | `TranscriptV1`, `EdlV1`, `ReelEditV1` | Contrato real |
| `contracts/engine.ts` | `EngineJobV1`, eventos NDJSON, códigos de salida, `ProbeReportV1` | Contrato real |
| `contracts/entities.ts` | DTOs de `studio_*`, máquinas de estado, inputs de casos de uso, tipos MIME y topes de desarrollo | Contrato real; topes = valores de trabajo `[PENDIENTE]` |
| `contracts/ai.ts` | Specs de agentes `studio_planner` y `reel_editor`, payload `studio_draft` | Contrato real (el runtime es de Business) |
| `contracts/untrusted.ts` | Patrón anti prompt injection | `wrapUntrustedReference` es **mock de referencia** |
| `contracts/instagram.ts` | Límites de salida de Instagram | Datos públicos de Meta leídos el 2026-12-16 |
| `contracts/actions.ts` | `RunAction` y `StudioServices`: el borde de las server actions | Contrato real (el wrapper es de Business) |
| `contracts/ports.ts` | Puertos entre módulo y Business, y la interfaz `StudioService` que exporta tu módulo | Contrato real |
| `engine/job.schema.json` | JSON Schema de la entrada del motor | Contrato real (espejo de `engine.ts`) |
| `engine/events.schema.json` | JSON Schema de cada línea de salida del motor | Contrato real (espejo de `engine.ts`) |
| `tokens/tokens.css` | Tokens de diseño de Business, valores textuales; algunos comentarios y un nombre de capa están neutralizados | Real |
| `ui/` | Primitivas visuales de Business (`@/shared/ui/*`, `Page`, `PageHeader`, `Section`, `cn`). Ver `ui/README.md` | Código real, solo lectura |
| `fixtures/*.json` | Organización, negocios, personas por rol, contextos de acceso, marca, piezas, documentos, transcripción, entrada de agente, textos hostiles, jobs y eventos | **Todo sintético** |

## Reglas de uso

1. **Sin imports de Business.** Los contratos solo dependen de `zod` v4; `ui/` usa las librerías que lista su README. Tu código importa del kit con un
   alias (`@studio-kit/contracts`) para que el equipo de MCE lo reescriba a las rutas de Business al
   integrar.
2. **Los mocks son solo para desarrollo y tests.** Nada que dependa de un mock se declara
   "integrado". En el `COMPATIBILITY_REPORT.md` cada integración dice `real`, `mock` o `pendiente`.
3. **Fixtures sintéticos.** Ids del tipo `00000000-0000-4000-8000-0000000000NN`, nombres como
   "Negocio Demo". Nunca agregues datos reales a un fixture.
4. **Si `engine.ts` y los JSON Schema no coinciden**, gana `engine.ts` hasta que MCE resuelva;
   registralo como hallazgo.
5. **Versionado.** Cambios compatibles suben el menor (`1.1.0`); incompatibles, el mayor. Solo MCE
   publica versiones del kit.

6. **Los mocks también aíslan.** Un mock de `FileStorage`, `EngineRunner`, `TokenProvider` o `SocialPublisher`
   que no compruebe el negocio da por buenos tests que en Business fallan.

## Verificación rápida

```bash
# Compila los contratos (TS 5.9, strict, lib DOM por el tipo Canvas2D)
pnpm tsc -p kit/tsconfig.json
# Valida cada fixture contra su schema (escribí este test en tu repo)
pnpm vitest run tests/kit/fixtures.test.ts
```

`kit/tsconfig.json` ya viene con esas opciones. No lo edites: es parte del kit.

## Lo que el kit NO trae todavía

| Falta | Qué hacés mientras | Dueño |
|---|---|---|
| Esquema SQL de las tablas de Business que referenciás | Creás un stub mínimo en `harness/db/business-stub.sql` con las columnas que lista el master spec §8.3 | Alex |
