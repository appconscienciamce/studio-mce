# MCE Studio · Checklist de integración

`contract v1.0.0` · 2026-12-16 · **vigente para desarrollar**

Lo completás vos en cada entrega. En verde y con la revisión de `06_…` §3 hecha, seguís con el corte siguiente sin
esperar a MCE, que lo vuelve a correr cuando integra. **Un ítem sin evidencia cuenta como no
cumplido.**

| Cómo usarlo | |
|---|---|
| Dónde | Copialo a `docs/integration/CHECKLIST_vX.Y.Z.md` por entrega |
| Evidencia | Salida del comando, link al job de CI, captura o `archivo:línea` |
| No aplica | Escribí `N/A: <motivo>`. Ejemplo: "N/A: reels entra en E4" |
| Entrega mínima | La columna "Desde" dice en qué entrega empieza a ser obligatorio |

Los comandos son los que tu repo tiene que exponer. Si cambiás un nombre, actualizalo acá. Dentro de las
tablas, `\|` es un escape de Markdown: al correr el comando escribí `|`, si no `rg` no encuentra nada y
el ítem pasa en falso.

---

## 1. Compilación, tipos y lint

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Instala desde cero con lockfile | `pnpm install --frozen-lockfile` | E0 |
| [ ] | Tipos en `strict`, sin `any` ni `@ts-ignore` sin motivo escrito | `pnpm typecheck` · `rg ": any\|@ts-ignore\|@ts-expect-error" business-module` | E0 |
| [ ] | Lint con las reglas de módulo | `pnpm lint`, 0 advertencias | E0 |
| [ ] | El harness compila para producción | `pnpm build` | E0 |
| [ ] | Python con tipos y lint | `ruff check engine && mypy engine/studio_engine` | E0 |
| [ ] | La imagen del motor construye sin caché | `docker build --no-cache -t studio-engine engine/` | E0 |

## 2. Tests

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Unitarios del módulo | `pnpm test` | E0 |
| [ ] | Contra Postgres local, con rollback por test | `pnpm test:integration` | E0 |
| [ ] | pgTAP | `pnpm test:db` | E0 |
| [ ] | Motor | `pytest engine/tests` y `studio-engine selftest` | E0 |
| [ ] | Punta a punta de cada corte entregado | `pnpm test:e2e` | E1 |
| [ ] | Ningún test depende de red, hora actual o datos reales | Corren con la red cortada | E0 |
| [ ] | Ningún test salteado sin motivo | `rg "\.skip\|\.only\|xfail" business-module engine harness` | E0 |

## 3. Contratos

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | `kit/` sin modificaciones | `git diff --no-index <kit original> kit` vacío | E0 |
| [ ] | Todos los fixtures validan contra sus schemas | `tests/kit/fixtures.test.ts` | E0 |
| [ ] | `StudioService` implementa la interfaz completa del corte, sin casts | `satisfies StudioService` compila | E1 |
| [ ] | Cada acción valida con zod y devuelve `ActionResult` | Test por acción con entrada inválida | E1 |
| [ ] | El motor cumple entrada, NDJSON y códigos 0/1/2/3/4, con un test por código de error | Test de contrato contra `kit/engine/*.schema.json` | E0 |
| [ ] | Cada desvío del contrato está en `DECISIONS.md` y en el reporte | Revisión | E0 |

## 4. Aislamiento y permisos

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | PS-STUDIO del corte en verde (master spec §9.1) | Tabla caso → test → resultado en el reporte | E1 |
| [ ] | Cada use case llama `authorize()` antes de tocar datos | Test con espía por use case | E1 |
| [ ] | Cada consulta filtra por `workspace_id`, salvo las dos excepciones de R2 (lookup mínimo por id y `listWorkspacesToSweep`) | Revisión de `rg -n "select\|update\|insert" business-module/src/modules/studio/server` + tests | E1 |
| [ ] | El negocio sale de la fila, no del body | PS-STUDIO-06 | E1 |
| [ ] | Todo `fileId` y `connectionId` viaja con su negocio y los mocks lo comprueban | PS-STUDIO-42 (E1) y 43 (E5) | E1 |
| [ ] | Los callbacks exigen principal de job y corrida vigente | PS-STUDIO-18, 35, 44 y 51 | E4 |
| [ ] | FK compuestas en toda referencia | PS-STUDIO-07 y 08 | E0 |
| [ ] | RLS activo, sin policies ni grants a roles del navegador | PS-STUDIO-29 | E0 |
| [ ] | Nunca se borra físicamente | `rg -i "delete from\|truncate table\|drop table" business-module/src/modules business-module/supabase` sin resultados | E0 |

