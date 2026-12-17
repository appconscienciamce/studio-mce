# MCE Studio

Módulo nativo de **MCE Business**. Este repo entrega dos piezas que el equipo de MCE integra y despliega:

| Carpeta | Qué es | Se entrega |
|---|---|---|
| `business-module/` | Módulo TypeScript que espeja las rutas de Business | Sí |
| `engine/` | Motor de media: CLI en Python dentro de un contenedor | Sí |
| `harness/` | App de desarrollo con mocks del kit, para probar el módulo fuera de Business | No |
| `kit/` | Contratos, tokens y primitivas de MCE. Solo lectura | — |
| `docs/integration/` | Specs, decisiones, plan, auditoría y reportes de cada entrega | — |
| `legacy/` | La app anterior, solo como referencia para portar. Nunca se importa | No |

Empezá por [`AGENTS.md`](AGENTS.md) y [`docs/integration/specs/01_MCE_STUDIO_INTEGRATION_MASTER_SPEC.md`](docs/integration/specs/01_MCE_STUDIO_INTEGRATION_MASTER_SPEC.md).
El estado de cada entrega está en [`docs/integration/PLAN.md`](docs/integration/PLAN.md) y
[`docs/integration/COMPATIBILITY_REPORT.md`](docs/integration/COMPATIBILITY_REPORT.md).

## Cómo correrlo

Requisitos: Node 20.9+ (`.nvmrc`), pnpm 9.15.9, Python 3.12, Docker. Todo lo de media (motor, ffmpeg) y Postgres
corre en Linux; el módulo y el harness también en Windows o macOS.

```bash
pnpm install --frozen-lockfile
pnpm typecheck && pnpm lint && pnpm test     # tipos, reglas del módulo, kit, escáner de seguridad
pnpm build                                   # harness para producción
pnpm dev                                     # harness en http://localhost:3100 (en E0 no usa la base)
```

**Base de datos** (Postgres 17 + pgTAP, solo local):

```bash
docker build -t studio-mce-pg:17 harness/db
docker run -d --name studio-mce-pg -p 127.0.0.1:5432:5432 -e POSTGRES_HOST_AUTH_METHOD=trust studio-mce-pg:17
PSQL="docker exec -i studio-mce-pg psql -U postgres" pnpm test:db          # migraciones dos veces + pgTAP
STUDIO_TEST_DATABASE_URL=postgres://postgres@127.0.0.1:5432/postgres pnpm test:integration
```

**Motor** (`engine/`):

```bash
cd engine
python3.12 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.lock && pip install --no-deps -e . && pip install -e ".[dev]"
ruff check . && mypy && pytest                # necesita ffmpeg y ffprobe en el PATH
cd .. && bash tools/engine-container-check.sh # imagen endurecida + selftest sin red
```

El CI (`.github/workflows/ci.yml`) corre todo esto, más gitleaks y las auditorías de dependencias, en cada push.

La guía de instalación de la app anterior quedó en [`legacy/README-instalacion-anterior.md`](legacy/README-instalacion-anterior.md).
