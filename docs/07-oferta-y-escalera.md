# 07 · Oferta y escalera

No se vende "una app": se vende el **servicio completo**. Videos editados y publicados solos, y después anunciados, en paquetes por nivel.
El eje del mensaje es **"ecosistema digital"** para creadores, marcas personales y emprendedores.

## Escalera vigente

| Nivel | Qué incluye | Precio | Cómo se compra |
|---|---|---|---|
| N1 · Tu editor | Editor sin límite + llamada 1 a 1 + panel con tutoriales + regalos (ganchos y guiones, bot "Comentá PALABRA", voz clonada) | USD 500 | Compra directa, precio visible |
| N2 · Faceless y viralización | + cuentas sin cara + Órbita multicuenta | USD 1.000 | Llamada gratis para ver el caso |
| N3 · Expansión | + más cuentas, estilos por cuenta, servidor propio | USD 2.000 | Llamada |
| N4 · Negocio completo | + ventas, anuncios automatizados (piloto), WhatsApp/agenda, comunidad, apps a medida | USD 4.000 | Llamada |

- En la landing se ven los 4 niveles. Del 2 al 4 no hay precio: se agenda una llamada gratis.
- Después de comprar N1 se agenda la llamada y ahí se da el acceso.
- El editor instalado en el **servidor del cliente** con licencia arranca en USD 3.000 pago único (ver docs/03).
- Órbita y el piloto de anuncios también se pueden vender **sueltos**.

## Landing

`landing/index.html` (corta y visual) y `landing/larga.html`. Precios y WhatsApp están arriba del script en `landing/app.js`.
La estética es negro con holograma dorado, el logo cerebro y Playfair con una palabra en itálica dorada.
**Regla:** el video de ejemplo del hero tiene que ser la edición **más rica** (E1 o E3), nunca la básica, porque el ejemplo es lo que vende el editor.

## Tutoriales

Guiones en `estudio-ia/tutorial/guion*.md` (6 clases: conectar Claude, instalación, tu primer video, tu video terminado, si algo falla, tu propio servidor).
Los generadores `armar_clase*.py` arman un recorrido **animado** de pantalla con cursor, clics, zoom y subtítulos.
Lo que mejor funciona es mostrar la **pantalla real** con zoom y recuadros, no slides.
