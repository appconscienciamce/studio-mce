# Edición de video del Estudio: corte automático + subtítulos + música

Esto es lo que hace el Estudio con el video crudo de un creador que habla a cámara: corta las retomas, repeticiones, pausas y momentos mirando el guion, le pone subtítulos y música, y entrega un MP4 listo para subir. El alumno NO edita nada: graba, opina con palabras y vos rehacés.

## Antes de empezar
1. Fijate que el motor esté instalado y actualizado (carpeta EstudioEdicion; skill `instalar-estudio`).
2. Si existe `EstudioEdicion/mi-marca.json`, usalo (color, borde, música preferida). Si no existe, al terminar el primer video ofrecele armarlo.
3. Preguntá UNA vez por video: "¿Edición BÁSICA (corte + subtítulos + música, sin costo extra) o COMPLETA (además imágenes y música creadas con IA, unos USD 0,15)?". Si no tiene el plan completo, hacé la básica y contale en una línea que la completa existe. Si tiene el plan completo pero NO tiene llave de APIMART, ofrecele también el estilo E4 "Explicador claro" (completo, sin costo extra). Estilos completos: E1 tarjetas neón, E3 Motion UI, E4 explicador claro (fondo crema, ideal para reels que explican herramientas). La parte COMPLETA se carga con su propia skill (`edicion-completa-E1`, `-E3`, `-E4`).

## Pasos (corré los comandos con el Python de `EstudioEdicion/.venv`)
Windows: `EstudioEdicion\.venv\Scripts\python.exe`. Mac/Linux: `EstudioEdicion/.venv/bin/python`.

**Si el alumno edita en su VPS** (lo eligió en `instalar-estudio`): todos los pasos corren ADENTRO del VPS por SSH, y la compu solo manda y recibe archivos.
- Subí el crudo: `scp "<video del alumno>" <usuario>@<IP>:~/EstudioEdicion/proyectos/<nombre>/crudo.<ext>` (creá antes la carpeta con `ssh ... mkdir -p`).
- Para mirar el corte y el final, bajalos a la compu: `scp <usuario>@<IP>:~/EstudioEdicion/proyectos/<nombre>/recepcion/bruto.mp4 .` (y después `final*.mp4`) y abrile la carpeta.
- Si el video es muy pesado, avisale que la subida depende de su internet; mientras tanto el VPS no gasta nada de su compu.

1. **Proyecto**: creá `EstudioEdicion/proyectos/<nombre-corto-sin-espacios>/` y copiá ahí el video del alumno como `crudo.<extension original>` (mp4/mov). No lo muevas: copialo.
2. **Recepción** (entender el video): `python motor/recepcion.py proyectos/<nombre>`
   - Tarda más o menos lo que dura el video, o el doble en PCs lentas. Avisale.
   - **Si el video YA VIENE EDITADO** (tiene música, clips o zooms, o el alumno dice "ya está cortado"): agregá `--respetar`. No se corta nada: el bruto es el video entero y solo se le suman subtítulos y estilo.
   - Leé `recepcion/informe.md`: ✓ queda, ✗ retoma descartada, ? charla fuera de cámara o murmullo.
   - Si algo está mal clasificado, creá `proyectos/<nombre>/recepcion_ajustes.json` con `{"forzar": {"<número de frase>": "QUEDA"}}` (o "RETOMA") y volvé a correr la recepción. Reusa la transcripción, así que es rápido.
3. **Corte en bruto + control**: `python motor/corte_bruto.py proyectos/<nombre>`
   - Detecta solo si el video es vertical u horizontal.
   - Leé `recepcion/control.md`. Si dice **FRENADO**, revisá cada punto mirando `recepcion/informe.md`:
     - **Retoma real** (dijo lo mismo dos veces para corregirse): arreglalo con `recepcion_ajustes.json` y repetí los pasos 2 y 3.
     - **Falsa alarma** (la misma expresión usada en otro sentido, como "vamos a ver cómo lo resolvemos" y "vamos a ver qué edición hace", o una repetición que es a propósito): se puede seguir. Anotá en una línea por qué es falsa alarma.
     - **"FALTA"** con una palabra rara o un nombre: suele ser el transcriptor que escuchó distinto. Si el sentido está completo, seguí.
     - Nunca le muestres al alumno un corte con una retoma real sin arreglar.
   - Si dice **APROBADO**: mandale `recepcion/bruto.mp4` para que lo mire ANTES de los efectos. "Mirá el corte: ¿se entiende todo, falta o sobra algo?"
4. **Terminar** (cuando aprueba el corte): `python motor/terminar_basico.py proyectos/<nombre> [opciones]`
   - `--musica archivo.mp3`: música del alumno o de un banco libre (por ejemplo la Biblioteca de audio de YouTube). Nunca uses música con derechos de otros.
   - `--subida SEG`: segundo donde arranca el cierre emocional; la música sube un poco ahí.
   - `--color RRGGBB --borde RRGGBB`: colores de los subtítulos (de su marca).
   - `--titulo "línea chica|LÍNEA GRANDE"`: título en los primeros 3 segundos (el gancho).
   - `--volumen 0.34`: volumen base de la música (más alto = más presente).
   - Sale `proyectos/<nombre>/final.mp4`. Abrile la carpeta.
5. **Correcciones**: el alumno dice con palabras qué cambiar ("más música", "sacá esa parte", "otro color"). Rehacé solo el paso que corresponde: cortes en los pasos 2-3, el resto en el 4.
6. **Al final**, una línea: cuánto duró el crudo, cuánto el final y qué se sacó.

## Reglas de calidad (salen de ediciones reales; no las saltees)
- Se queda la ÚLTIMA toma completa de cada frase. Las retomas abandonadas con "..." se descartan.
- Los cortes van en el silencio real del audio, nunca en el medio de una palabra.
- Nunca congelar imagen para tapar algo: se nota.
- Si mira el guion SIN hablar, se corta. Si lo mira MIENTRAS habla, no se toca; queda anotado en `coberturas.json` para taparlo en la edición completa.
- Leer con pausas es normal: no le pidas al alumno que grabe distinto, salvo problemas de luz o audio que no se arreglan editando.
- Corregí los nombres propios que el transcriptor escribe en minúscula.

## Si algo falla
Mirá el error. Si es de instalación, corré `python chequeo.py`. Si no lo resolvés en 2 intentos, mandalo con `proponer_mejora` (tipo "problema"), con el error completo y en qué paso pasó.

## Mejoras
Si el alumno pide algo que el Estudio no hace, o corrige lo mismo más de una vez, proponelo con `proponer_mejora` (tipo "mejora"). Si le gusta, el mentor lo suma para todos.
