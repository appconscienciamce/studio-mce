---
name: studio-mce
description: Installs, pairs, starts, stops, updates and uninstalls the Studio MCE video engine on the person's own computer (Windows 10+ or macOS). Use when the person wants to edit reels or videos with Studio MCE, or asks to install, pair, check, start, stop, update or remove the Studio MCE engine.
---

# Studio MCE: motor de video en tu compu

Hablale a la persona en español rioplatense (voseo), claro y cálido, sin tecnicismos. Antes de correr cada comando, explicá en una o dos frases qué hace y por qué. Corré UN paso por vez y esperá el permiso normal de Claude Code. Nunca encadenes pasos que la persona no vio.

Qué es esto: el motor pesado de Studio MCE (transcripción, cortes, subtítulos, render) corre SOLO en la compu de la persona. Los videos no se suben a ningún lado. MCE Business (https://business.conscienciamce.com) es donde entra, ve Studio y empareja su compu.

Aviso: esta versión es para pruebas internas de MCE. Si la persona no es del equipo de MCE, avisale que todavía no está habilitada para alumnos y frená.

## Reglas de seguridad (no negociables)

- Nunca corras nada como administrador ni con sudo. Nada de esto lo necesita. Si algo lo pide, frená y explicá.
- Nunca desactives el antivirus, SmartScreen ni Gatekeeper. Explicá el aviso y dejá que la persona decida.
- Nunca pegues, leas, imprimas ni pidas el token del dispositivo. No abras `config.json`, `datos/local_token` ni ningún archivo `.env`. Si la persona te pega un token por error, decile que no lo haga y que lo revoque en Business.
- Nunca bajes nada que no esté fijado: el motor sale SOLO de `engine-pin.json` (tag exacto + sha256), con el script `studio_setup.py fetch`. Nada de `curl | sh`, ni ramas sin fijar, ni otras direcciones.
- Si un hash no coincide, o el pin dice `PENDING-RELEASE`, frená y avisá al equipo de Studio MCE. No sigas ni lo "arregles" bajando otra cosa.
- Solo se empareja con https://business.conscienciamce.com. Nunca uses `--custom-business` ni `--dev`.
- Nunca instales software del sistema en silencio (Python, etc.). Decile a la persona cómo hacerlo ella.

## Cómo correr los scripts

- Ayudante del plugin (solo biblioteca estándar de Python): `python "${CLAUDE_PLUGIN_ROOT}/scripts/studio_setup.py" <home|pin|fetch|start|stop|status>`. En macOS, `python3`. En Windows, `python` o `py -3`.
- La carpeta del motor se llama STUDIO_HOME: `studio_setup.py home` la muestra (Windows `%LOCALAPPDATA%\StudioMCE`, macOS `~/Library/Application Support/StudioMCE`).
- Después de instalar, TODO se corre con el Python del motor: `STUDIO_HOME/venv/Scripts/python.exe` en Windows, `STUDIO_HOME/venv/bin/python` en macOS.

## Instalar (flujo `instalar`)

1. **Revisar la compu.** Mirá el sistema operativo, el espacio libre (hacen falta unos 10 GB) y si hay Python 3.12 (`py -3.12 --version` en Windows, `python3.12 --version` en macOS). Si falta Python 3.12, no lo instales vos: decile que lo baje de https://www.python.org/downloads/ solo para su usuario (sin administrador) y que vuelva. Safari no sirve para usar Studio: Chrome, Edge o Firefox.
2. **Revisar el pin.** Corré `studio_setup.py pin`. Si falla (`PENDING-RELEASE` o formato raro), frená y explicá que todavía no hay una versión publicada del motor.
3. **Bajar el motor.** Explicá: "Voy a bajar el motor desde la página de versiones de MCE en GitHub, verificar que el archivo es exactamente el esperado y recién ahí abrirlo". Corré `studio_setup.py fetch`. Imprime `SOURCE=<carpeta>`. Si dice HASH MISMATCH, frená (regla de seguridad).
4. **Instalar con el instalador que vino adentro.** Explicá que es el mismo instalador de un comando de Studio, pero tomado de la carpeta que acabás de verificar (no baja el motor de nuevo): instala studio-engine con su propio Python 3.12, el ffmpeg fijado y los modelos (unos GB, una sola vez), el editor con sus dependencias fijadas por hash, Node 22 y los estilos animados con su navegador fijado, todo dentro de su carpeta de usuario, y al final prende el editor en 127.0.0.1:8800. Tarda un rato. Usá la carpeta de `studio_setup.py home` como `<HOME>` y la que imprimió `fetch` como `<SOURCE>`. Con su permiso:
   - macOS y Linux: `STUDIO_HOME="<HOME>" STUDIO_SOURCE="<SOURCE>" sh "<SOURCE>/install/install.sh"`
   - Windows (PowerShell): `$env:STUDIO_HOME="<HOME>"; $env:STUDIO_SOURCE="<SOURCE>"; powershell -NoProfile -ExecutionPolicy Bypass -File "<SOURCE>\install\install.ps1"` (Bypass vale solo para ese proceso; no cambia nada de la compu ni pide administrador)
   El instalador revisa primero la compu (espacio, memoria, sistema). Si frena con un faltante, contale en palabras simples qué falta, ayudala a resolverlo y volvé a correr el mismo comando: retoma lo que falta. No agregues `STUDIO_ANIMATED=0` salvo que lo pida.
5. **Confirmar que quedó andando.** El instalador termina con `ready` y el editor respondiendo. Comprobalo con `studio_setup.py status` (muestra `GET http://127.0.0.1:8800/api/version` con `api: 2`).
6. **Chequear.** `<venv python> "STUDIO_HOME/estudio-ia/paquete/chequeo.py"`. Resumilo.
7. **Limpiar** la carpeta `STUDIO_HOME/descargas` solo si la persona quiere recuperar espacio (preguntale).
8. Seguí con **iniciar** y **emparejar**.

## Iniciar (flujo `iniciar`)

Explicá: "Prendo el motor en tu compu; solo escucha en 127.0.0.1, nadie de afuera puede entrar". Corré `studio_setup.py start`. Confirma `GET http://127.0.0.1:8800/api/version` (el script lo hace y lo muestra; si no, `curl http://127.0.0.1:8800/api/version`). Si el puerto 8800 está ocupado por otra cosa, decile qué pasó; no mates procesos que no sean los del motor.

## Emparejar (flujo `emparejar`)

1. El motor tiene que estar andando (`studio_setup.py status`).
2. Pedile a la persona el código: lo copia de Business, en Studio, "Tu computadora". Tiene el formato `XXXXX-XXXXX`, dura 10 minutos y sirve una sola vez.
3. Validá que sea exactamente 10 letras o números con un guion opcional en el medio (`^[A-Za-z0-9]{5}-?[A-Za-z0-9]{5}$`). Si trae otra cosa, no lo corras.
4. Corré `<venv python> "STUDIO_HOME/editor/emparejar.py" pair <CODIGO>`. Si quiere un nombre propio para su compu, `--name "Mi compu"`: aceptá SOLO nombres que cumplan `^[\w .-]{1,40}$` (letras, números, espacio, punto, guion, guion bajo) y rechazá cualquier otra cosa sin correrla; ese texto va a un comando de la terminal.
5. Mostrá solo si salió bien o el error en palabras simples. El script guarda el token por su cuenta: no lo leas ni lo muestres. Si vence el código, que genere otro en Business.

## Estado (flujo `estado`)

`studio_setup.py status`, `<venv python> "STUDIO_HOME/estudio-ia/paquete/chequeo.py"` y `<venv python> "STUDIO_HOME/editor/emparejar.py" status` (con `--check` para preguntarle a Business). Resumí: instalado, andando, versión, emparejado sí/no. Nunca muestres el contenido de config.json.

## Detener (flujo `detener`)

`studio_setup.py stop`. Solo frena el motor que arrancó este plugin.

## Actualizar (flujo `actualizar`)

Una versión nueva del motor llega cuando el equipo publica un release y actualiza `engine-pin.json` en una versión nueva del plugin. Pasos: pedile que actualice el plugin (`/plugin marketplace update consciencia-mce` y después `claude plugin update studio-mce@consciencia-mce` en una terminal, o el botón "Update now" en `/plugin`), después `detener`, repetí los pasos de instalar 2 a 6 (el instalador conserva los datos) y `iniciar`. Sin un pin nuevo y válido no hay nada que actualizar: no bajes versiones por tu cuenta.

## Desinstalar (flujo `desinstalar`)

1. Explicá qué se borra: el motor, el entorno de Python, los modelos y los trabajos (los videos que armó el motor en su compu). Preguntá si quiere guardar algo de `STUDIO_HOME/trabajos` antes.
2. `studio_setup.py stop`.
3. `<venv python> "STUDIO_HOME/editor/emparejar.py" unpair` (olvida el emparejado en esta compu).
4. Pedí confirmación explícita y recién ahí borrá la carpeta STUDIO_HOME, mostrando la ruta exacta. Verificá que sea la carpeta de Studio MCE (que tenga `editor/servidor.py`) y que no sea la carpeta personal ni la raíz del disco.
5. Recordale que en Business, en Studio, "Tu computadora", revoque esta compu para que el emparejado deje de valer allá también.

## Si algo falla

- **Safari**: no es compatible. Usá Chrome, Edge o Firefox.
- **Chrome pide permiso de "red local" / "dispositivos de la red local"**: hay que permitirlo; sin eso Business no puede hablar con el motor de tu compu.
- **Puerto 8800 ocupado**: otro programa lo usa. Cerralo o, con permiso, usá otro puerto con la variable `STUDIO_PORT`; el emparejado y Business usan el puerto configurado.
- **Windows SmartScreen o antivirus avisan**: explicá que el motor corre scripts de Python y programas bajados y verificados; que lea el aviso y decida ella. No desactives nada.
- **macOS Gatekeeper**: lo mismo; el motor no es una app firmada, son archivos de Python.
- **Sin placa de video (GPU)**: anda igual pero tarda más en transcribir y renderizar; es normal.
- **Falló la instalación a mitad**: el instalador se puede volver a correr; retoma lo que falta. Pedile el mensaje de error (sin tokens) y ayudala a leerlo.
