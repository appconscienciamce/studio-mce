Lauri, ¿cómo va? Te paso en un solo mensaje el estado de Studio después de la llamada con Santi del 19/12. Separé lo que ya está listo, lo que está listo pero hay que llevar a la app real, y lo que necesitamos de tu lado.

Simulador para ver todo funcionando (datos de ejemplo, no se conecta a nada real):
https://studio-mce.2-25-106-209.sslip.io/simulador/
Arriba está el botón "Mostrar recorrido" con la guía paso a paso. Lo pedido por Santi el 19/12 tiene la marca verde "PEDIDO MCE".

---

**1. Decisiones de Santi (19/12)**
- Primero se usa adentro de MCE, para llegar a 2 publicaciones por día. Después se ofrece a clientes.
- Todo en una sola app dentro de MCE Business: Studio + Anuncios + Landing.
- Todo lo que arma la IA se tiene que poder retocar a mano, como en Canva (doble clic en el texto, colores, tamaño, subrayado).
- Los anuncios se arman por voz o texto (reemplaza lo que habíamos dejado el 18/12 de "solo armador de campañas").

**2. Lo que ya está listo**
- Etapa 0 del repo: subida a la rama `feat/mce-integration`, tag `studio-integration-v0.1.0`, con las pruebas automáticas en verde.
- Simulador completo de cómo se ve y se usa cada parte:
  - Editor de carruseles, historias y reels: doble clic en el texto, 12 colores, tamaño, palabras resaltadas o subrayadas, y editar por audio revisando los cambios antes de aplicarlos.
  - Subtítulos de reels: por palabra o por renglones, fuente, máximo de palabras por renglón y color del resaltado.
  - Creador visual con formatos (carrusel, historias, miniatura de YouTube) y "Crear formato propio" con nombre, portada y brief.
  - Miniaturas de YouTube y "Subir a YouTube" con título, descripción con capítulos y 3 miniaturas para comparar.
  - Clips de un video largo (al estilo de Opus).
  - Anuncios por voz o texto: 1-1-1, retargeting 180 días, lookalike. Todo se crea en pausa y hay un reporte diario.
  - Espía de competidores con "Modelar este".
  - Landing (Santi la autorizó): armar con IA o audio, 4 formatos, edición con doble clic, publicar con cobro y píxel.
  - Pestaña Conexiones: un solo lugar para conectar Meta, YouTube, TikTok, WhatsApp, Telegram y mail.

**3. Listo en el simulador, falta llevarlo a la app real y probarlo ahí**
Para cada uno anoto qué tiene que andar de verdad, así cuando esté instalado lo probamos y lo mejoramos sobre la app real:

| Parte | Qué hay que probar en la app real |
|---|---|
| Editor (carruseles, historias, reels) | Que la IA arme el borrador, que se edite a mano y que exporte bien |
| Subtítulos | Que salgan sincronizados con la voz real y con el estilo elegido |
| Editar con audio | Grabar, transcribir y aplicar solo los cambios que el usuario aprueba |
| Formatos propios | Guardar uno y que la IA lo respete en el siguiente contenido |
| Clips de video largo | Subir una masterclass o un vivo y que salgan clips usables |
| Subir a YouTube | Subida real con título, descripción y miniaturas |
| Publicaciones | Programar y publicar de verdad en Instagram, Facebook y TikTok |
| Anuncios | Que cree la campaña en pausa en la cuenta publicitaria real |
| Reporte diario | Que llegue por WhatsApp o Telegram y que "pausalo" funcione |
| Espía | Poner un @ de Instagram y que traiga sus reels que mejor funcionaron. Solo funciona con cuentas profesionales (empresa o creador) y necesita la app de Meta de MCE con un Instagram profesional conectado |
| Landing | Publicar en un dominio de MCE, con cobro y píxel funcionando |
| Conexiones | Conectar cada cuenta con el botón, sin ver ninguna contraseña |

**4. Lo que necesitamos de tu lado**
1. **¿Qué cuentas tiene ya MCE Business?** Si ya existen, se reutilizan y no creamos nada nuevo:
   - App de Meta verificada (verificación del negocio + revisión de Meta para manejar anuncios de otros negocios)
   - Número de WhatsApp en la API oficial (los mensajes fuera de las 24 h van con plantilla aprobada y Meta los cobra por mensaje)
   - Bot de Telegram (gratis, alternativa para los reportes)
   - Proyecto de Google para YouTube y app de TikTok
2. **ElevenLabs de MCE** para la voz de Santi: abrir la cuenta y compartirme el acceso. La llave tiene que ser de MCE.
3. **Plan por etapas:** en qué etapa entra cada punto de la sección 3, o cuáles quedan para una segunda.
4. **Acceso para instalar** y probar en la app real (o un entorno de prueba), así hacemos las pruebas de la sección 3.
5. **Repo privado:** `appconscienciamce/studio-mce` sigue público, hay que pasarlo a privado.
6. **Adobe Podcast** no tiene API pública. Si no conseguimos acceso, la limpieza de audio la hacemos con una herramienta propia dentro del motor.

**5. Lo que mandamos nosotros**
- Santi va a mandar 4 o 5 formatos base; los cargamos como plantillas.
- Grabación de Santi para clonar su voz, apenas esté la cuenta de ElevenLabs.

Cualquier duda me decís. Abrazo.