## 5. Archivos

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Ningún archivo pasa por una función del servidor | Revisión de red del E2E | E1 |
| [ ] | Tipo por bytes iniciales; SVG y HTML rechazados | PS-STUDIO-10 | E1 |
| [ ] | Topes: imagen 25 MB y 50 MP; video y audio según `StudioConfig` | Test en el límite y un byte arriba | E1 |
| [ ] | Lectura solo con permiso y URL corta; ninguna URL firmada guardada ni logueada | PS-STUDIO-11 y 40 · `rg "sig=" ` en logs | E1 |
| [ ] | El nombre original solo se muestra | Test con `../../x.jpg` y `<b>x</b>.jpg` | E1 |
| [ ] | Archivo sospechoso o roto queda `rejected` con mensaje claro | Test | E1 |

## 6. Media

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Export JPEG sRGB, 1080x1350, 1080x1080 o 1080x1920 exactos, ≤ 8 MB | Test sobre el archivo exportado | E1 |
| [ ] | Guías y selección nunca salen en el export | Export con y sin guías visibles: archivos idénticos | E1 |
| [ ] | Renderer igual a las imágenes de referencia generadas desde `legacy/` (≤ 0,5 % de píxeles distintos) | Test visual de 2 estilos × 8 combinaciones, mismo navegador y versión que la referencia | E1 |
| [ ] | Reel: H.264 + AAC, 1080x1920, 23–60 fps, 3 s–15 min, ≤ 300 MB, moov al inicio | `ffprobe` automatizado | E4 |
| [ ] | Audio y video sincronizados (≤ 40 ms) al final de un reel de 3 min | Fixture con claqueta | E4 |
| [ ] | Mismo input → mismo EDL | Dos corridas, mismo hash | E4 |
| [ ] | Videos vertical, horizontal, rotado por metadatos, sin audio y con fps variable | Fixtures sintéticos | E4 |

## 7. IA

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Toda llamada pasa por `StudioAi` | `rg -i "anthropic\|openai\|apimart\|claude" business-module/src engine` sin resultados | E1 |
| [ ] | La salida es una propuesta; nada cambia hasta aceptar | PS-STUDIO-21 | E2 |
| [ ] | Texto externo y de marca envuelto; inyección sin efecto; etiqueta sin cerrar eliminada | PS-STUDIO-23 + `kit/fixtures/untrusted-cases.json` | E2 |
| [ ] | `postValidate` descarta ids inventados | PS-STUDIO-36 | E2 |
| [ ] | Prompts sin otra marca ni personas | `rg -i "sinapsis" business-module/agents` + lectura | E2 |
| [ ] | ≥ 3 evals por agente, uno de inyección | `business-module/agents/*/eval/` | E2 |
| [ ] | Funciona a mano si la IA está apagada | E2E con `aiDrafts: false` | E2 |
| [ ] | Cada `StudioAiOutcome` tiene su texto y no revela proveedor, clave ni plan | PS-STUDIO-54 | E2 |
| [ ] | Ninguna credencial personal de Claude en el producto | Declaración en el reporte + escaneo | E0 |

## 8. Consumo

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | `BudgetGate` antes de encolar cualquier kind, `probe` incluido; si niega, no hay job | PS-STUDIO-14 y 41 | E4 |
| [ ] | Si el puerto de presupuesto falla, se niega | Test con puerto que lanza | E4 |
| [ ] | Cada intento registra sus unidades una sola vez, también si falla o se cancela | Test con reintento, cancelación y doble finalización | E4 |
| [ ] | La persona ve lo que va a consumir antes del clic | Captura | E2 |
| [ ] | El módulo no calcula ni muestra dinero | `rg -i "usd\|cost\|price" business-module/src` revisado | E2 |

## 9. Errores

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Cada error del kit tiene texto en español con qué hacer | Test sobre `STUDIO_MESSAGES_ES` | E1 |
| [ ] | Nunca rutas, comandos, trazas, proveedores ni ids internos al usuario | Test con errores forzados | E1 |
| [ ] | 404, 403, 409 y 429 se distinguen en la UI | Capturas | E1 |
| [ ] | Cada página tiene `loading`, `error` y vacío | Revisión + capturas | E1 |

