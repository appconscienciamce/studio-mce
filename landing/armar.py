"""Arma corta.html y larga.html de la landing v4 de SINAPSIS desde las mismas piezas.
Uso: python armar.py   (deja corta.html, larga.html e index.html = corta)"""
import pathlib
AQUI = pathlib.Path(__file__).parent

HEAD = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SINAPSIS · Grabás una vez. Tu marca aparece en todas partes.</title>
<meta name="description" content="Tu propio editor de video, sin límite, y un ecosistema que publica solo en todas las ramas de tu marca.">
<meta property="og:title" content="SINAPSIS · Tu ecosistema digital">
<meta property="og:description" content="Grabás una vez. Se edita, se publica y se multiplica en todas tus cuentas.">
<meta property="og:image" content="muestras/paneles.jpg">
<link rel="icon" href="logo.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,700&family=Hanken+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="estilo.css">
</head>
<body data-version="{version}">
<canvas id="fondo" aria-hidden="true"></canvas>
<header class="barra"><div class="cont">
  <a class="marca" href="#"><img src="logo.svg" alt="">Sinapsis</a>
  <a class="boton boton-oro" href="#niveles">Ver los 4 niveles</a>
</div></header>
<main>
"""

HERO = """<section class="hero"><div class="cont">
  <div>
    <h1>Grabás una vez. <span class="linea2">Tu marca aparece en todas partes.</span></h1>
    <p class="bajada">Tu propio editor de video, sin límite de videos. Lo que grabás sale cortado, subtitulado y publicado solo, en cada rama de tu marca.</p>
    <div class="acciones">
      <a class="boton boton-oro" href="#editor" data-quiero="editor">Quiero mi editor</a>
      <a class="boton boton-linea" href="#niveles">Ver los 4 niveles</a>
    </div>
    <p class="nota">Para creadores, marcas personales y emprendedores de cualquier país.</p>
  </div>
  <div class="red" aria-label="Un video que se publica en tres cuentas de la misma marca">
    <svg aria-hidden="true"><defs><linearGradient id="brillo" x1="0" x2="1"><stop offset="0" stop-color="#F0C873" stop-opacity="0"/><stop offset=".6" stop-color="#F8E2A6"/><stop offset="1" stop-color="#F0C873"/></linearGradient></defs></svg>
    <p class="etiqueta-cel">Tu video de hoy, ya editado</p>
    <div class="cel cel-centro"><video src="muestras/paneles.mp4" poster="muestras/paneles.jpg" autoplay muted loop playsinline></video></div>
    <div class="cuenta c1"><div class="mini"><img src="muestras/neon.jpg" alt=""></div><div><b>@tumarca.consciente</b><span>publicado a las 9:00</span></div></div>
    <div class="cuenta c2"><div class="mini"><img src="muestras/explicador.jpg" alt=""></div><div><b>@tumarca.negocios</b><span>publicado a las 13:00</span></div></div>
    <div class="cuenta c3"><div class="mini"><img src="muestras/puntos.jpg" alt=""></div><div><b>@tumarca.sincara</b><span>programado para las 19:00</span></div></div>
  </div>
