# Checklist · studio-integration-v0.1.0 (E0)

Copia de `specs/04_MCE_STUDIO_INTEGRATION_CHECKLIST.md`, con los ítems de E0 y su evidencia. Los que empiezan en E1 o
después figuran como `N/A: <entrega>`. Corrido el 2026-12-17.

**Dónde se corrió.** "PC": Windows 11, Node 26, pnpm 9.15.9. "Clon limpio": `git clone` de la rama desde un bundle
en el VPS de desarrollo (Ubuntu, 4 vCPU, 15 GB), contenedores nuevos `node:20-bookworm` (Node 20.20.2) y
`python:3.12-bookworm`, siguiendo solo el README. "VPS": mismo equipo, Docker 29.1.

## 1. Compilación, tipos y lint

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Instala desde cero con lockfile | Clon limpio: `pnpm install --frozen-lockfile` → "Done in 15.6s" |
| [x] | Tipos en `strict`, sin `any` ni `@ts-ignore` | `pnpm typecheck` OK (PC y clon limpio); `grep ": any\|@ts-ignore\|@ts-expect-error" business-module` vacío |
| [x] | Lint con las reglas de módulo | `pnpm lint` sin salida (0 errores, 0 advertencias); reglas probadas en `tests/lint/module-rules.test.ts` (23 casos, incluidos los alias `@harness/*` y `@/modules/studio/server`) |
| [x] | El harness compila para producción | Clon limpio: `pnpm build` → "Compiled successfully", `/marketing/studio` 50.1 kB |
| [x] | Python con tipos y lint | Clon limpio (`python:3.12-bookworm`, pasos del README): `ruff check .` → "All checks passed!"; `mypy` (strict) → "no issues found in 17 source files"; `pytest` → 94 passed (commit 5ef3669) |
| [x] | La imagen del motor construye sin caché | VPS, commit 5ef3669: `docker build --no-cache -t studio-engine:check engine/` → exit 0 en 85 s, 868 MB en disco (229 MB comprimida); trivy HIGH/CRITICAL exit 0. Clon limpio: `tools/engine-container-check.sh` → "container checks ok", selftest endurecido 3,8 s |

## 2. Tests

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Unitarios del módulo | `pnpm test` → 82 passed en el clon limpio, commit 5ef3669 (kit, reglas de lint, escáner, capacidades, mocks) + límites y escáner de seguridad |
| [x] | Contra Postgres local, con rollback por test | `pnpm test:integration` → 4 passed (`tests/integration/studio-db.int.test.ts`); sin `STUDIO_TEST_DATABASE_URL` falla con mensaje, no se saltea |
| [x] | pgTAP | `pnpm test:db` → migraciones dos veces; `studio.test.sql` 22 ok, `studio.explain.test.sql` 8 ok |
| [x] | Motor | `pytest` → 94 passed (incluye `test_real_download.py`: opener y resolver reales contra TLS local); `studio-engine selftest` 2,4–4,1 s sin red |
| [ ] | Punta a punta de cada corte | N/A: E1 |
| [x] | Ningún test depende de red, hora actual o datos reales | Node: 82 passed en contenedor `--network none`. Motor: 94 passed dentro de `unshare -n` con solo loopback (salida a internet: "Network is unreachable"). CI repite lo mismo |
| [x] | Ningún test salteado sin motivo | Único `skip`: `engine/tests/conftest.py:108`, cuando falta ffmpeg (en CI y VPS está instalado: todos corren); `test_real_download.py` se saltea solo sin `openssl` |

## 3. Contratos

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | `kit/` sin modificaciones | `diff -r <zip original>/kit kit` → sin diferencias |
| [x] | Todos los fixtures validan contra sus schemas | `tests/kit/fixtures.test.ts` + `tests/kit/engine-schema.test.ts` (34 tests) |
| [ ] | `StudioService` completo | N/A: E1 |
| [ ] | Cada acción valida con zod | N/A: E1 |
| [x] | Motor: entrada, NDJSON y códigos 0/1/2/3/4, un test por código | `engine/tests/test_cli.py` (un test por código de salida y de error), `test_contract_sync.py` (schemas byte a byte iguales al kit) |
| [x] | Cada desvío en `DECISIONS.md` y en el reporte | Sin desvíos del contrato; decisiones S-001..S-026 |

## 4. Aislamiento y permisos

| ✔ | Ítem | Evidencia |
|---|---|---|
| [ ] | PS-STUDIO del corte, `authorize()`, filtro por negocio, negocio de la fila, ids con negocio | N/A: E1 (los mocks ya comprueban el negocio de cada id: `tests/harness/mocks.test.ts`) |
| [ ] | Callbacks de job | N/A: E4 |
| [x] | FK compuestas en toda referencia | PS-STUDIO-07 y 08 en `studio.test.sql`; FK cruzada rechazada en `studio-db.int.test.ts` |
| [x] | RLS activo, sin policies ni grants a roles del navegador | PS-STUDIO-29 en `studio.test.sql` |
| [x] | Nunca se borra físicamente | `grep -i "delete from\|truncate table\|drop table" business-module/src business-module/supabase/migrations` vacío |

## 5–12. Archivos, media, IA, consumo, errores, concurrencia, rendimiento, recuperación

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Ninguna credencial personal de Claude en el producto (§7) | `grep -i "anthropic\|openai\|apimart\|claude" business-module/src engine/studio_engine` vacío; declaración en el reporte |
| [ ] | Resto de 5–12 | N/A: E1–E5 según la columna "Desde" |

