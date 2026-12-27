# Estimación: lo del editor actual como trabajos nuevos del motor

Pedido de MCE (2026-12-23): estimar cuánto lleva pasar al motor, como trabajos nuevos, seis funciones del editor
actual. E1, E2, E3 y E5 ya los hizo MCE y no entran acá.

## Cómo leer la tabla

- **Días**: días de desarrollo nuestros, con tests y documentación, sobre el motor 0.3.0. Es un rango, no una
  promesa.
- **Motor** es lo determinista: media, cortes y render. Lo que necesita IA (elegir momentos, escribir títulos,
  interpretar un pedido) **no va al motor**: el motor no llama a proveedores de IA (AGENTS). Esa parte la hace el
  módulo con los agentes de MCE y le pasa al motor parámetros estructurados.
- Cada kind nuevo necesita su lugar en el contrato (`JobKind`, parámetros, salidas). El kit es de MCE y es solo
  lectura para nosotros: proponemos el cambio como un parche y MCE lo suma. Sin eso el kind no se puede llamar.
- Todo corre igual en contenedor (amd64 y arm64) y en modo local, con los mismos modelos fijados.

## Tabla

| # | Función | Qué hace hoy el editor | Qué entra al motor | Qué queda fuera del motor | Días | Riesgo |
|---|---|---|---|---|---|---|
| 1 | Mejoras de audio | Quita ruido (DeepFilterNet), ecualiza, comprime y normaliza a −14 LUFS | Kind `enhance_audio`: reducción de ruido, ecualización de voz, compresor y `loudnorm` con destino configurable (hoy el motor usa −16). Opción sin modelo: filtros de ffmpeg (`afftdn`/`arnndn`). Opción con modelo: DeepFilterNet fijado como `whisper` | — | 2 a 3 | Bajo. Con DeepFilterNet hay que revisar su licencia (el código declara MIT o Apache-2.0) y medirlo en ARM |
| 2 | Estilo Charla | Video horizontal largo en formato charla: ventana 4:3, título y llamada a la acción fijos todo el video, palabra destacada en mayúsculas, degradado, compresor y −14 LUFS | Estilo nuevo `talk` de `render_reel` sobre lo que ya existe (subtítulos, fuentes, música) | — | 3 a 4 | Medio: es un estilo nuevo en `REEL_STYLES` del kit |
| 3 | Clips de videos largos | Transcribe, elige momentos con IA, sigue la cara y pasa a vertical (o fondo desenfocado) | Kind `render_clips`: varios clips de un video largo en una sola corrida, reencuadre vertical que sigue la cara (MediaPipe, el mismo modelo de la mirada, con suavizado) y fondo desenfocado si no hay cara. Reusa `transcribe_local` y los estilos | Elegir los momentos (agente del módulo) | 5 a 7 | Medio: el seguimiento de cara en video largo pide medir tiempos en 4 vCPU y ARM |
| 4 | Paquete de YouTube | Títulos, descripción, capítulos y miniatura | Kind `youtube_thumbnail`: miniatura 1280x720 con texto y foto del video (extiende `thumbnail`). Los capítulos salen de la transcripción con sus tiempos | Títulos, descripción y nombres de capítulos (agente) | 1 a 2 | Bajo |
| 5 | Pedir cambios | La persona pide un cambio por texto o nota de voz; la IA rehace el plan | Nada nuevo: el motor ya vuelve a renderizar desde parámetros. La nota de voz se transcribe con `transcribe_local` | Interpretar el pedido y armar los parámetros nuevos (agente) | 0,5 | Bajo |
| 6 | CapCut | Usa la aplicación CapCut de la persona, manejando su ventana, para sacar subtítulos | **No recomendado**. Depende de la app de escritorio, no corre en un servidor y no tiene un formato de proyecto documentado. Alternativa: kind `export_project` que entrega el corte como FCPXML/EDL para editores que lo importan (DaVinci Resolve, Premiere, Final Cut). Si CapCut lo importa, a confirmar | — | 2 (la alternativa) | Alto si se intenta CapCut directo |

**Total del motor**: entre 13,5 y 18,5 días (sin CapCut directo).

## Orden sugerido

1. Mejoras de audio (rápido y le sirve a todo lo demás).
2. Clips de videos largos (el de más valor; usa el modelo de caras que ya está fijado).
3. Estilo Charla.
4. Paquete de YouTube y Pedir cambios.
5. Exportar proyecto, si MCE lo quiere.

Cada uno va en su rama, con su versión del motor y su PR, como E4.
