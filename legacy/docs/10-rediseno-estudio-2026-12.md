# Rediseño del estudio · fin de semana del 12 y 13 de diciembre de 2026

Pedido de Presentador: que, desde que alguien entra hasta que tiene una pieza terminada, haya la menor cantidad posible de pasos y de decisiones. No se saca ninguna función: lo que se puede resolver solo queda resuelto, y lo opcional va plegado.

## Hecho (sábado 12)

### Interfaz general
- **Menú en grupos.** *Nuevo reel* arriba; **Crear** (Carrusel, Historias); **Contenido** (Biblioteca, Recursos); **Identidad** (Mi marca); y Ajustes abajo.
- **Se sacó la lista "Mis videos" de la barra lateral.** Repetía la Biblioteca, donde ya están todos los videos, también los que se están editando.
- **Capa de estética (`web/estudio.js`).** Más aire, pasos con línea guía, tarjetas más limpias y barras de desplazamiento discretas.

### Reels
- **Pantalla "Elegí tu formato".** Primero se elige el formato (6 lugares, en una sola grilla), después se sube el video.
- **Sin división entre "con imágenes de IA" y "sin imágenes".**
- **Campos según el formato.** Cada formato muestra solo lo que usa: el título o la frase fija si los lleva, y "Tus fotos y videos" solo en los formatos que los aprovechan.
- **Opciones avanzadas, plegadas y ya en lo recomendado:**
  - transcripción (elige sola la mejor disponible),
  - revisar el corte,
  - mejorar el audio,
  - indicaciones para la IA.
- **Cómo se cambian los 6 formatos.** Mientras Presentador no los define, están Básico, Cine, Básico con fotos, Tarjetas de luz, Explicador y Paneles. Para cambiarlos se edita solo la lista `FORMATOS_VISIBLES` en `web/index.html`; los demás formatos siguen funcionando por dentro.

### Historias: estudio de secuencias
- **Primero el objetivo.** Hay 7: Trayectoria, Lifestyle, Vender, Lanzamiento, Enseñar, Comunidad y Otro objetivo.
- **Vista previa de la secuencia antes de crear.** Cada etapa tiene nombre y para qué sirve. Se pueden renombrar, mover, sacar o sumar, de 3 a 9 etapas.
- **La cantidad de historias sale de la secuencia.** Ya no se elige aparte.
- **Resultado en tira.** Cada historia lleva su etapa (01 · Hook, 02 · Contexto…). En cada una se puede:
  - **Rehacer:** reescribe solo esa historia, con el contexto de las demás.
  - **Mover** o **sacar.**
  - Editar el texto en el momento.
  - Ver el sticker sugerido.
- **Servidor.**
  - `POST /api/carrusel` acepta `etapas` y `objetivo`.
  - Nuevo `POST /api/carrusel/una`: rehace una sola historia o placa.

### Carruseles
- **Probado de punta a punta:** idea → placas con la marca → texto para publicar.
- **"Rehacer" en cada placa.**
- **Color, letra y usuario salen de Mi marca.** Ya no se eligen en cada carrusel.

### Marca y recursos
- **Mi marca → Identidad visual.**
  - Color de la marca: 8 sugeridos u otro a elección.
  - Letra de títulos: Elegante o Moderna.
  - Usuario.
  - Vista previa de cómo se ven los títulos.
- **Se configura una sola vez.** Carruseles e historias lo toman solos y se actualizan al guardar.
- **Recursos = fotos, videos y música en un solo apartado,** con pestañas.

### Arreglos
- **Windows:** el trabajo se cortaba a los segundos con «Acceso denegado estado.tmp → estado.json». Ahora reintenta.
- **Formatos que no usan fotos propias:** ya no muestran el aviso «Este estilo no los usa».

## Google Drive: evaluación

**Se puede, y la forma correcta es el Google Picker.** Es el selector oficial de Google: la persona elige los archivos de su Drive y la app recibe acceso **solo a esos archivos** (permiso `drive.file`).

