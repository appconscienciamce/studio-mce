# Edición COMPLETA · estilo E3 "Motion UI con presentador"

Para videos que EXPLICAN algo: casos, procesos, ofertas, VSL, anuncios. Parece una app que se arma sola alrededor del presentador:
- **Marco:** el presentador se achica a una tarjeta y abre lugar a un panel que explica.
- **Paneles que se arman en la palabra:** lista con tildes o cruces, línea de tiempo, comparación "NO ERA / ERA" con tachado, fórmula.
- **Letras gigantes DETRÁS de la cabeza** (la persona se recorta sola) y números que cuentan ("140 → 13.600").
- **Títulos:** línea chica en mayúsculas espaciadas + titular grande con la palabra clave en color.
- **Foto donde apunta**, con etiqueta. **Fichas** que entran de a una. **Placa final** con su nombre y llamado a la acción.
- Subtítulos chicos con la palabra clave en color de acento. Todo con los colores de SU marca.

Costo para el alumno: si usa imágenes con IA, unos USD 0,01 por imagen (`generar.py`). El render y el recorte son gratis y locales, pero llevan tiempo de máquina.

## Requisitos
- Corte APROBADO (skill `edicion-basica`, pasos 1 a 3).
- **Node.js 22 o más nuevo** (`node --version`). Si falta: Windows `winget install -e --id OpenJS.NodeJS.LTS`; Mac `brew install node`; Linux con nodesource o `nvm install 22`. La primera vez HyperFrames baja su propio Chrome: avisale que tarda unos minutos.
- PC con 8 GB alcanza con `--workers 2`. Con 16 GB o en VPS: `--workers auto`.

## Pasos (con el Python de EstudioEdicion/.venv)
1. **Leé el corte** (`recepcion/palabras_bruto.json`) y armá el mapa: qué se explica en cada parte y qué escena le queda.
2. **Elegí escenas** (en un minuto: 6 a 9). Regla de oro: **cada elemento entra en el segundo exacto de la palabra que lo nombra.**
   - `titulo`: el gancho o un giro ("lo más poderoso / no son los <em>números</em>").
   - `lista`, `linea`, `comparacion`, `formula`: SIEMPRE dentro de un **marco**. El tramo del marco tiene que coincidir con el de/a de la escena.
   - `letras` o `dato` con `"detras": true`: SOLO con el presentador a pantalla completa (fuera de marcos), 1 a 3 por video. Ajustá `y` para que el pelo tape 30-50% de las letras (sacá un cuadro y miralo).
   - `foto`: cuando dice "esta", "acá" o apunta. Mirá el cuadro y poné x/y donde señala, sin tapar la cara.
   - `ventana`: un video chico SIN sonido sobre la presentadora (B-roll en ventanita, entra con rebote). Pedile el clip, guardalo en `proyectos/<nombre>/clips/` y elegí x/y mirando un cuadro para que NO tape la cara. `desde` = segundo del clip donde arranca.
   - `placa_final`: los últimos 2 o 3 segundos.
   - **Antes de elegir**, leé `EstudioEdicion/escenas_usadas.json`: tiene los recursos de cada video anterior. Si la alumna pidió variedad, no repitas los de sus últimos videos. El armado también avisa si se repiten.
3. **Colores**: de `mi-marca.json` del alumno. Si el video está grabado contra una pared clara, poné `"fondo_claro": true` en la marca del plan (si no, los títulos dorados no se leen). Si no tiene, preguntale 1 color de acento y armalo. NUNCA copies la paleta de otra marca.
4. **Imágenes** (si hacen falta): `python motor/generar.py imagenes ...` como en E1.
5. **Plan**: escribí `proyectos/<nombre>/plan_e3.json`. El formato completo, con un ejemplo de cada escena, está al principio de `motor/armar_e3.py`.
6. **Revisá antes de renderizar**: `python motor/armar_e3.py proyectos/<nombre> --solo-armar` y después, desde `proyectos/<nombre>/e3`: `npx hyperframes@0.9.61 lint` y `npx hyperframes@0.9.61 snapshot --at 5,12,20`. Mirá los PNG: nada tapando la cara, textos que entran en el panel y letras legibles. Si el armado dice **AVISO ... zoom**, sacá el snapshot en ese segundo: con zoom la cara sube y el título la puede tapar; bajalo (`y`) o movelo a otro tramo.
7. **Render**: `python motor/armar_e3.py proyectos/<nombre> --workers 2` (agregá `--borrador` para una prueba rápida) → `final_e3.mp4` con la música mezclada.
   - El recorte de la persona para las letras detrás tarda unas 20 veces la duración de cada tramo (2 s ≈ 40 s). Se hace una sola vez por tramo.

## Reglas de calidad
- Los paneles nunca tapan la cara; en vertical el panel va arriba y el presentador abajo.
- Subtítulos cortos (hasta 4 palabras) y en color solo las palabras clave.
- No cargar todo: entre escena y escena, que se vea al presentador solo unos segundos.
- Corregí con `correcciones` los nombres que el transcriptor escribe mal.
- Si una animación queda cortada o fuera de tiempo, ajustá el de/a de esa escena: no toques el resto.

## Correcciones y mejoras
Cambios del alumno → editá `plan_e3.json` y volvé a correr el paso 7. El proyecto en `e3/` también se puede abrir con `npx hyperframes@0.9.61 preview`. Si una escena que pide no existe, proponela con `proponer_mejora` (tipo "estilo").
