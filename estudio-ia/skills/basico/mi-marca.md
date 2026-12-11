# Mi marca: armar el kit de marca del alumno (5 minutos, una sola vez)

Se usa en TODAS las ediciones (básica, E1, E3, E4) para que cada video salga con su identidad sin repetirla. Se guarda en `EstudioEdicion/mi-marca.json`.

## Cuándo
- Después de su primer video, o cuando lo pida ("quiero mis colores", "poné mi nombre al final").
- Si ya existe, mostrale lo que tiene y preguntale qué quiere cambiar.

## Preguntas (de a una, en criollo, con ejemplos; si no sabe, proponé vos)
1. ¿Cómo querés que aparezca tu nombre al final del video? (ej. "ALEX MORALES")
2. ¿Qué frase de cierre? (ej. "Seguime para más contenido", "Escribime INFO por mensaje")
3. ¿Tenés un color de marca? Si dice "azul", "dorado", "violeta", traducilo a HEX y mostrale 2 o 3 tonos para elegir. Si no tiene, preguntale qué querés que transmita (calma, energía, elegancia, confianza) y proponé uno.
4. ¿Tus subtítulos en blanco o en tu color? (blanco suele leerse mejor)
5. ¿Qué música te representa? (ej. "tranqui con piano", "electrónica con energía", "épica")
6. ¿Qué estilo te gusta más para tus videos? Mostrale la galería si la hay: básica, E1 tarjetas neón, E3 Motion UI o E4 explicador claro (fondo crema).

## Formato
```json
{
  "nombre": "TU NOMBRE",
  "cierre": "Seguime para más contenido",
  "acento": "#D9A441",
  "acento_luz": "#F2C879",
  "acento_oscuro": "#8A5F1E",
  "fondo": "#2A1F14",
  "subtitulos": {"color": "FFFFFF", "borde": "000000"},
  "neon": ["FFC45C", "AA5AFF"],
  "musica": "warm cinematic piano, hopeful, 85 bpm, instrumental",
  "estilo_preferido": "E1",
  "notas": "no le gustan los subtítulos amarillos"
}
```
- `acento_luz` = el acento un 25% más claro; `acento_oscuro` = un 40% más oscuro; `fondo` = el acento casi negro (para E3).
- `notas`: cada corrección de gusto que repite ("menos música", "nada de violeta") va acá, y se respeta en todos sus videos.

## Cómo se usa después
- Básica: `--color` y `--borde` de `subtitulos`, y `--titulo` según su tono.
- E1: `color` y `color2` del plan = `neon`.
- E3: `marca` del plan = acento, acento_luz, acento_oscuro, fondo, nombre y cierre.
  - Si graba contra una **pared clara**: `"fondo_claro": true` (títulos en tarjeta beige con letras marrones, letras grandes con contorno).
  - Tipografías propias: `"tipografia_titulos"` y `"tipografia_texto"` con el nombre exacto de una letra de Google Fonts (ej. "Lora", "Poppins"). Si no las pide, quedan Playfair Display e Inter.
  - Nombre con usuario: `"nombre": "Nombre Apellido | @usuario"` → el @ va en una segunda línea de la placa final.
- E4: `marca` del plan = acento, nombre y cierre (el fondo crema y la tinta quedan por defecto salvo que pida otros).
- Música: la descripción de `musica` es la base del pedido a `generar.py musica`, adaptada a la emoción de cada video.