- **Revisión de Google más liviana.** `drive.file` está clasificado como **no sensible**. Los permisos amplios (`drive`, `drive.readonly`) son **restringidos** y exigen una auditoría. ([Google: elegir scopes de Drive](https://developers.google.com/workspace/drive/api/guides/api-specific-auth))
- **Requisitos:**
  - un proyecto de Google Cloud propio de MCE con la Picker API y la Drive API activadas,
  - un ID de cliente OAuth y una clave de API,
  - la pantalla de consentimiento con el nombre y el logo de MCE.

  Mientras no esté verificada, Google muestra el aviso de «app no verificada». ([Picker para web](https://developers.google.com/workspace/drive/picker/guides/web-picker) · [Scopes OAuth](https://developers.google.com/identity/protocols/oauth2/scopes))
- **Ojo con la instalación en la compu.** La app corre en `127.0.0.1`. El Picker web necesita un origen autorizado, y `http://localhost` se puede registrar como origen de desarrollo. Para clientes conviene que la ventana de Drive se abra desde el dominio de MCE.
- **Propuesta.**
  - En Recursos, un botón «Traer desde Google Drive».
  - El Picker devuelve los archivos elegidos y el servidor los baja con el token de esa sesión.
  - Después se analizan como cualquier foto o video subido.
- **Falta de parte de MCE:** crear el proyecto de Google Cloud y pasar el ID de cliente. Sin eso no se puede probar.

## Segunda vuelta (12-12, tarde)

- **Historias en 3 pasos guiados.** La primera versión costaba entenderla, así que ahora el orden es:
  - 01, de qué querés hablar;
  - 02, qué querés lograr: Conectar, Vender, Enseñar o Que te respondan, y el resto en «Más objetivos»;
  - 03, así van a quedar: las historias como pantallas de celular.

  Editar las etapas y las indicaciones queda plegado en «Ajustar». El panel de Diseño aparece recién con el resultado.
- **Combinaciones de color como las historias de Presentador.** Hay 8 combinaciones de dos cajas:
  - el título en caja oscura, con la palabra *resaltada* en color;
  - la bajada en caja clara;
  - el llamado final en una caja de color.

  También se puede **alternar claro y oscuro** entre historias, y cambiar el color de una sola con 🎨.
- **La estética de la plataforma de Consciencia MCE** (plataforma.conscienciamce.com), que reemplaza la dorada con serif:
  - letra Inter, fondo #080808, acento azul #2563EB y tarjetas grises de 18px;
  - el logo wordmark y la cabecera de «códigos», con puntitos azules que titilan (`mce-fondo.js`);
  - sin las ventanas de Mac.
- **Link externo de prueba:** https://studio-mce.TU-DOMINIO.com. Es la web de Studio MCE servida desde el VPS de SINAPSIS, sobre el motor del editor. Se entra con la llave del editor.

## Pendiente

1. **Los 6 formatos definitivos de Presentador:** cambiar `FORMATOS_VISIBLES` y las muestras (videos y portadas de ejemplo).
2. **Google Drive:** proyecto de Cloud de MCE → botón en Recursos (ver arriba).
3. **Carruseles:** la misma tira horizontal que historias, opcional (hoy es grilla).
4. **Biblioteca de recursos:** buscador por lo que se ve en cada foto y video (la IA ya lo anota) y uso por pieza.
5. **Más recursos de las historias de Presentador:** flechas dibujadas a mano, texto chico de máquina de escribir, frases grandes sin caja («ÉXITO INTEGRAL») y subrayado tipo pincel.
6. **Auditoría completa en Windows** con el paquete instalado (hecha en la instalación de prueba; falta en una compu limpia).
7. **Dominio propio para Studio MCE** (por ejemplo estudio.conscienciamce.com) y la instalación en el servidor de MCE, en lugar del link de prueba.
