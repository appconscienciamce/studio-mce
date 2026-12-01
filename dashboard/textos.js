/* Textos de interpretación (propios). Cada uno baja la carta a cómo crear contenido y vender. */
window.TX = {
  tipos: {
    'Generador': {
      esencia: 'Sos energía sostenida. Cuando algo te entusiasma de verdad, podés trabajar horas sin gastarte.',
      estrategia: 'Responder', firma: 'Satisfacción', nosi: 'Frustración',
      contenido: 'Grabá en tandas cuando algo te prende. Si un tema te aburre, se nota en cámara: dejalo. Respondé a preguntas de tu audiencia en vez de inventar temas de cero.'
    },
    'Generador Manifestante': {
      esencia: 'Sos energía rápida y multitarea. Saltás pasos y encontrás atajos que otros no ven.',
      estrategia: 'Responder y luego informar', firma: 'Satisfacción', nosi: 'Frustración y enojo',
      contenido: 'Tu fuerte es el volumen: muchos videos cortos, probar formatos y quedarte con el que funciona. Avisá a tu comunidad lo que vas a lanzar antes de hacerlo.'
    },
    'Manifestador': {
      esencia: 'Sos quien inicia. Tu energía viene en olas: abrís caminos y los demás los siguen.',
      estrategia: 'Informar antes de actuar', firma: 'Paz', nosi: 'Enojo',
      contenido: 'Lanzá ideas nuevas, sé el primero en decir lo que nadie dice. Trabajá en ráfagas y delegá la constancia (para eso está la publicación automática).'
    },
    'Proyector': {
      esencia: 'Sos guía. Ves cómo funcionan los demás y los sistemas mejor que nadie.',
      estrategia: 'Esperar el reconocimiento y la invitación', firma: 'Éxito', nosi: 'Amargura',
      contenido: 'Tu contenido vende cuando enseña y diagnostica. Menos cantidad, más profundidad. Dejá que la automatización cargue el volumen y vos poné el criterio.'
    },
    'Reflector': {
      esencia: 'Sos espejo del entorno. Leés el estado de un grupo como nadie.',
      estrategia: 'Esperar un ciclo lunar (28 días) para decisiones grandes', firma: 'Sorpresa', nosi: 'Decepción',
      contenido: 'Mostrá lo que ves en tu comunidad y en tu entorno. Elegí bien con quién trabajás: el lugar y la gente lo son todo para vos.'
    }
  },
  autoridades: {
    'Emocional': 'No decidas en caliente. Dejá pasar la ola emocional y decidí cuando estés en calma. La claridad llega con el tiempo.',
    'Sacral': 'Tu cuerpo responde antes que tu cabeza: un "ajá" o un "mm-mm". Confiá en ese sonido instantáneo.',
    'Esplénica': 'Tu intuición habla una sola vez, en el momento y en voz baja. Escuchala la primera vez.',
    'Ego manifestada': 'Decidí por lo que tu corazón quiere de verdad y decilo en voz alta. Tu fuerza de voluntad es tu brújula.',
    'Ego proyectada': 'Preguntate qué ganás vos y si tenés las ganas de verdad. Lo que no te nace, no lo sostengas.',
    'Autoproyectada': 'Hablá en voz alta con alguien de confianza: escucharte decir las cosas te muestra tu dirección.',
    'Mental (del entorno)': 'Tu claridad aparece hablando con distintas personas y en distintos lugares. No decidas solo en tu cabeza.',
    'Lunar': 'Dale a cada decisión importante un ciclo lunar completo. Lo que sigue siendo cierto después de 28 días, es.'
  },
  lineas: {
    1: 'Investigador: necesitás bases sólidas antes de mostrarte.',
    2: 'Ermitaño: tenés talento natural y necesitás tiempo a solas.',
    3: 'Mártir: aprendés probando y equivocándote; tus errores son tu contenido.',
    4: 'Oportunista: tu red es tu fuerza; las oportunidades llegan por gente que ya te conoce.',
    5: 'Hereje: te proyectan como el que resuelve; das soluciones prácticas.',
    6: 'Modelo a seguir: con los años te volvés ejemplo vivo de lo que enseñás.'
  },
  centros: {
    cabeza: ['Inspiración y preguntas', 'Tenés preguntas fijas que te mueven.', 'Te inspiran las preguntas de los demás.'],
    ajna: ['Mente y conceptos', 'Tenés una forma fija de pensar y procesar.', 'Podés ver las cosas desde muchos ángulos.'],
    garganta: ['Expresión y acción', 'Tenés una voz reconocible.', 'Tu voz cambia según con quién hablás.'],
    g: ['Identidad y dirección', 'Sabés quién sos y hacia dónde vas.', 'Te definen los lugares y la gente.'],
    corazon: ['Voluntad y valor', 'Podés prometer y cumplir.', 'No tenés nada que demostrar.'],
    sacro: ['Energía vital', 'Tenés energía de trabajo sostenida.', 'Tu energía no es para jornadas eternas.'],
    plexo: ['Emociones', 'Vivís en olas emocionales.', 'Sentís (y amplificás) las emociones ajenas.'],
    bazo: ['Intuición y bienestar', 'Tenés un instinto constante.', 'Sos sensible a lo que te hace bien o mal.'],
    raiz: ['Presión y ritmo', 'Manejás bien la presión.', 'La presión de afuera te apura: no te dejes.']
  },
  signos: {
    'Aries': 'impulso, coraje, arrancar primero', 'Tauro': 'constancia, disfrute, construir de a poco',
    'Géminis': 'curiosidad, palabra, conectar ideas', 'Cáncer': 'cuidado, memoria, crear hogar',
    'Leo': 'brillo, generosidad, liderar desde el corazón', 'Virgo': 'detalle, servicio, mejorar procesos',
    'Libra': 'armonía, estética, vínculos', 'Escorpio': 'intensidad, verdad, transformación',
    'Sagitario': 'visión, fe, enseñar y expandir', 'Capricornio': 'estructura, ambición, largo plazo',
    'Acuario': 'originalidad, comunidad, futuro', 'Piscis': 'sensibilidad, intuición, lo espiritual'
  },
  rolAstro: {
    Sun: ['Sol', 'Tu esencia y lo que venís a brillar'],
    Moon: ['Luna', 'Tus emociones y lo que necesitás para sentirte seguro'],
    asc: ['Ascendente', 'Cómo te ven y cómo entrás a cada lugar (tu marca en cámara)']
  },
  glifos: { Sun: '☉', Moon: '☽', Mercury: '☿', Venus: '♀', Mars: '♂', Jupiter: '♃', Saturn: '♄', Uranus: '♅', Neptune: '♆', Pluto: '♇', NorthNode: '☊', Earth: '⊕', SouthNode: '☋' },
  nombresPl: { Sun: 'Sol', Moon: 'Luna', Mercury: 'Mercurio', Venus: 'Venus', Mars: 'Marte', Jupiter: 'Júpiter', Saturn: 'Saturno', Uranus: 'Urano', Neptune: 'Neptuno', Pluto: 'Plutón', NorthNode: 'Nodo Norte', Earth: 'Tierra', SouthNode: 'Nodo Sur' },
  glifoSigno: ['♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓']
};