</div></section>
"""

EDITOR = """<section class="sec" id="editor"><div class="cont editor">
  <div class="visor">
    <div class="cel"><video src="muestras/paneles.mp4" poster="muestras/paneles.jpg" muted loop playsinline preload="metadata"></video></div>
    <div class="formatos" role="group" aria-label="Elegí un estilo para verlo">
      <button aria-pressed="true" data-f="paneles" data-d="Tu cámara entra en un marco y aparecen paneles, tarjetas en 3D y títulos animados.">Paneles</button>
      <button aria-pressed="false" data-f="neon" data-d="Imágenes con borde de neón que aparecen sobre tu cabeza cuando las nombrás.">Tarjetas de luz</button>
      <button aria-pressed="false" data-f="puntos" data-d="Ilustraciones místicas a pantalla completa, justo en la palabra.">Ilustración</button>
      <button aria-pressed="false" data-f="explicador" data-d="Fondo claro, vos dentro de un celular y escenas que se arman mientras explicás.">Explicador</button>
      <button aria-pressed="false" data-f="basico-fotos" data-d="Fotos a pantalla completa, subtítulos de reel y título dorado.">Básico con fotos</button>
      <button aria-pressed="false" data-f="basico" data-d="Subtítulos de reel y título dorado. El de todos los días.">Básico</button>
      <button aria-pressed="false" data-f="cine" data-d="Ventana de cine con tu frase fija arriba.">Cine</button>
      <button aria-pressed="false" data-f="cine-fotos" data-d="La ventana de cine con imágenes que entran cuando las nombrás.">Cine con imágenes</button>
    </div>
    <p class="que-es">Tu cámara entra en un marco y aparecen paneles, tarjetas en 3D y títulos animados.</p>
    <p class="a-medida">Y si querés, diseñamos <b>tu propio estilo</b>: tu letra, tus colores, tus efectos. A tu medida.</p>
  </div>
  <div class="oferta">
    <h3>Tu editor, <span class="it oro">para siempre</span></h3>
    <p class="sub">Dejás de pagarle a un editor por cada video. Tocá un estilo y mirá cómo queda.</p>
    <ul class="incluye">
      <li>Tu editor con tu marca, sin límite de videos</li>
      <li>Revisás el corte antes de que salga</li>
      <li>Una llamada 1 a 1 para dejarlo andando y sacarte las dudas</li>
      <li>Acceso al panel SINAPSIS con los tutoriales</li>
      <li>Estilos listos y, si querés, uno diseñado a tu medida</li>
    </ul>
    <div class="regalos"><p>Y de regalo</p><ul>
      <li>🎁 <span>Banco de ganchos y guiones <small>de tu nicho, listos para grabar</small></span></li>
      <li>🎁 <span>Bot “Comentá PALABRA” <small>responde y manda tu link por mensaje</small></span></li>
      <li>🎁 <span>Tu voz clonada <small>para narrar sin grabarte</small></span></li>
    </ul></div>
    <div class="precio"><b data-precio></b><span>pago único</span></div>
    <a class="boton boton-oro" href="#empezar" data-quiero="editor">Quiero mi editor</a>
    <p class="chico">Después de comprar agendás tu llamada y te damos el acceso. Garantía de funcionamiento de 14 días.</p>
  </div>
</div></section>
"""

NIVELES = """<section class="sec sec-sutil" id="niveles"><div class="cont">
  <h2>Cuatro niveles. <span class="it oro">Empezás por el primero.</span></h2>
  <p class="bajada">Cada nivel incluye el anterior. Desde el nivel 2 agendás una llamada gratis y vemos juntos qué conviene instalarte.</p>
  <div class="niveles">
    <article class="nivel primero"><span class="num">1</span><h3>Tu editor</h3><p class="para">Editá todo lo que grabes.</p>
      <ul><li>Editor con tu marca y tu estilo, sin límite</li><li>Llamada 1 a 1 de puesta en marcha</li><li>Panel con tutoriales</li><li>Regalos: ganchos y guiones, bot y voz clonada</li></ul>
      <div class="pie"><b data-precio></b><a class="boton boton-oro" href="#empezar" data-quiero="editor">Quiero mi editor</a></div></article>
    <article class="nivel"><span class="num">2</span><h3>Faceless y viralización</h3><p class="para">Crecé con cuentas que no necesitan tu cara.</p>
      <ul><li>Edición faceless: reels sin mostrar el rostro</li><li>Cuentas temáticas que viralizan sin que aparezcas</li><li>Contenido que combina tu cara con faceless</li><li>Órbita: todas tus cuentas publicando solas</li></ul>
      <div class="pie"><small>Llamada gratis para ver tu caso</small><a class="boton boton-linea" href="#empezar" data-quiero="llamada">Agendar llamada</a></div></article>
    <article class="nivel"><span class="num">3</span><h3>Expansión</h3><p class="para">Cada rama con su voz y sus ideas.</p>
      <ul><li>Hasta 5 cuentas, cada una con su estilo</li><li>Tu cerebro de marca: una voz por rama</li><li>Fábrica de ideas de cada nicho</li><li>Sesión 1 a 1 por rama</li></ul>
      <div class="pie"><small>Llamada gratis para ver tu caso</small><a class="boton boton-linea" href="#empezar" data-quiero="llamada">Agendar llamada</a></div></article>
    <article class="nivel"><span class="num">4</span><h3>Negocio completo</h3><p class="para">Contenido, ventas y anuncios juntos.</p>
      <ul><li>Ventas: producto, landing, tienda y post-compra</li><li>O anuncios: creativos, campañas y píxel listo</li><li>30 días de acompañamiento</li></ul>
      <div class="pie"><small>Llamada gratis para ver tu caso</small><a class="boton boton-linea" href="#empezar" data-quiero="llamada">Agendar llamada</a></div></article>
  </div>
  <p class="flecha-niveles"><span>Empezás acá</span><span>Llegás hasta acá</span></p>
