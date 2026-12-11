# Studio MCE — ecosistema SINAPSIS para creadores (código + documentación)

Este repo trae **todo lo que construimos** para que un creador de contenido grabe, y el sistema
**edite, publique y anuncie** solo. Está para que lo estudien, lo adapten a su marca y lo monten
en su propio servidor.

> Es una **copia de referencia**. El sistema original sigue corriendo aparte, y lo que cambien acá no lo afecta.
> Las direcciones, IPs y llaves se reemplazaron por marcadores (`TU-DOMINIO.com`, `TU_IP_VPS`,
> `tu_llave_vps`). Antes de correr cualquier cosa, pongan los suyos.

## Qué hay en cada carpeta

| Carpeta | Qué es | Dónde corre |
|---|---|---|
| [`editor-app/`](editor-app/) | **Tu Editor Consciente**: app web donde el creador sube su video crudo, elige estilo y recibe el video terminado | Servidor (Python + Starlette, puerto 8800) |
| [`estudio-mce/`](estudio-mce/) | **Studio MCE**: el mismo editor con la identidad de Consciencia MCE (ver su `LEEME.md`). Se rearma solo desde `editor-app/` | Servidor (igual que el editor) |
| [`motor-edicion/`](motor-edicion/) | El **motor de edición**: corte en bruto, retomas, silencios, subtítulos, tarjetas, música, estilos E1–E8 | Servidor (Python, ffmpeg, WhisperX, MediaPipe, HyperFrames) |
| [`estudio-ia/`](estudio-ia/) | **Estudio de edición por Claude Code**: servidor MCP con llaves, skills "madre", paquete instalable del alumno, guiones del tutorial | Servidor (MCP, puerto 8770) + PC del alumno |
| [`licencias/`](licencias/) | Servidor de **licencias** (código de un solo uso atado al servidor del cliente) + instalador + empaquetado compilado | Nuestro servidor (puerto 8820) |
| [`orbita/`](orbita/) | **Órbita**: publicador propio multicuenta (Instagram, Facebook, YouTube) con cola y aprobación | Servidor (timer cada 10 min) + PocketBase |
| [`dashboard/`](dashboard/) | **Panel SINAPSIS**: login, cursos/clases, mentorías, invitaciones, Órbita, carta astral/diseño humano y el módulo **Tu marca** (ADN de marca, mesa de trabajo, espía de competidores, resultados, asistente IA) | PocketBase + front estático |
| [`cerebro-sinapsis/`](cerebro-sinapsis/) | **Kit "cerebro"** que el cliente clona desde GitHub: Claude Code ya configurado, comandos `/editar /publicar /anunciar`, se actualiza solo + panel de anuncios | PC o servidor del cliente |
| [`pack-anuncios/`](pack-anuncios/) | **Piloto de anuncios**: conecta Meta, carga creativos en campañas, revisa números contra reglas y propone/aplica cambios | Servidor del cliente |
| [`skills-claude/`](skills-claude/) | Skills de Claude Code para elegir y aplicar formatos de edición | Claude Code |
| [`landing/`](landing/) | Landing del ecosistema (versión corta `index.html` y larga `larga.html`) | Estático |
| [`maqueta-app-estudio/`](maqueta-app-estudio/) | Maqueta navegable (sin backend) del flujo completo de la app: marca → subir → corte → terminado → Órbita | Estático |
| [`descargador-yt/`](descargador-yt/) | **Descargador YT**: app de escritorio que baja videos, audio y portadas de YouTube, Instagram, TikTok y Pinterest, y transcribe audios a texto con whisper. Incluye los scripts para armar las versiones de Mac (chip Apple e Intel) y Windows | PC del usuario (Mac 12+ o Windows 10/11) |

## Cómo encaja todo (el embudo)

```
grabar (crudo) ──► EDITOR (corte en bruto → aprobar → estilo) ──► video terminado
                                                     │
                       ┌─────────────────────────────┴─────────────────────────┐
                       ▼                                                       ▼
              ÓRBITA (publica orgánico                               PILOTO (lo carga como anuncio
              en varias cuentas a la vez)                            en Meta, con reglas y techos)
                       │                                                       │
                       └──────────► números ──► aprendizajes ◄─────────────────┘
                                                     │
                                  el próximo /editar los lee antes de editar
```

Una pieza tiene **un solo nombre en todos lados**: archivo, Órbita, anuncio y `utm_content`.

## Lean en este orden

1. [`docs/01-arquitectura.md`](docs/01-arquitectura.md): servidores, servicios, puertos y cómo se hablan.
2. [`docs/02-motor-y-formatos.md`](docs/02-motor-y-formatos.md): cómo se edita y las **reglas que costaron caro**.
3. [`docs/03-licencias-y-servidor-del-cliente.md`](docs/03-licencias-y-servidor-del-cliente.md)
4. [`docs/04-orbita.md`](docs/04-orbita.md)
5. [`docs/05-cerebro-packs-y-piloto.md`](docs/05-cerebro-packs-y-piloto.md)
6. [`docs/06-dashboard.md`](docs/06-dashboard.md)
7. [`docs/07-oferta-y-escalera.md`](docs/07-oferta-y-escalera.md): cómo lo vendemos.
8. [`docs/08-pendientes.md`](docs/08-pendientes.md): qué está a medio hacer.
9. [`docs/09-tu-marca.md`](docs/09-tu-marca.md): módulo Tu marca (ADN, mesa, espía, resultados, asistente).

Este repo se actualiza desde nuestro lado cada vez que sumamos algo nuevo.

## Qué NO viene en el repo (a propósito)

- **Llaves y contraseñas**: ApiMart, Meta, PocketBase, SMTP, Cloudflare R2. Cada uno usa las suyas, en `.env` o `~/secretos/`, nunca en el código.
- **Videos de muestra y crudos**: eran grabaciones personales nuestras. Las carpetas `web/muestras/` y `landing/muestras/` quedan vacías: graben sus propios ejemplos.
- **Efectos de sonido de terceros**: tienen licencia dudosa. El motor busca `glitch.mp3` / `golpe.mp3`; pongan los suyos.
- **Kits pagos de terceros**: no se incluyen. Todo lo que está acá es código propio.
- **Modelos** (WhisperX, `face_landmarker.task` de MediaPipe, DeepFilterNet): se bajan de sus fuentes oficiales (ver docs/02).

## Para arrancar con Claude Code

Abran esta carpeta en Claude Code y pídanle:

> "Leé el README y la carpeta docs. Quiero montar esto con mi marca en mi VPS: decime qué necesito y armá un plan."

Requisitos base del servidor: Ubuntu, 4 núcleos y 16 GB de RAM (un video a la vez), Python 3.12, ffmpeg, Node 22 (para HyperFrames), Caddy (HTTPS) y PocketBase 0.40.x.