## 13. Seguridad

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Sin `innerHTML`, `dangerouslySetInnerHTML`, `eval` ni CDN | `grep "innerHTML\|eval(\|esm.sh\|cdn." business-module harness/src` vacío; además `tools/security-scan.mjs` y ESLint |
| [x] | Motor sin `shell=True`, `os.system` ni `pkill` | `grep` vacío en `engine/studio_engine` y `engine/tests` |
| [x] | Contenedor no root, solo lectura, sin capacidades, sin red en `selftest` | `tools/engine-container-check.sh`: uid 10001, `--read-only --cap-drop ALL --security-opt no-new-privileges --network none`, sin gcc/make/pip |
| [x] | Descarga solo de hosts permitidos, sin redirecciones ajenas, sin IP internas | `test_fetch.py`: `169.254.169.254` aunque esté en la lista, `localhost`, redirección a otro host, tope en streaming, sha256 |
| [x] | Bomba de descompresión y playlist maliciosa rechazadas | `test_hardening.py`: segundo stream sobre el tope o con códec fuera de lista rechazado, cuadro del stream validado (caso del revisor). `test_hostile_media.py`: HLS, concat relativo (falla sin `-format_whitelist`), URL de metadata, cuadros de 100 000×100 000 y 8000×8000, tope reducido sobre un clip real |
| [x] | Dependencias sin altas o críticas sin justificar | `pnpm audit --audit-level high` y `pip-audit`: sin vulnerabilidades. Imagen (trivy 0.66.0, HIGH/CRITICAL con parche): 18 → **0** tras S-021; en CI con `--exit-code 1` |
| [ ] | CSP estricta con consola limpia; acciones auditadas | N/A: E1 (la CSP ya está en el harness) |

## 14. Secretos y datos personales

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Historial completo escaneado, todas las ramas | `SECRET_SCAN.md` (gitleaks 8.30.1, `--log-opts="--all"`); CI lo repite con `.gitleaksignore` de huellas revisadas; rojo con un token plantado |
| [x] | Todo hallazgo real, rotado | 0 hallazgos reales |
| [x] | `.env*` ignorado y `.env.example` sin valores | `.gitignore` tiene `.env` y `*.env`; `git ls-files` sin `.env`; `.env.example` lista las variables que lee el repo, todas vacías |
| [x] | Imagen del motor sin secretos | `docker history --no-trunc`: solo la capa de la base oficial de Python (`GPG_KEY` = id público de firma de Python, no secreto); trivy `--scanners secret`: limpio; variables de entorno de la imagen: ninguna secreta |
| [x] | Sin nombres, caras, voces, marcas ni cuentas reales | Lo entregable y los tests: sintéticos ("Negocio A", clips `testsrc2`), `grep -i "sinapsis\|SNP-"` vacío. `legacy/`: 21 fotos de personas fuera y nombres reemplazados (S-025); `grep -riE "\b(santi\|santiago\|alex\|romina)\b" legacy` vacío |

## 15. Licencias y autoría

| ✔ | Ítem | Evidencia |
|---|---|---|
| [ ] | `AUTHORSHIP_AND_LICENSES.md` completo y firmado | Completo; **falta la firma de Alex** |
| [x] | Inventario Node y Python con versión y licencia | `docs/integration/licenses-node-dev.tsv` (283 paquetes con versión), `engine/LICENSES/debian-packages.tsv` (298 paquetes Debian con versión y licencias), Python en `AUTHORSHIP_AND_LICENSES.md` §2.2 |
| [x] | Build de ffmpeg identificado | `ffmpeg -version` en la imagen: 5.1.9-0+deb12u1 con `--enable-gpl --enable-libx264 --enable-libx265` (sin `--enable-nonfree`) → GPL; pregunta a MCE en `AUTHORSHIP_AND_LICENSES.md` §5 |
| [x] | Modelos, pesos y fuentes con licencia y origen | `engine/LICENSES/README.md`: sin modelos; solo DejaVu del sistema |
| [ ] | Dependencia nueva del módulo según §18.1 | N/A: E1 (E0 no suma ninguna) |

## 17. Documentación y entorno limpio

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Reporte, decisiones, auditoría y plan al día | `COMPATIBILITY_REPORT.md`, `DECISIONS.md` (S-001..S-026), `PLAN.md` (T-01..T-12; T-03 espera el control de Alex) |
| [x] | Cada integración dice real, mock o pendiente | `COMPATIBILITY_REPORT.md` §3 |
| [x] | Un clon nuevo corre siguiendo solo el README | Clon limpio descrito arriba |
| [x] | CI corre 1–4 y 13–14 en cada push | Primer push, commit 1da9527 (tag `studio-integration-v0.1.0`): los 5 jobs en verde (module, engine, engine container, database, secrets): https://github.com/appconscienciamce/studio-mce/actions/runs/50160744396 |
| [x] | Versiones fijadas | `.nvmrc`, `packageManager`, lockfiles con hashes, imagen base por digest, ffmpeg por versión de Debian, herramientas de Python fijas |

## 18. Vuelta atrás

| ✔ | Ítem | Evidencia |
|---|---|---|
| [x] | Migraciones aditivas e idempotentes | Aplicadas dos veces sin error; `grep -i "drop column\|drop table"` vacío |
| [x] | Tag de respaldo intacto | `git show backup/pre-integration-2026-12-16` → `b797770` = `main` |
| [ ] | Resto | N/A: E1–E4 |

---

**Resultado:** `[x] Listo con pendientes declarados` — dos revisiones externas en sesión nueva. La primera dio "no listo"
(S-022, S-025); la segunda, "no listo por poco", con un hallazgo importante y menores, todos corregidos y verificados (S-026).
CI en verde en el primer push (run 50160744396). Pendiente declarado: firma de Alex en la autoría.
Versión: `studio-integration-v0.1.0` · Commit: (el del tag) · Fecha: 2026-12-17