</div></section>
"""

LARGA_PROBLEMA = """<section class="sec"><div class="cont">
  <h2>Grabar te lleva diez minutos. <span class="it oro">Publicar, la semana.</span></h2>
  <p class="bajada">El problema no es tu contenido. Es todo lo que pasa entre la cámara y el celular.</p>
  <div class="antes-despues">
    <div class="columna antes"><h3>Hoy</h3><ul>
      <li>Videos grabados que nunca salieron</li><li>Horas cortando retomas y poniendo subtítulos</li>
      <li>Un editor que cobra por video, tarda o deja de contestar</li><li>Una sola cuenta y publicás cuando te acordás</li></ul></div>
    <div class="columna despues"><h3>Con tu ecosistema</h3><ul>
      <li>Grabás en tandas, desde el celular</li><li>Tu editor corta y subtitula: vos aprobás</li>
      <li>Editás todo lo que quieras, sin pagar por video</li><li>Varias cuentas publicando solas, todos los días</li></ul></div>
  </div>
</div></section>
<section class="sec sec-sutil"><div class="cont">
  <h2>Así funciona</h2>
  <div class="pasos">
    <div class="paso"><b>Grabás</b><p>Desde el celular, como te salga: con retomas, pausas y “eh”. Es la única parte tuya.</p></div>
    <div class="paso"><b>Se edita</b><p>Tu editor corta las retomas y los silencios, te muestra el corte, aprobás y sale con el formato que elegiste.</p></div>
    <div class="paso"><b>Se publica</b><p>Órbita lo sube a Instagram y Facebook, en cada rama de tu marca y en tus horarios.</p></div>
  </div>
</div></section>
"""

LARGA_RAMAS = """<section class="sec"><div class="cont dos-col">
  <div class="ramas" aria-hidden="true">
    <div class="aro"></div><div class="aro chico"></div><div class="yo">Vos</div>
    <div class="r" style="left:50%;top:6%"><b>Consciente</b>espiritualidad</div>
    <div class="r" style="left:94%;top:50%"><b>Negocios</b>marketing</div>
    <div class="r" style="left:50%;top:94%"><b>Viajes</b>estilo de vida</div>
    <div class="r" style="left:6%;top:50%"><b>Sin cara</b>con tu voz</div>
  </div>
  <div>
    <h2>Una marca, <span class="it oro">muchas ramas</span></h2>
    <p class="bajada">En vez de apostar todo a una cuenta, abrís tu marca en varias: cada una con su tema y su público. Como tu editor no tiene límite, producir para todas ya no cuesta un editor por cuenta. Órbita las publica solas y te muestra qué funcionó en cada una.</p>
  </div>
</div></section>
<section class="sec sec-sutil"><div class="cont">
  <h2>Crecé <span class="it oro">sin mostrar la cara</span></h2>
  <p class="bajada">El nivel 2 abre cuentas que viralizan sin que aparezcas, y combina tu cara con contenido faceless en tu cuenta principal.</p>
  <div class="faceless">
    <div><h3>Reels sin rostro</h3><p>Documentales, diagramas que se dibujan con la voz, listas de etapas. Narrados con tu voz clonada.</p></div>
    <div><h3>Cuentas temáticas</h3><p>Ramas de tu marca que crecen solas en su nicho y llevan gente a tu cuenta principal.</p></div>
    <div><h3>Cara + faceless</h3><p>Tu video a cámara con escenas e imágenes que lo hacen más dinámico.</p></div>
  </div>
</div></section>
<section class="sec"><div class="cont">
  <div class="prueba">
    <h2>Lo usamos primero nosotros</h2>
    <p class="bajada">Antes de ofrecerlo, lo armamos para nuestras propias cuentas: el editor, las cuentas sin cara y la publicación automática corren todos los días en nuestro negocio.</p>
    <div class="datos"><div><b>100</b><span>reels sin cara hechos para una sola cuenta</span></div><div><b>8</b><span>estilos de edición, y el tuyo a medida</span></div><div><b>24 h</b><span>para dejar tu editor andando</span></div></div>
  </div>
</div></section>
<section class="sec sec-sutil"><div class="cont garantia">
  <div class="sello">14</div>
  <h2>Garantía de funcionamiento</h2>
  <p class="bajada" style="margin:0 auto">Si al terminar la instalación tu editor no está editando, seguimos sin costo hasta que lo haga. Y durante los 14 días siguientes, cualquier falla de lo instalado la arreglamos nosotros.</p>
