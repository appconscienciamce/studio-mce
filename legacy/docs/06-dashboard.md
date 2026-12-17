# 06 · Panel SINAPSIS (dashboard del alumno/cliente)

**Base:** PocketBase 0.40.x (servicio en 127.0.0.1:8790, Caddy con `request_body` de 6 GB para videos). El front es estático,
en `pb_public` (`dashboard/index.html`, `app.js`, `carta.js`, `textos.js`), y se publica con `dashboard/publicar.sh`.

## Qué tiene

- **Login** real, "olvidé mi contraseña" con plantilla en español (SMTP de la casilla propia) y un ojito para mostrar la contraseña.
- **Links de invitación** (colección `invitaciones` + hook `servidor/unirme.pb.js`): `#unirme/CODIGO`, pantalla "en revisión",
  aprobación del admin y mail "Ya tenés acceso".
- **Formación**: cursos y clases con progreso. Las clases del Estudio son tutoriales en video.
- **Estudio**: botón "Descargar mi carpeta" (hook `servidor/kit.pb.js`). Crea la llave del alumno en el Estudio y baja el zip listo para Claude Code.
  Si se borra al usuario, se le corta la llave.
- **Órbita** (admin): cola, calendario y números.
- **Mentorías** con pestañas, **Growth Operator** y la pestaña **Anuncios**, que abre el panel del piloto.
- **Rangos** del alumno: Destello > Chispa > Llama > Fuego > Sol > Constelación.
- **Tu mapa**: carta astral + diseño humano (`carta.js` con astronomy-engine, MIT; ciudades por geocoding de Open-Meteo).
- **Intro de bienvenida** (el cerebro crece y se encienden las sinapsis, ~3 s) y aviso de "Hay una versión nueva".
- **Copia diaria** de PocketBase a Cloudflare R2 (`servidor/copia_r2.py`, guarda 7).

## Estética

Fondo marrón cálido + dorado. Playfair Display bold con **una** palabra en itálica dorada, *eyebrow* en Montserrat 800 muy espaciado, Poppins,
píldoras con borde dorado. Logo: cerebro dorado + "SINAPSIS" en Cormorant Garamond.
**Cambien todo esto por su propia marca.**

## Pruebas

`prueba_vivo.py`, `prueba_invitacion.py` y `prueba_clases.py` (Playwright) crean usuarios de prueba contra el servidor real y los borran al terminar.
Leen la contraseña del superusuario de `~/secretos/sinapsis.txt` (no viene en el repo).
