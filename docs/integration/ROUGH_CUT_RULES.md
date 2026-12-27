# Reglas del corte en bruto (`rough_cut`)

Código: `engine/studio_engine/cut_rules.py` · tests: `engine/tests/test_reel.py` (`test_rough_cut_*`) y `engine/tests/test_gaze.py`.
Entra una `TranscriptV1`, sale una `EdlV1` (`kit/contracts/reel.ts`). Es una función pura: la misma transcripción
con los mismos parámetros da siempre el mismo EDL, byte a byte (`edl.json` con claves ordenadas).

Se portó del corte del editor actual (`legacy/estudio-mce/motor/recepcion.py`) solo lo que se puede decidir con el
texto y los tiempos. Lo que necesita mirar el video (la mirada fuera del guion) queda pendiente (ver al final).

## Unidad de decisión

El EDL decide por **frase** (`phrases` de la transcripción): cada una queda `keep`, `drop` o `review` con un motivo de
`CUT_REASONS`. Cuando una regla solo afectaría una parte de la frase (una retoma adentro, una corrección dicha), la
frase entera va a `review` para que una persona decida. Nunca se corta una frase por la mitad.

Prioridad: `drop` gana a `review` y `review` a `keep`. Una regla posterior más débil no deshace una más fuerte.

## Reglas

Todas comparan el texto normalizado: minúsculas, sin tildes ni puntuación.

| # | Regla | Cuándo | Veredicto | Motivo |
|---|---|---|---|---|
| 1 | Conector abandonado | La frase es una sola palabra de enlace (`que`, `y`, `pero`, `entonces`…) y termina en `...` | `drop` | `retake` |
| 2 | Retoma de frase | Una frase posterior, a menos de 45 s, repite al menos el 60 % de sus palabras en orden y arranca parecido (mismas dos primeras palabras, o similitud ≥ 0,72 desde el inicio, o misma primera palabra y similitud ≥ 0,55). También una frase de hasta 3 palabras que termina en `...`, `-` o `,` y que la siguiente repite al empezar. Una frase corta (< 4 palabras) no reemplaza a una mucho más larga | `drop` la primera toma | `retake` |
| 3 | Retoma a mitad de frase | La toma nueva empieza con tres palabras que están en el medio de esta frase y repite desde ahí al menos el 60 % | `review` | `retake` |
| 4 | Retoma interna | Tres palabras se repiten a menos de 9 palabras de distancia dentro de la frase, sin cierre de puntuación entre las dos | `review` | `retake` |
| 5 | Corrección dicha | `no`, `perdón` o `mejor` seguidos de dos palabras que ya se dijeron justo antes en la misma frase (`no es tu ego, no es tu mente` es estructura y no cuenta) | `review` | `retake` |
| 6 | Charla fuera de cámara | Dos o más preguntas en una frase aislada (≥ 1,2 s de silencio antes y después), o dos o más frases típicas de charla con quien filma (`lo dijiste`, `queda mal`, `otra vez`, `corta`…) | `review` | `off_camera` |
| 7 | Pregunta o respuesta corta aislada | Hasta 4 palabras con signo de pregunta y aislada, o que empieza con `no ya`, `bueno así`, `sí sí` | `review` | `off_camera` |
| 8 | Lo que sigue a la charla | Hasta 6 palabras, a menos de 2,5 s de una frase marcada `off_camera` | `review` | `off_camera` |
| 9 | Murmullo | Hasta 2 palabras y menos de 800 ms, y son muletillas (`eh`, `mm`, `ajá`…) o el transcriptor las reconoció con confianza media < 0,3 en menos de 500 ms | `review` | `mumble` |

| 10 | Mirada fuera del guion | `gazeDetection: true` y el motor con `STUDIO_ENGINE_GAZE_DETECTION=1`. La frase dura 1 s o más, tiene 3 muestras o más (4 por segundo) y en el 60 % o más la persona no mira a cámara o no hay cara | `review` (nunca `drop`) | `gaze_off_script` |

`retakeDetection: false` apaga las reglas 1 a 5. Las de charla y murmullo siguen. La regla 10 corre después de las
otras y solo cambia frases que quedaron `keep`.

**Cómo se decide "mira a cámara"** (MediaPipe Face Landmarker, S-036): el giro de la cabeza no pasa los 25° y las
señales de los ojos no pasan sus topes (de costado 0,40, abajo 0,55, arriba 0,45). La señal "abajo" no cuenta
mientras el ojo está cerrado (parpadeo 0,35 o más). En video apaisado la cara se busca en tres ventanas cuadradas
(centro, izquierda, derecha). Con anteojos de sol las señales de los ojos fallan; por eso la regla manda a revisar
y nunca quita.

## De decisiones a `clips`

1. Solo las frases `keep` aportan clips. Las `review` quedan afuera hasta que alguien las acepta (igual que el editor
   actual). Las `drop`, también.
2. Dentro de una frase, un silencio entre palabras mayor que `silenceMinMs` (450 ms por defecto) la parte en dos
   pedazos.
3. Cada pedazo se abre 120 ms antes de la primera palabra y se cierra 200 ms después de la última, para cortar en
   el silencio y no sobre una sílaba. El margen nunca se mete en la frase vecina: queda a 30 ms de sus palabras.
4. Dos pedazos se juntan si se pisan, o si los separa menos de `silenceMinMs` y en el medio no hay una frase
   quitada.
5. Los clips quedan ordenados y sin solaparse, dentro de `[0, durationMs]`.

`respectExistingEdit: true` (un video que ya viene editado): todo queda `keep` y sale un único clip desde la primera
hasta la última palabra, con los mismos márgenes.

## Pendiente

- Con la bandera de mirada apagada (imagen `runtime`), `gazeDetection: true` sigue avisando con un `log` `warn` y
  corta sin la regla 10.
- Los umbrales salen del editor actual y de sus casos reales; se revisan con el uso.
