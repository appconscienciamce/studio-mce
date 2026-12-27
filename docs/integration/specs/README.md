# MCE Studio · Paquete de integración para Alex

| | |
|---|---|
| Versión del contrato | `contract v1.0.0` |
| Fecha | 2026-12-16 |
| Estado | **Vigente para desarrollar** |
| Destinatario | Alex y su herramienta de IA |

Con este paquete convertís tu Studio en un **módulo nativo de MCE Business** sin acceso al código, la
base ni las claves de Business. Entregás dos piezas, `business-module/` y `engine/`; el equipo de MCE
las integra y las despliega.

## Empezá por acá

1. Leé este archivo y las secciones 1, 5 y 15 del master spec.
2. Mirá el roadmap: primero E0 (base segura) y E1 (carrusel manual de punta a punta).
3. Copiá los documentos a `docs/integration/specs/` y `kit/` a la raíz de tu repo, sin commitear. Si tenés trabajo sin
   commitear, dejalo como está.
4. Pegá en tu IA el prompt de `06_ALEX_EXECUTION_PROMPT.md`: primero respalda, después crea la rama de trabajo y recién
   ahí commitea tu trabajo previo y el paquete.
5. En cada control, completá el checklist y corré la revisión de `06_…` §3 en una sesión nueva. En verde, seguís. A MCE le
   mandás el reporte como aviso: **no esperás respuesta**.

## Qué hay

| Archivo | Responde | Leelo |
|---|---|---|
| `01_MCE_STUDIO_INTEGRATION_MASTER_SPEC.md` | Qué se construye, con qué límites, contratos, datos, permisos, seguridad | Primero. Es la fuente de verdad |
| `02_MCE_STUDIO_DESIGN_SYSTEM.md` | Cómo se ve y se comporta cada pantalla | Antes de tocar UI |
| `03_MCE_STUDIO_IMPLEMENTATION_ROADMAP.md` | En qué orden, quién, con qué criterio de aceptación | Para planear |
| `04_MCE_STUDIO_INTEGRATION_CHECKLIST.md` | Cómo se comprueba que está listo | En cada entrega |
| `05_AGENTS.md` | Reglas permanentes para la IA de tu repo | Instalalo como `AGENTS.md` |
| `06_ALEX_EXECUTION_PROMPT.md` | Prompts y plantillas de reporte | Para ejecutar |
| `kit/` | Contratos TypeScript, schemas del motor, tokens y datos sintéticos | Todo el tiempo. Solo lectura |

Si algo se contradice: **`kit/` > master spec > los demás**. Anotá la contradicción en el reporte y seguí.

## Cómo usarlo con una IA

| Hacé | Evitá |
|---|---|
| Que lea los archivos completos antes de proponer | Pegarle un resumen |
| Una tarea del roadmap por vez, con tests | "Hacé toda la integración" |
| Sesión nueva para revisar lo que escribió otra | Que se apruebe a sí misma |
| Contestarle las preguntas con las specs; lo abierto tiene valor vigente en el master spec §18 | Que invente datos de MCE |
| Claude Code o la herramienta que uses, **para desarrollar** | Usar esa cuenta como motor de IA del producto |

## Marcas que vas a ver

| Marca | Significa |
|---|---|
| `[PENDIENTE: …]` | Dato abierto. No se inventa ni te frena: usás el valor vigente o uno configurable |
| "decisión de MCE pendiente" | Puede cambiar en una versión nueva. Hoy rige el valor del master spec §18 |
| Mock | Simulación para desarrollo y tests. Nunca cuenta como integrado |
| P0 / P1 / P2 | Bloquea la integración / MVP / después |

## Quién hace qué

| Alex + su IA | Equipo de MCE Business | Externo |
|---|---|---|
| Módulo, motor, harness, tests, migraciones propuestas, licencias, reportes | Kit, revisión, permisos, menú, agentes, puertos reales, migraciones aplicadas, despliegue | Meta: revisión y verificación de la app |

Alex no despliega, no mergea y no toca bases de MCE.

## Qué no incluye

El paquete no trae claves, datos reales ni código interno de Business. Lo que MCE todavía no definió está en
el master spec §18 con un valor vigente, así que podés llegar hasta E5 sin esperar nada de MCE. Lo único que queda afuera de
tu alcance es probar contra los servicios reales de Business y de Meta: eso lo hace MCE al integrar.

## Versiones

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0.0 | 2026-12-16 | Primera versión |

Solo MCE publica versiones nuevas. Un cambio incompatible del contrato sube el número mayor.
