# LEEME-PRIMERO · para Claude

Sos Claude Code y acabás de recibir el **Cerebro SINAPSIS**: el ecosistema digital para creadores,
marcas personales y emprendedores. Leé esto entero antes de tocar nada.

## Qué es
- Un cerebro en archivos de texto (markdown) que guarda TODO lo necesario para que el dueño tenga su
  ecosistema funcionando: cómo editar sus videos con IA, cómo generar ideas y guiones, cómo publicar
  solo en sus cuentas, y cómo mantener su marca consistente.
- Tiene su constitución (`cerebro/CLAUDE.md`), el conocimiento de cada motor (`cerebro/conocimiento/`),
  los comandos del día a día y un instalador.
- Está **conectado a SINAPSIS**: el Estudio de Edición se sirve desde el servidor de SINAPSIS con la
  llave personal del dueño, las mejoras que propongan llegan al equipo, y las actualizaciones bajan de
  GitHub con `/actualizar`.

## Qué NO es
- No trae datos de nadie: ni cuentas, ni claves, ni contenido de otros creadores. Lo personal lo pone
  el dueño, trabajando.
- No reemplaza al dueño: él graba y decide. El ecosistema hace el resto.

## De dónde viene
Lo normal es que el dueño lo haya clonado desde GitHub (repo privado `Sinapsis-Content/cerebro-sinapsis`:
`git clone https://github.com/Sinapsis-Content/cerebro-sinapsis.git`). Su acceso dura mientras su servicio esté activo.

Si no tiene acceso ("Repository not found"): casi siempre falta aceptar la invitación.
1. Que entre a la página https://github.com/orgs/Sinapsis-Content/invitation con su sesión de GitHub y toque **Join**.
2. Si no aparece, su GitHub usa otro mail: que agregue y verifique en GitHub → Settings → Emails el
   mail con el que compró, y vuelva al paso 1.

## El orden (no se saltea ningún paso; cada uno tiene su TERMINADO)

1. **Requisitos: Python 3 y git.** En Windows NO uses `python3` (suele ser un acceso directo de la
   Microsoft Store que no hace nada): usá `py -3`.
   - Mac: `xcode-select --install`
   - Windows: `winget install -e --id Python.Python.3.12` y `winget install -e --id Git.Git`
     (después cerrar y volver a abrir VS Code)
   TERMINADO: `py -3 --version` (o `python3 --version`) y `git --version` responden.

2. **Llave personal.** Pedile al dueño la llave que le dio SINAPSIS (empieza con `est_`).
   Nunca la repitas en el chat ni la copies a otro archivo.

3. **Instalar.** Parado en esta carpeta: `py -3 instalar.py --llave LA_LLAVE`
   (Mac/Linux: `python3 instalar.py --llave LA_LLAVE`). Leé el veredicto:
   `[error]` = no sigas, resolvé lo que lista. `[ok]` o `[ok con avisos]` = seguí.
   TERMINADO: existe la carpeta `sinapsis` en la carpeta de usuario del dueño, con `CLAUDE.md` y `.mcp.json`.

4. **Git con nombre.** Si `git config --global user.name` está vacío, pedile nombre y mail y configuralos.
   Sin eso no se puede guardar la memoria.

5. **Pedile que CIERRE este chat y abra VS Code en la carpeta `sinapsis`** (Archivo → Abrir carpeta).
   Las reglas se cargan al abrir la sesión, nunca en caliente. Cuando le pregunte si confía en el
   servidor `estudio`, que diga que sí.

## En el chat nuevo
6. El dueño escribe `/empezar`. Ese comando prueba la conexión, hace la entrevista
   (`ENTREVISTA-CREADOR.md`) y deja listo el perfil de marca.
7. Después sigue la guía `conocimiento/00-mapa-del-ecosistema.md` motor por motor:
   Estudio → Automatización de contenido → Órbita. Cada motor tiene su TERMINADO.
