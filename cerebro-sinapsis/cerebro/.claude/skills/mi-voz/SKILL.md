---
name: mi-voz
description: Tu voz clonada de SINAPSIS. Clona la voz del dueño a partir de una grabación suya y después convierte cualquier texto en audio con esa voz, sin ElevenLabs y sin pagar por audio. Usar cuando el dueño diga "clonar mi voz", "mi voz", "locutá esto con mi voz", "narrá este guion", "pasalo a audio con mi voz", "voz en off", o necesite narrar un video, una clase o una cuenta sin cara.
---

# mi-voz · tu voz clonada

Motor abierto (OmniVoice) que corre en la compu o en el servidor del dueño. Costo por audio: cero.
Todo vive en `~/mi-voz`. La herramienta es `mi_voz.py`, en esta misma carpeta de la skill.

## Paso 1 · Instalar (una sola vez)
- ¿Dónde? Si la compu tiene menos de 16 GB de memoria, instalalo en el servidor del dueño (ver `conocimiento/04-servidor-propio.md`) y copiá allá `mi_voz.py`. Nunca hagas trabajo pesado en una compu chica: se congela.
- Necesita ffmpeg (`sudo apt install -y ffmpeg` en Ubuntu).
- Correr: `python3 mi_voz.py instalar`. Baja ~3 GB y tarda 10-20 min: avisale al dueño antes.
TERMINADO: dice "LISTO: mi-voz instalado".

## Paso 2 · Clonar la voz (una vez por voz)
1. Pedile al dueño una grabación **con micrófono**, de 2 a 5 minutos, hablando natural como en sus videos (sin música ni ruido).
2. `python3 mi_voz.py clonar --audio <grabacion> --nombre mi-voz`
   La herramienta elige sola el mejor tramo (~12 s), lo transcribe y guarda la voz en `~/mi-voz/voces/`.
3. Probala: `python3 mi_voz.py locutar --texto "Hola, esta es mi voz clonada." --salida prueba.mp3` y que el dueño la escuche.
TERMINADO: el dueño escuchó la prueba y dice que suena a él.
Si no le convence: pedile otra grabación más limpia (micrófono cerca, sin eco) y volvé a clonar.

## Paso 3 · Locutar
- `python3 mi_voz.py locutar --texto "…" --salida <archivo>.mp3`
- `python3 mi_voz.py locutar --archivo guion.txt --salida <archivo>.mp3` (textos largos: los parte solo por frases)
- Opciones: `--velocidad 1.08` (más = más rápido), `--pausa 0.25` (silencio máximo entre frases, en segundos), `--pasos 24` (32 = más calidad, 16 = más rápido).
- Escribí el texto como habla el dueño (mirá `marca/`): su trato (vos/tú), sus palabras.
- Sin placa de video tarda ~2-3 min por frase: decile al dueño cuánto va a tardar antes de una tanda larga.
- Antes de entregar, escuchá o transcribí el audio y compará con el texto: si se comió una palabra, regenerá esa frase.

## Reglas
- Solo con la voz del dueño o de alguien que dio permiso por escrito. Clonar voces ajenas está prohibido (lo dice la licencia del modelo y es delito en muchos países).
- La grabación original y los archivos de `~/mi-voz/voces/` son del dueño: no se suben a ningún lado.
