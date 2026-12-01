# El piloto de anuncios

Viene incluido en el nivel 4 (Negocio) y también se contrata suelto, sin otros niveles.

Qué hace, en orden:
1. **Configurás las reglas** de cada producto o servicio con `/configurar-anuncios`. Sirve para venta directa
   (compran en el momento), servicios con llamada o formulario, y ventas por mensajes. Quedan en `anuncios/reglas/`.
2. **Creás los creativos** con el editor de SINAPSIS, o subís tus propios videos e imágenes si no tenés el editor.
3. **Botón "Anunciar"**: el piloto los carga en tu campaña de pruebas, un conjunto por creativo, con el
   presupuesto de tus reglas.
4. **Todos los días** mira los números: pausa lo que no trae compras, llamadas o mensajes (si lo permitiste) y te propone escalar lo que vende.
5. **Vos decidís la plata**: subir presupuesto siempre lo aprobás con un botón.

Lo que necesitás conectado: tu página de Facebook, tu Instagram, tu cuenta publicitaria con medio de pago
y el píxel mostrando el evento que medís (una compra, una llamada agendada o un formulario de prueba).

Comandos: `/configurar-anuncios` (las reglas) y `/piloto` (cómo vienen y qué espera tu sí).

Estado de este paquete: ya carga creativos (un conjunto y un anuncio por archivo, con el link marcado para
saber de qué anuncio vino cada venta), revisa, pausa según tus reglas, propone escalar y frena por techo o costo.
La pantalla en el panel y la aprobación con un botón de Telegram llegan en las próximas actualizaciones.
