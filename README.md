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

La guía de instalación de la app anterior quedó en [`legacy/README-instalacion-anterior.md`](legacy/README-instalacion-anterior.md).