## 10. Concurrencia

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Dos personas guardando no se pisan | PS-STUDIO-27 | E1 |
| [ ] | Misma `idempotencyKey` y contenido → un job; otro contenido → 409 | PS-STUDIO-15 con 20 pedidos en paralelo, y 45 | E4 |
| [ ] | Un solo job de motor en vuelo por negocio, y la cola avanza sola | PS-STUDIO-16 y 46, en base | E4 |
| [ ] | Finalizar dos veces no duplica assets ni consumo | PS-STUDIO-19 | E4 |
| [ ] | Doble clic en publicar publica una vez | Test | E5 |
| [ ] | Se publica exactamente lo aprobado | PS-STUDIO-25 y 48, también contra los triggers | E5 |

## 11. Rendimiento

Declarás en el reporte el equipo de medición (procesador, memoria, sistema, navegador). El motor se mide con el
contenedor limitado a 4 vCPU y 8 GB.

| ✔ | Ítem | Objetivo | Desde |
|---|---|---|---|
| [ ] | Listados con 50 000 proyectos sintéticos | Usan índice (`explain analyze` adjunto), sin N+1, cursor, ≤ 100 por página | E1 |
| [ ] | Editor con 20 placas y 10 capas | 60 cuadros por segundo al mover una capa; cambiar de placa < 100 ms | E1 |
| [ ] | JS propio del editor cargado solo en la ruta del editor | Reporte de bundle adjunto | E1 |
| [ ] | Sin fugas de memoria | 10 minutos de edición: memoria estable | E1 |
| [ ] | Polling solo con un proceso activo y la pestaña visible | Revisión de red | E4 |
| [ ] | Motor medido en 4 vCPU / 8 GB | Tabla tiempo y RAM por kind con 30 s, 60 s y 3 min | E4 |

## 12. Recuperación

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Runner muerto a mitad: sin latido, el barrido reintenta o vence y el negocio queda libre | PS-STUDIO-47, matando el proceso | E4 |
| [ ] | Reintentos según `ENGINE_ERROR_POLICY`, decididos solo por el módulo | Test por código | E4 |
| [ ] | Cancelar corta el proceso, limpia el workdir y recién entonces libera el lugar | PS-STUDIO-56 | E4 |
| [ ] | Cortar la red al guardar no pierde cambios en la pestaña | E2E sin conexión | E1 |
| [ ] | Subida grande se retoma | E2E con corte a mitad | E4 |
| [ ] | Sin huérfanos: export cancelado no deja assets `ready` | Test | E1 |

## 13. Seguridad

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Sin `innerHTML`, `dangerouslySetInnerHTML`, `eval` ni scripts de CDN | `rg "innerHTML\|eval\(\|https://esm.sh\|cdn" business-module harness` | E0 |
| [ ] | Corre con CSP estricta | Harness con CSP, consola limpia | E1 |
| [ ] | Sin claves en URL, `localStorage`, bundle ni logs | `rg "localStorage\|\?k=" business-module` + búsqueda en `.next/static` | E1 |
| [ ] | SQL siempre parametrizado | Revisión; sin interpolación en consultas | E1 |
| [ ] | Motor sin `shell=True`, `os.system` ni `pkill` | `rg "shell=True\|os\.system\|pkill" engine` sin resultados | E0 |
| [ ] | Contenedor no root, solo lectura, sin capacidades, sin red en `selftest` | `docker run --read-only --cap-drop ALL --security-opt no-new-privileges --network none --user 10001 …` | E0 |
| [ ] | Descarga solo de hosts permitidos, sin seguir redirecciones a otros, sin IP internas | Tests con `169.254.169.254`, `localhost` y redirección | E0 |
| [ ] | Bomba de descompresión y playlist maliciosa rechazadas | Fixtures sintéticos | E0 |
| [ ] | Acciones sensibles auditadas (aprobar, publicar, cancelar, archivar, aplicar o descartar un borrador de IA) | Test con `AuditPort` | E1 |
| [ ] | Dependencias sin vulnerabilidades altas o críticas sin justificar | `pnpm audit --prod` · `pip-audit` · escaneo de la imagen | E0 |

## 14. Secretos y datos personales

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Historial completo escaneado, todas las ramas | `gitleaks git --redact --log-opts="--all" .` | E0 |
| [ ] | Todo hallazgo real, rotado | `docs/integration/SECRET_SCAN.md` sin valores | E0 |
| [ ] | `.env*` ignorado y `.env.example` sin valores | `git ls-files \| rg "\.env"` | E0 |
| [ ] | Imagen del motor sin secretos | `docker history --no-trunc` + escaneo | E0 |
| [ ] | Sin nombres, caras, voces, marcas ni cuentas reales | Revisión de fixtures, muestras y prompts | E0 |

