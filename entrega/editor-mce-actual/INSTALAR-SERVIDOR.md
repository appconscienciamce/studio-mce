# Migración: del servidor con rutas fijas al editor local

Este documento reemplaza al instructivo viejo para montar el editor en un servidor. **Ya no se instala en un servidor**: el motor corre solo en la computadora de cada persona (ver `docs/LOCAL_MODE.md`).

## Qué rutas cambiaron

El editor usaba rutas absolutas del servidor. Ahora todo cuelga de una sola carpeta, `STUDIO_HOME`, con el mismo orden relativo:

| Antes (servidor) | Ahora (`STUDIO_HOME`) |
|---|---|
| `/opt/creativos` | `creativos/` |
| `/opt/estudio-ia` | `estudio-ia/` |
| `/opt/editor-consciente` | `editor/` |
| `/opt/yt-venv`, `/opt/creativos/venv-wx` | `venv/` (un solo entorno de Python) |
| `/usr/local/share/fonts/creativos` | `editor/extras/fuentes/` |

`STUDIO_HOME` por defecto:

- Windows: `%LOCALAPPDATA%\StudioMCE`
- macOS: `~/Library/Application Support/StudioMCE`
- Linux: `~/.local/share/studio-mce`

Se puede cambiar con la variable de entorno `STUDIO_HOME`. Todo el código lee la ruta desde `studio_home.py`.

## Qué se fue

- El servicio de systemd, el proxy y el dominio: el servidor escucha solo en `127.0.0.1`.
- El archivo de llaves `est_`: el acceso es un token propio de cada instalación.
- La descarga del instalador de Windows desde el servidor.
- La llave de ApiMart: la IA sale por MCE Business (ver `docs/LOCAL_MODE.md`).

La instalación la hace el plugin de Claude Code (`plugin/studio-mce`), que pide permiso en cada paso y corre `install/install.sh` o `install.ps1` desde el Release verificado. `chequeo.py` revisa la carpeta instalada.
