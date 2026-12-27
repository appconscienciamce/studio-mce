# 02 · Motor de edición y formatos

## El flujo de un video

1. **Subir el crudo** a la app o, en Claude Code, arrastrarlo a la carpeta y escribir "editalo".
2. **Recepción** (`motor-edicion/recepcion.py`): transcribe con WhisperX, encuentra retomas, silencios, charla fuera de cámara,
   murmullos y momentos en que mira el guion.
3. **Corte en bruto** (`corte_bruto.py`): arma el video limpio. **La persona lo revisa antes de seguir**: ve la transcripción con lo
   que se sacó tachado y puede tildar o destildar frases.
4. **Terminar** con un estilo: subtítulos, imágenes, música y placa final. Desde la app se puede "Probar otro estilo"
   reusando el mismo corte.
5. Descarga del MP4, o "Mandar a Órbita".

El entregable es siempre **el MP4 final listo para subir**. Nada de timeline editable. El creador solo graba y opina con palabras
("más ritmo", "sacá esto").

## Formatos (catálogo)

| Código | Nombre | Qué se ve | IA |
|---|---|---|---|
| Básica | Corte limpio | Corte + subtítulos lindos + música | No (USD 0) |
| E1 | Tarjetas de luz | Imágenes chicas con borde neón flotando arriba de la cabeza o donde la persona señala; subtítulos "Presentador" | Sí |
| E2 | Ilustración de puntos | Imágenes a pantalla completa en *stippling* blanco y negro, con barrido al entrar | Sí |
| E3 | Paneles de app | La persona se achica a una tarjeta y arriba aparecen paneles de interfaz animados (HyperFrames) | Sí |
| E4 | Explicador en celular | Fondo crema, la persona adentro de un celular, terminal, antes/después, chips y grilla | No |
| E5 | Cine con frase fija | Ventana 4:3 con franjas negras y una frase gancho fija arriba; subtítulos de 1-2 palabras | No |
| E6 | Palabra amarilla | (Descartado, pero queda el código) | — |
| E7 | Lista de etapas | Etapas con imágenes IA oscuras y serifa (receta, sin script) | — |
| E8 | Charla limpia | Charla a cámara con subtítulos cuidados, sin efectos | No |

En la app (`editor-app/formatos_ia.py`) se agrupan como: `basico · basico-fotos · neon · puntos · paneles · explicador · cine · cine-fotos`.
Los estilos con IA usan un **planificador** (Claude, vía ApiMart) que lee la transcripción y arma el plan, y después generan las imágenes en paralelo.

Cada estilo vive en `motor-edicion/estilos/<código-nombre>/` con su README (receta), un plan de ejemplo y los prompts de imagen.
**Cada corrección del dueño se vuelve una regla en el README del estilo.**

## Reglas que costaron caro (léanlas antes de tocar el motor)

**Corte**
- WhisperX con `chunk_size=6`: transcribir en pedazos de 6 s para que dos retomas seguidas no se fusionen.
- Cortar en el **silencio real del audio**, no en el fin que da el transcriptor. La voz sigue hasta 3 s después, sobre todo tras una pausa para leer el guion.
- Se considera habla lo que supera −36 dB. Fin de frase = 0,45 s sin habla. Máximo 0,2 s sin voz en cada unión.
- Si una retoma quedó abandonada ("…"), quedarse con la retoma completa.
- **Segunda escucha** tramo por tramo (faster-whisper en audio corto): encuentra retomas que el transcriptor no escribió.
- **Control automático** que vuelve a transcribir y **frena** si hay frase repetida, palabra cortada o la misma palabra a los dos lados de un corte.
- **Nunca dejar una frase armada con pedacitos** (varios cortes en 3-4 s). En ese caso, usar la toma entera aunque tenga una pausa.

**Mirada al guion** (MediaPipe FaceLandmarker, `eyeLookDown` + parpadeo)
- Si mira el guion **sin hablar**, se corta imagen y audio.
- Si mira el guion **mientras habla**, no se corta: se anota en `coberturas.json` y se **tapa** con un panel o una imagen en el estilo.
- **Nunca congelar la imagen**: se nota.

**Gestos**: si la persona apunta con el dedo y dice "esta", "acá" o "esto", la imagen va **donde apunta**, sin tapar la cara.

**Audio**: limpieza con DeepFilterNet (`deep-filter -D`, wav mono 48k) + EQ suave. Los filtros fuertes de ffmpeg (RNNoise, compuerta) suenan a robot.
Cadena de respaldo sin IA:
`highpass=f=80,afftdn=nr=10:nf=-32:tn=1,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11`

**Música**: es lo más importante. Tiene que acompañar la emoción del guion: sube, calla o cambia con la narrativa, con *ducking* bajo la voz.
`mezclar_*.sh` lo resuelve. La base va a ~0,34: si queda más baja, "no acompaña".

**Técnico**
- No cortar muchos tramos desde una sola entrada en un filtergraph (16 GB y se cae por memoria): cortar tramo por tramo y concatenar.
- Con libass, medir el texto con `size/(ascent+descent)`, no con el *em* de PIL.
- Nunito en Linux puede llamarse "Nunito ExtraLight Black" (fullname) para libass.
- Los nombres propios que Whisper escribe en minúscula hay que corregirlos (`correcciones` en el plan).

**Estética**: subtítulos y títulos cuidados en **todos** los formatos, incluida la Básica: tipografía moderna, animación de entrada,
palabra clave en color de marca, sombra suave y nada de borde negro grueso. En las demos se muestra primero el formato más rico.

## Modelos y dependencias (bajar de sus fuentes oficiales)

- WhisperX / faster-whisper (modelos de Hugging Face), torch CPU.
- MediaPipe `face_landmarker.task`.
- DeepFilterNet (binario `deep-filter`).
- HyperFrames (npm, Apache 2.0) + Chrome headless + Node 22.
- Fuentes con licencia OFL: Anton, Inter y Nunito (vienen en `estudio-ia/paquete/fuentes/` con su licencia).
- Imágenes y planificador: ApiMart (`motor-edicion/apoyo/apimart.py`, `gen_img.py`). La llave va en `~/.estudio-edicion/apimart.txt` o en `.env`.

## Tiempos de referencia (VPS de 4 núcleos)

Crudo de 71 s → recepción ~200 s + corte ~100 s + terminar ~55 s = **~6 min** en Básica. E1 con imágenes: ~3-4 min de render por 50 s de video.
