---
description: Configura las reglas del piloto de anuncios para un producto o servicio (modelo, presupuesto, cuándo pausar, cuándo escalar, techos)
---
Vas a dejar escritas las reglas de anuncios de UN producto o servicio del dueño. Hablale en simple, sin jerga.

1. Leé `conocimiento/pack-anuncios/01-plantilla-de-reglas.md` (los campos y los puntos de partida por modelo)
   y el ejemplo que corresponda: `02-ejemplo-venta-directa.md` o `03-ejemplo-servicio-con-llamada.md`.
2. LO PRIMERO: preguntá qué tiene que LOGRAR este anuncio (vender, conseguir contactos o llamadas,
   conversaciones, visitas, o que lo conozcan). De ahí salen `objetivo` y `objetivo_meta` (tabla del Paso 1).
   Si es visitas o conocer, el modelo es `calentamiento`: no se le piden ventas; se juzga por costo por visita o
   video visto, y avisale que sirve de primer paso para un anuncio de venta después.
   Después preguntá qué tiene que hacer la persona después de ver el anuncio (¿compra en el momento?
   ¿llena un formulario o agenda una llamada? ¿escribe por WhatsApp?). De ahí sale el `modelo` y el `evento`.
   Todo lo demás se pregunta con los puntos de partida de ESE modelo, no de otro.
   Si es aplicacion-llamada o mensajes, preguntá cuántos de cada 10 terminan comprando y cuántos días tarda;
   si no sabe, usá 10 % y 7 días marcados `# a confirmar`, y explicale que se corrige solo anotando ventas
   en `anuncios/ventas.md`.
3. Preguntá el nombre. Si ya existe `anuncios/reglas/<nombre>.md`, mostrale lo que tiene y preguntá
   qué quiere cambiar; no lo reescribas entero.
4. Hacé las preguntas de a un bloque (negocio → dónde entra → cuánto puede costar cada evento → cuándo apagar → cuándo escalar → techos).
   En cada número ofrecé el sugerido entre paréntesis y explicá en una línea por qué, usando el ejemplo.
   Si no sabe algo (ticket promedio, comisiones), usá el sugerido y marcalo con `# a confirmar`.
5. `escalar_solo` siempre queda en `no`. Si pide que el piloto suba presupuesto solo, explicale que la plata
   la aprueba él con un botón y que eso no se cambia.
6. Calculá y mostrale: costo máximo por evento = ticket × (1 − comisiones) × cierre ÷ margen_deseado
   (en venta-directa el cierre es 1), el costo por venta que dispara el freno = ticket × freno_semanal,
   y gasto máximo de prueba por día = presupuesto_conjunto × conjuntos_nuevos_por_dia. Si ese gasto pasa el
   techo diario, avisale y que elija.
7. Guardá en `anuncios/reglas/<nombre>.md` con el bloque ```reglas``` de la plantilla, completo.
   Esa carpeta es del dueño: las actualizaciones de SINAPSIS no la tocan.
8. Cerrá con un resumen de 5 líneas: qué se mide (el evento), cuánto gasta por día en pruebas, cuándo se
   apaga algo, cuándo se le propone escalar, y el techo.
