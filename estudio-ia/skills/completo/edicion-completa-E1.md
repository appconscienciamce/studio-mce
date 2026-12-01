# Edición COMPLETA · estilo E1 "Tarjetas neón"

Para creadores que hablan a cámara (marca personal, desarrollo personal, espiritualidad, negocios). Se suma a la edición básica:
- **Tarjetas neón:** imágenes chicas creadas con IA, con borde neón, que flotan ARRIBA DE LA CABEZA o justo DONDE APUNTA con el dedo. Entran con rebote, flotan, el neón late y la imagen hace un zoom lento. Nunca a pantalla completa y nunca tapando la cara.
- **Subtítulos "Santiago":** palabras chicas separadas que se van sumando, frases de énfasis en letra redondeada gruesa y la palabra CLAVE enorme al centro, de gris a blanco.
- **Pantalla blanca** con texto negro para LA frase fuerte del video (una, como mucho dos).
- **Música creada con IA** según la emoción del video, que baja cuando habla y sube en el cierre.
- Color cálido y textura suave de cine.

Costo para el alumno: unos USD 0,10 a 0,20 por video en APIMART (6 a 8 imágenes + 1 música). Tiene un freno de gasto: tope de USD 0,60 por video.

## Requisitos
- El corte ya está APROBADO por el alumno (skill `edicion-basica`, pasos 1 a 3).
- Llave de APIMART guardada. Si no la tiene, guialo: crear cuenta en apimart.ai, cargar saldo (con USD 5 alcanza para muchos videos) y copiar la llave de "API Keys". Después corré `python motor/generar.py llave <LLAVE>` y `python motor/generar.py saldo`. La llave no se muestra nunca en pantalla.

## Pasos (con el Python de EstudioEdicion/.venv)
1. **Leé el corte:** `recepcion/palabras_bruto.json` tiene cada palabra con su segundo DENTRO del corte. Todos los tiempos del plan van en esa escala.
2. **Mapa emocional, en una línea por parte:** de qué habla y qué emoción tiene (intriga, revelación, inspiración, cierre). Con eso elegís la música y dónde sube.
3. **Momentos para tarjetas:** de 5 a 8, uno cada 4 a 8 segundos, sobre palabras concretas que se puedan ver (lugares, objetos, escenas, conceptos con imagen clara). Cada tarjeta dura 2 a 4 segundos y entra justo en la palabra.
   - **Gestos:** si dice "acá", "esto", "esta", "mirá" o similar, sacá un cuadro de ese segundo (`ffmpeg -ss <seg> -i recepcion/bruto.mp4 -frames:v 1 cuadro.jpg`) y MIRALO. Si apunta con el dedo, la tarjeta va donde apunta (cx y abajo en píxeles), sin tapar la cara.
   - Si no hay gesto: arriba de la cabeza (vertical 1080x1920: `abajo` ~540; `cx` 320, 540 o 760, alternando).
   - Antes de renderizar, revisá con un cuadro que ninguna tarjeta tape la cara.
4. **Imágenes:** escribí `imagenes.json` con `{"01-nombre": "descripción EN INGLÉS de una escena concreta", ...}`. Que sean escenas reales y con personas o lugares; nada de carteles ni texto. Corré `python motor/generar.py imagenes proyectos/<nombre> proyectos/<nombre>/imagenes.json --estilo E1`. Si la marca del alumno no es mística, usá `--estilo neutro`.
   - Si una imagen no sirve, borrá ese png y volvé a correr: solo genera las que faltan.
5. **Música:** `python motor/generar.py musica proyectos/<nombre> "<género, instrumentos, emoción, bpm, instrumental>"`. Salen 2 pistas: elegí la que acompaña mejor la emoción (o preguntale). Si el alumno prefiere su propia música, usala y no generes.
6. **Plan:** escribí `proyectos/<nombre>/plan_completo.json`. El formato está documentado al principio de `motor/terminar_completo.py`. Claves = las 4 o 6 palabras más importantes. Medianas = 2 o 3 frases de énfasis. Blancas = la frase fuerte. Colores del neón = los de su marca (`mi-marca.json`), o dorado/violeta por defecto.
7. **Render:** `python motor/terminar_completo.py proyectos/<nombre>` → `final_completo.mp4`. Abrile la carpeta.
8. **Cierre:** `python motor/generar.py gasto proyectos/<nombre>` y decile en una línea cuánto le costó ese video.

## Reglas de calidad (salen de ediciones reales; no las saltees)
- Nada de B-roll a pantalla completa en este estilo: las imágenes van como tarjetas.
- Si apunta con el dedo, la imagen va DONDE apunta. Es lo que más se nota cuando falta.
- Nunca congelar imagen. Nunca tapar la cara.
- La música es lo más importante para la emoción: tiene que acompañar la historia, no ser un fondo cualquiera. Si queda baja, subí `volumen` (0,30 a 0,45).
- Los tramos de `recepcion/coberturas.json` (mira el guion mientras habla) se tapan con una tarjeta en ese momento, si se puede.
- Los sonidos de efecto solo se usan si el alumno tiene los suyos en `EstudioEdicion/sfx/` (pocos, 5 o 6, distintos y bajos).

## Correcciones
El alumno opina con palabras: "más música", "esa imagen no", "la tarjeta tapa", "otra palabra grande". Cambiá solo el plan, o regenerá solo esa imagen, y volvé a correr el paso 7. Si corrige lo mismo dos veces, proponelo como mejora con `proponer_mejora`.
