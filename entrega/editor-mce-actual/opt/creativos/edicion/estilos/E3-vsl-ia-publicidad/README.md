# E3 · Motion UI con presentador
Referencias (2026-11-13, bajadas en VPS /opt/creativos/edicion/referencias/e3/):
- Anuncio: instagram.com/p/Dd2vot2gPIb (36 s)  · VSL: edicaomia.com.br/es  (assets/vsl-es.mp4, 178 s)
- Autor: Tiago Lemos. Oferta: curso USD 47, 7 días de garantía, "usá Codex o Claude Code", bonos: guía + prompts + templates + skills.
  (Es competencia directa del producto de edición: mismo mercado, mismo precio de entrada.)

## Qué tiene la edición
1. Paleta de marca fija (violeta/negro), set oscuro con luces violetas. Todo el video respira la misma identidad.
2. MARCO: el presentador se achica a una tarjeta redondeada (abajo o a un costado) y abre espacio arriba para explicar.
3. PANELES DE INTERFAZ animados: chat con el prompt escribiéndose, línea de tiempo de editor, checklists, tarjetas de
   precio, "Codex vs Claude Code". Parecen apps reales (motion UI), no imágenes.
4. LETTERING DETRÁS de la persona ("DIRECCIÓN", "MÁQUINA DE EDICIÓN" pasando detrás de la cabeza) -> requiere recorte de la persona.
5. CAPAS EN 3D: la imagen se separa en 5 capas en perspectiva ("5 capas · profundidad real").
6. Íconos que acompañan lo que dice; imágenes que entran justo en la palabra.
7. Títulos: overline chica en mayúsculas espaciadas + titular grande blanco con palabra en violeta ("Abre espacio para *explicar*").
8. Subtítulos: chicos, blancos, palabra por palabra, centro-abajo, palabra clave en violeta.
9. Botón tipo píldora para el CTA ("Toca en Más información") y placa final con logo.

## Qué hace falta construir (no está en el motor todavía)
- Render HTML -> video (HyperFrames, base ya elegida) para paneles UI, títulos y placas con la marca del creador.
- Recorte de persona (matting) en el VPS para lettering detrás y "sin pantalla verde".
- Composición "marco": presentador en tarjeta animada + panel arriba (ffmpeg, se puede ya).
- Kit de marca por creador: colores, tipografías, logo.

## V1 hecha (2026-11-13) con la marca de Alex (negro/hueso/dorado, sin violeta)
armar_e3.py genera el proyecto HyperFrames (VPS: /opt/creativos/edicion/e3/proy). Escenas: título, chat que se escribe solo +
checklist (marco), 3 imágenes en capas 3D (marco), lettering DETRÁS de la cabeza (remove-background, ~45 s por tramo de 2 s),
ruta del viaje (marco), meta con barra de progreso, "Ya está hecho" (marco), tarjetas de gestos con etiqueta, placa final.
Subtítulos Inter blancos con palabra clave dorada; en marco van abajo dentro de la tarjeta.
Render: 5,3 min en el VPS (1.900 cuadros). Costo extra: USD 0 (reusa imágenes).
Lecciones: no animar letterSpacing (lint); cargar GSAP en index.html; texto detrás: bajar el título para que el pelo lo tape 30-50%.
