# Studio MCE · Qué depende de correr en la compu y cómo lo llevamos a la web

Lauri, va el relevamiento que pediste. Revisamos el código actual pieza por pieza. Para cada una van tres cosas: qué hace hoy, por qué depende de la compu y qué alternativa web proponemos.

## Resumen

| Funcionalidad | ¿Depende de la compu? | Alternativa web | Etapa |
|---|---|---|---|
| Transcripción con CapCut ("rápida" y "calidad") | Sí: robot que maneja CapCut en Windows | Transcripción en el motor (servidor), ya existe | V1 sin CapCut |
| Segunda transcripción para mejorar la precisión | Sí (hoy la hace CapCut) | Segundo transcriptor por el puerto de transcripción | V2 |
| Proyecto editable para CapCut | No necesariamente | El servidor arma el proyecto y se descarga | V2, a validar |
| Instalador, licencias y versión local | Sí | No hace falta en la web | Se descarta |
| Descargador por link (app de Fran) | Hoy sí | Posible en servidor, con condiciones | V2, decisión de MCE |
| Mejora de audio | No | Limpieza en el motor | P2 (ya en el plan) |

## Detalle

**1. Transcripción con CapCut**
- **Hoy:** un robot abre CapCut en Windows, arma un borrador con el video y toca "Subtítulos > Generar". Después cierra CapCut y guarda las palabras con sus tiempos. Necesita CapCut instalado, Windows y la pantalla libre: usa pyautogui, pywinauto y reconocimiento de imagen, y la persona no puede tocar la compu durante ~1 min. Código: `legacy/estudio-mce/transcripcion.py` y `legacy/editor-app/capcut/`.
- **Para qué estaba:** como segunda transcripción. En el modo "calidad", donde WhisperX y CapCut no coinciden, la IA elige la palabra correcta.
- **En la web:** no es viable. Un servidor no tiene pantalla ni CapCut, y automatizar la interfaz de CapCut es frágil y no está soportado por CapCut. La transcripción principal (WhisperX) ya corre en el motor sin CapCut. Con eso alcanza para V1.
- **V2:** si se quiere el modo "calidad", se reemplaza CapCut por un segundo transcriptor detrás del puerto de transcripción. Lo elige MCE, como cualquier proveedor autorizado. La lógica de comparar las dos transcripciones y resolver las diferencias ya existe y se puede portar.

**2. Proyecto editable para CapCut**
- **Idea:** que el reel terminado se pueda descargar como proyecto de CapCut, con cortes, subtítulos y música en capas, para retocarlo a mano en la compu de cada uno, sea Mac o Windows.
- **En la web:** el armado del proyecto es generar archivos (JSON + media), así que puede correr en el motor y entregarse como ZIP. No necesita CapCut en el servidor.
- **Riesgos a validar antes de prometerlo:**
  - El formato de proyecto de CapCut no está documentado y cambia entre versiones.
  - Hay que probar que abra bien en Mac y en Windows con la versión actual de CapCut.
  - Hay que probar cómo se ubican los videos al importar el proyecto.
- **Propuesta:** V2, con una prueba técnica corta primero.

**3. Instalador, licencias y versión local** (`legacy/editor-app/local`, `licencias`, `paquete`): servían para instalar el editor en la compu del cliente. En el módulo web no hacen falta. Se descartan.

**4. Descargador por link** (video, música o transcripción, la app de Fran)
- **Hoy:** corre en la compu.
- **En la web:** se podría correr en el motor, pero con dos condiciones:
  - Las plataformas suelen bloquear las descargas desde servidores.
  - Bajar contenido de YouTube, Instagram o TikTok va contra sus condiciones de uso y puede tener derechos de autor. Por eso conviene limitarlo a contenido propio o con permiso.
- **Propuesta:** V2, si MCE lo aprueba.

**5. Mejora de audio**
- La limpieza actual (DeepFilterNet) ya corre en servidor y está en el plan como P2.
- Adobe Podcast (Enhance Speech), que usamos a mano, no tiene API pública. No se puede integrar automático.

## Cómo seguimos
- Seguimos el plan por etapas (E1 carrusel manual), reutilizando el código actual: renderer, motor y lógica de corte, sin rehacer desde cero.
- CapCut no entra en V1. Lo que aporta (mejor transcripción y edición manual) queda cubierto en V2 por las dos alternativas de arriba.
- **Necesitamos que MCE decida:**
  1. Si en V2 quieren el segundo transcriptor y cuál.
  2. Si el proyecto para CapCut entra en V2.
  3. Si el descargador por link entra y con qué límites.