## 15. Licencias y autoría

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | `AUTHORSHIP_AND_LICENSES.md` completo y firmado por vos | Documento | E0 |
| [ ] | Inventario Node y Python con versión y licencia | Salida de la herramienta adjunta | E0 |
| [ ] | Build de ffmpeg identificado (LGPL o GPL) | `ffmpeg -version` adjunto | E0 |
| [ ] | Modelos, pesos y fuentes con licencia y origen | `engine/LICENSES/` | E0 |
| [ ] | Toda dependencia nueva del módulo cumple el master spec §18.1 | Comparación de `package.json` + fila en `DECISIONS.md` | E1 |

## 16. Diseño y accesibilidad

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Solo tokens, sin hex sueltos | `rg` de la regla V2 del design system | E1 |
| [ ] | Dentro del shell, sin menú ni topbar propios | Captura | E1 |
| [ ] | Capturas 1440x900 y 390x844, claro y oscuro | `pnpm qa:visual` | E1 |
| [ ] | Checklist §8 del design system por pantalla | Adjunto | E1 |
| [ ] | Flujo completo solo con teclado | Video o E2E | E1 |
| [ ] | `axe` sin problemas serios ni críticos | Reporte | E1 |
| [ ] | Textos en voseo, sin exclamaciones | Revisión | E1 |

## 17. Documentación y entorno limpio

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | `COMPATIBILITY_REPORT.md`, `DECISIONS.md`, `AUDIT.md` y `PLAN.md` al día | Revisión | E0 |
| [ ] | Cada integración dice **real**, **mock** o **pendiente** | Reporte | E0 |
| [ ] | Un clon nuevo corre siguiendo solo el README | Contenedor limpio, Node 20, Python 3.12 | E0 |
| [ ] | CI corre 1–4 y 13–14 en cada push | Link | E0 |
| [ ] | Versiones fijadas: pnpm, Node, Python, ffmpeg, imagen base, modelos | Revisión | E0 |

## 18. Vuelta atrás

| ✔ | Ítem | Cómo se verifica | Desde |
|---|---|---|---|
| [ ] | Migraciones solo aditivas e idempotentes | Aplicarlas dos veces; `rg -i "drop column\|drop table"` sin resultados | E0 |
| [ ] | Con `enabled: false` nada de Studio responde ni se ve | Test | E1 |
| [ ] | La versión anterior del módulo funciona con el esquema nuevo | Tests del tag anterior contra la base migrada | E2 |
| [ ] | La versión anterior del motor acepta los jobs del contrato vigente | Test de contrato con la imagen anterior | E4 |
| [ ] | Tag de respaldo intacto | `git show backup/pre-integration-…` | E0 |

---

## Los 15 puntos que MCE mira primero

| # | Pregunta | Secciones |
|---|---|---|
| 1 | ¿Compila, tipa y pasa lint desde cero? | 1, 17 |
| 2 | ¿Pasan todos los tests y prueban lo importante? | 2 |
| 3 | ¿Cumple los contratos sin tocarlos? | 3 |
| 4 | ¿Un negocio no puede ver ni tocar lo de otro? | 4 |
| 5 | ¿Los archivos son seguros de punta a punta? | 5 |
| 6 | ¿La media sale correcta para Instagram? | 6 |
| 7 | ¿La IA propone y no decide, sin credenciales propias? | 7 |
| 8 | ¿El consumo tiene tope y queda registrado? | 8 |
| 9 | ¿Falla bien, se recupera y no duplica? | 9, 10, 12 |
| 10 | ¿Aguanta volumen? | 11 |
| 11 | ¿Es seguro y no tiene secretos ni datos personales? | 13, 14 |
| 12 | ¿Las licencias y la autoría están claras? | 15 |
| 13 | ¿Se ve y se usa como Business? | 16 |
| 14 | ¿Otra persona lo puede reproducir con lo escrito? | 17 |
| 15 | ¿Se puede volver atrás sin perder datos? | 18 |

**Resultado:** `[ ] Listo` · `[ ] Listo con pendientes declarados` · `[ ] No listo`
Versión: ____ · Commit: ____ · Fecha: ____
