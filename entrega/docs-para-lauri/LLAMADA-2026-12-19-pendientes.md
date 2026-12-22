# Llamada con Santiago Gómez (Consciencia MCE): 19/12/2026

Fuente: grabación de Fathom, "Reunión de Zoom de Santiago Gomez", 53 min (resumen y tareas de Fathom).

## Lo que se decidió

1. **Primero para uso interno de MCE.** La app se usa primero dentro de Consciencia MCE, para llegar a **2 publicaciones por día**. Se ofrece a los clientes recién cuando resuelva problemas reales.
2. **Todo en una sola app.** Studio, Anuncios y Landing van juntos.
3. **La edición manual es obligatoria.** Todo lo que arma la IA se tiene que poder retocar a mano, como en Canva: texto, color, subrayado y tamaño. Santi preguntó si podía hacer doble clic en el texto y cambiarlo ahí mismo.
4. **Integraciones:**
   - CapCut, para editar video;
   - Adobe Podcast, para limpiar el audio;
   - **Opus**, para sacar clips cortos de videos largos.
5. **Anuncios con IA:** un módulo que arme campañas completas pidiéndolas por voz o texto: estructura 1-1-1, lookalikes, retargeting (por ejemplo, quien vio tu contenido en los últimos 180 días) y un bot con reporte diario. La idea es que no haga falta un trafficker.
6. **Voz clonada de Santi** con ElevenLabs (USD 20/mes), para los tutoriales dentro de la app.

## Tareas

### De Alex (nosotros)

| # | Tarea | Estado en el simulador |
|---|---|---|
| 1 | Edición manual de lo que arma la IA: texto, color, subrayado, tamaño | Hecho v31. **Falta:** editar haciendo doble clic sobre la placa, como en Canva |
| 2 | Elegir carruseles por plantillas visuales, no por un menú desplegable | Hecho v35 |
| 3 | Subtítulos: fuente, tamaño, máximo 3 palabras por renglón, subrayado y color | Hecho en parte v33-34 (palabras, renglones, tamaño, color). **Falta:** elegir la fuente, el límite de "máx. 3 palabras por renglón" y el subrayado en los subtítulos |
| 4 | **Crear un formato propio**: nombre, portada y una descripción detallada, y que quede guardado | **Falta** |
| 5 | **Subir a YouTube** con título y descripción sugeridos por la IA, y 2 o 3 opciones de miniatura | Hechas las miniaturas v29. **Falta:** el paso de subida con título y descripción |
| 6 | Panel para armar landings dentro de Studio | Está la pestaña Landing (PROPUESTA). Revisar que alcance |
| 7 | Probar **Opus** para clips de videos largos y contarle a Santi cómo anduvo | **Falta** (prueba real + pantalla en el simulador) |
| 8 | Integrar CapCut y Adobe Podcast | En el simulador como PROPUESTA. Adobe Podcast **no tiene API pública** (ver CAPCUT-Y-LO-LOCAL) |
| 9 | Prototipo de anuncios por voz o texto: 1-1-1, lookalikes, retargeting y bot de reporte diario | En el simulador solo está "Armar campaña". **Falta** el módulo nuevo |
| 10 | Cargar 4 o 5 formatos de base cuando Santi los mande | Espera a Santi |
| 11 | Espía de competidores: analizar el contenido de otro y ver qué funcionó | **Falta**. Se habló, pero sin un responsable asignado |

### De MCE

- **Santi:** grabar 2 o 3 minutos de voz para el clon; mandar los formatos que más le gustan y las ideas de funciones; mandar los links de Fathom y otras referencias.
- **Lauri / MCE:** abrir la cuenta de ElevenLabs de Consciencia MCE y compartir el acceso con Alex.

## Cosas para hablar con Lauri

- **Cambió el alcance:** en el plan de Lauri, los anuncios, las landings y Opus quedaban afuera. En esta llamada Santi los pidió. Hay que avisarle a Lauri y que lo sume al plan.
- **El 18/12 Alex había decidido** que de anuncios se armaba solo la campaña, sin gestión. En esta llamada se pidió el módulo completo con reporte diario. **Vale lo de esta llamada**, salvo que Alex diga otra cosa.
- **ElevenLabs:** la cuenta y la llave son de MCE, no de Alex (regla del plan: la IA entra solo por el puerto del producto).
- **Adobe Podcast no tiene API pública:** si no se encuentra una forma, la limpieza de audio va con una herramienta propia dentro del motor.