</div></section>
"""

FAQ_CORTA = """
    <details><summary>¿Necesito saber de tecnología?</summary><p>No. Lo dejamos andando nosotros. Vos subís tu video, aprobás el corte y listo.</p></details>
    <details><summary>¿Hay costos aparte?</summary><p>Tu servidor, a tu nombre (desde unos USD 13 por mes), y el plan de voz si usás tu voz clonada. Te lo explicamos en la llamada. Tu editor no cobra por video.</p></details>
    <details><summary>¿Qué pasa después de comprar?</summary><p>Agendás tu llamada 1 a 1. Ahí dejamos tu editor andando, te damos el acceso al panel y te explicamos los regalos.</p></details>"""
FAQ_LARGA = FAQ_CORTA + """
    <details><summary>¿Me prometen seguidores o ventas?</summary><p>No. Te damos el sistema para publicar más, mejor y sin quemarte. Lo que crezca depende de tu contenido y tu constancia.</p></details>
    <details><summary>¿Sirve si no quiero mostrar la cara?</summary><p>Sí. El nivel 2 está pensado para eso: cuentas faceless que viralizan y contenido combinado.</p></details>
    <details><summary>¿Lo instalado es mío?</summary><p>Sí. Corre en tu servidor, publica en tus cuentas y queda funcionando para vos.</p></details>
    <details><summary>¿Funciona desde mi país?</summary><p>Sí. Todo es online. Pagás en dólares o el equivalente en tu moneda.</p></details>"""

CIERRE = """<section class="sec" id="empezar"><div class="cont cierre">
  <div>
    <h2>Antes de <span class="it oro">empezar</span></h2>{faq}
  </div>
  <div>
    <form class="formulario" id="form">
      <h3>Empezá acá</h3>
      <div class="opciones">
        <input type="radio" name="nivel" id="op-editor" value="Tu editor" checked><label for="op-editor"><b>Quiero mi editor</b><span>nivel 1 · <span data-precio></span></span></label>
        <input type="radio" name="nivel" id="op-llamada" value="Llamada gratis · niveles 2 a 4"><label for="op-llamada"><b>Niveles 2 a 4</b><span>llamada gratis para ver tu caso</span></label>
      </div>
      <input class="campo" name="nombre" placeholder="Tu nombre" required autocomplete="name" aria-label="Tu nombre">
      <div class="par"><input class="campo" name="wa" type="tel" placeholder="WhatsApp" required autocomplete="tel" aria-label="WhatsApp"><input class="campo" name="email" type="email" placeholder="Email" required autocomplete="email" aria-label="Email"></div>
      <input class="campo" name="cuenta" placeholder="Tu cuenta principal (@...)" required aria-label="Tu cuenta principal">
      <textarea class="campo" name="freno" rows="3" placeholder="¿Qué te gustaría resolver? (editar, varias cuentas, sin cara, vender…)" aria-label="Qué te gustaría resolver"></textarea>
      <button class="boton boton-oro" type="submit">Enviar</button>
      <p class="error-form" role="alert"></p>
      <p class="chico">Te escribimos por WhatsApp en menos de 24 horas.</p>
    </form>
    <div class="listo" role="status"><div style="font-size:44px">✓</div><h3>¡Recibido!</h3><p class="bajada" style="margin:0 auto">Te escribimos por WhatsApp en menos de 24 horas.</p></div>
  </div>
</div></section>
"""

PIE = """</main>
<footer class="pie-pagina"><div class="cont"><p class="frase">Lo que se conecta, se multiplica.</p>
<p>SINAPSIS. Instalación de ecosistemas digitales y herramientas de creación de contenido. No garantiza seguidores, alcance ni ingresos.</p></div></footer>
<script src="app.js"></script>
</body>
</html>
"""

corta = HEAD.replace("{version}", "landing v4 corta") + HERO + EDITOR + NIVELES + CIERRE.replace("{faq}", FAQ_CORTA) + PIE
larga = (HEAD.replace("{version}", "landing v4 larga") + HERO + LARGA_PROBLEMA + EDITOR + LARGA_RAMAS.split('<section class="sec"><div class="cont">\n  <div class="prueba">')[0]
         + NIVELES + '<section class="sec"><div class="cont">\n  <div class="prueba">' + LARGA_RAMAS.split('<div class="prueba">')[1]
         + CIERRE.replace("{faq}", FAQ_LARGA) + PIE)
(AQUI / "corta.html").write_text(corta, encoding="utf-8")
(AQUI / "larga.html").write_text(larga, encoding="utf-8")
(AQUI / "index.html").write_text(corta, encoding="utf-8")
print("corta", len(corta), "· larga", len(larga))
