# 01 · Arquitectura

## Un VPS, varios servicios chicos

Todo corre en **un VPS Ubuntu** (el nuestro tiene 4 núcleos y 16 GB). Cada pieza es un servicio `systemd` aparte,
escuchando solo en `127.0.0.1`, y **Caddy** les pone HTTPS con un subdominio cada una.

| Servicio | Carpeta en el VPS | Puerto | Subdominio | Código acá |
|---|---|---|---|---|
| Editor (app web) | `/opt/editor-consciente` | 8800 | `editor.` | `editor-app/` |
| Motor de edición | `/opt/creativos/edicion` | — (lo llama el editor) | — | `motor-edicion/` |
| Estudio MCP (llaves + skills) | `/opt/estudio-ia` | 8770 | `estudio.` (`/mcp`) | `estudio-ia/` |
| Licencias | `/opt/licencias-editor` | 8820 | `licencias.` | `licencias/` |
| PocketBase (panel, usuarios, Órbita) | `/opt/sinapsis` | 8790 | `app.` | `dashboard/` |
| Órbita (publicador) | `/opt/orbita` | — (timer 10 min) | `orbita.` → `app.#orbita` | `orbita/` |
| Panel de anuncios | `/opt/piloto` | 8890 | `anuncios.` | `cerebro-sinapsis/panel/` + `pack-anuncios/` |
| Landing + API de aplicaciones | `/opt/sinapsis-web` | 8840 (`/api/*`) | dominio raíz | `landing/` (backend en `landing/backend/aplicar.py`) |
| Órbita · conexión de YouTube | `/opt/orbita` | 8797 (`/youtube/*`) | `orbita.` | `orbita/yt.py` |

Python del motor: un venv propio con WhisperX y **torch versión CPU** (`/opt/creativos/venv-wx`).
Lo instalamos desde `download.pytorch.org/whl/cpu`, sin paquetes `nvidia-*`. Así pasó de 8 GB a 2,9 GB y transcribe igual.

## Cómo se hablan

```
navegador del creador ──HTTPS──► Caddy ──► editor (8800) ──► motor (subprocess, un trabajo a la vez)
                                                 │                 └─► ApiMart (plan con Claude + imágenes) solo en estilos con IA
                                                 └─► llaves.json del Estudio (misma llave est_ sirve para app y Claude Code)

Claude Code del alumno ──MCP──► estudio (8770): mi_acceso · listar_skills · cargar_skill · proponer_mejora
                                   └─ las skills "madre" son solo lectura (root + git); el servicio no puede escribirlas

editor del CLIENTE (su VPS) ──cada 6 h──► licencias (8820): ¿sigue activa? → permiso firmado Ed25519 (10 días de gracia)

panel (PocketBase 8790) ◄── Órbita lee/escribe orbita_cuentas y orbita_piezas
                        ◄── hook kit.pb.js: "Descargar mi carpeta" crea la llave del alumno en el Estudio y baja el zip
```

## Decisiones de fondo (y por qué)

- **El render nunca en la PC del creador ni en un servidor compartido.** Un video a la vez tarda unos 8 min por minuto en 4 núcleos.
  Si se comparte el servidor, la cola se vuelve lenta. Por eso cada cliente tiene su servidor, y paga él su VPS y sus imágenes.
  Además, sus datos quedan en lo suyo.
- **Lo básico se edita sin IA** (scripts propios) y no gasta tokens. La IA entra solo en lo creativo: elegir qué imagen va en qué palabra
  y qué dice cada panel. Cuesta entre USD 0,05 y 0,10 por video.
- **Una sola fuente de código.** La PC es la fuente: se sube con `editor-app/subir.sh`, que respalda lo que hay en el VPS antes de pisar.
  Nunca se edita a mano en el servidor.
- **Base libre**: HyperFrames (Apache 2.0) + FFmpeg. **Remotion no**, porque su licencia es paga para equipos de 4 o más.
- **Llaves cortables**: cada alumno o cliente tiene una llave `est_…`. Se revisa en cada pedido, así que cortarla corta el acceso al instante.