## Estado al cierre del 19/12 (simulador v41)

Hecho en el simulador (https://studio-mce.2-25-106-209.sslip.io/simulador/):
- [x] 1. Doble clic en la placa para escribir ahí mismo (carruseles, historias, miniaturas).
- [x] 2. Plantillas visuales al crear (carrusel, historias, miniatura).
- [x] 3. Subtítulos: fuente, máximo de palabras por renglón (3 recomendado), resaltado con color, subrayado o fondo, 12 colores.
- [x] 4. "Crear formato propio" y "Guardar como formato": nombre, portada y brief; aparece como "Tuyo".
- [x] 5. Subir a YouTube: título con sugerencias, descripción con capítulos, 3 miniaturas para Probar y comparar, programar.
- [x] 6. Landing (autorizada por Santi): armar con IA o audio, 4 formatos (Impacto MCE nuevo), secciones, doble clic, color, publicar con cobro y píxel.
- [x] 7. Clips de un video largo, al estilo de Opus (Nuevo proyecto → Clips).
- [x] 9. Anuncios por voz o texto (1-1-1, retargeting 180 días, lookalike, pausar caros), todo en pausa, reporte diario por WhatsApp.
- [x] 11. Espía de competidores con "Modelar este".
- Las funciones nuevas llevan la marca "PEDIDO MCE" (verde) y entraron al recorrido guiado.

Sigue pendiente:
- [ ] Probar Opus de verdad: hace falta que Alex entre con su cuenta (o una de MCE). Claude no crea cuentas.
- [ ] Cargar los 4 o 5 formatos de Santi cuando los mande.
- [ ] Voz de Santi: espera su grabación y la cuenta de ElevenLabs de MCE.
- [ ] Mandarle a Lauri MENSAJE-LAURI-cambios-19-12.md (lo manda Alex).

## Conexiones: qué hace falta para que funcionen de verdad (para Lauri)

En el simulador ya existe la pestaña "Conexiones", un solo lugar con el paso a paso de cada una. Para que anden en la app real:

| Conexión | Qué hace el usuario | Qué tiene que tener MCE | Fuente |
|---|---|---|---|
| Meta (FB, IG, cuenta publicitaria, píxel) | "Continuar con Facebook", elige negocio, página, IG, cuenta publicitaria y píxel | App de Meta con Facebook Login for Business, **verificación del negocio** y **App Review** para acceso completo (antes "Advanced Access") a `ads_management` y a los permisos de publicación | Doc oficial: developers.facebook.com/documentation/facebook-login/facebook-login-for-business y /docs/permissions |
| YouTube | "Continuar con Google", elige el canal | Proyecto de Google Cloud con YouTube Data API y la pantalla de permisos verificada | De memoria: confirmar con Lauri |
| TikTok | "Continuar con TikTok" | App de TikTok con permiso de publicación; TikTok revisa la app | De memoria: confirmar |
| WhatsApp (reportes) | Pone su número y responde "SÍ" | Número de WhatsApp de MCE Business en la WhatsApp Business Platform. Fuera de la ventana de 24 h solo se pueden mandar **plantillas aprobadas**, que se **cobran por mensaje** (desde el 1/7/2025, según el país). Responder "pausalo" necesita recibir mensajes (webhook) | Doc oficial: developers.facebook.com/documentation/business-messaging/whatsapp/templates/overview y /pricing |
| Telegram (reportes) | Abre el bot de MCE y toca "Iniciar" | Un bot creado con BotFather. Gratis. El bot no puede escribir primero: el usuario tiene que tocar Iniciar | Doc oficial: core.telegram.org/bots |
| Mail | Confirma el mail | El envío de mails que ya use Business | — |

Pregunta para Lauri: ¿MCE Business ya tiene un número de WhatsApp en la API oficial y una app de Meta verificada? Si es así, Studio usa esas mismas conexiones y no hay que crear nada nuevo.
