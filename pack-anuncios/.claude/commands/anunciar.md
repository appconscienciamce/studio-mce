---
description: Lleva piezas terminadas de editados/ a tu campaña de anuncios (un conjunto y un anuncio por pieza)
---
Paso "Anunciar" del embudo (`conocimiento/07-el-embudo.md`). Hablale en simple.

1. Tiene que haber reglas (`anuncios/reglas/`) y Meta conectado (`.sinapsis/meta.json`). Si falta algo, mandalo
   a /configurar-anuncios o a conectar (ver /piloto) y pará.
2. Mostrale las piezas de `editados/` que todavía no se anunciaron (las que no figuran en `anuncios/cargados.json`),
   marcando con ★ las que anduvieron bien en orgánico si Órbita tiene números. Que elija cuáles. Si tiene más de
   una regla, que elija para qué producto.
3. Copiá las elegidas a `anuncios/cola/<regla>/` (mismo nombre de archivo: es el nombre de la pieza en todos lados).
4. Simulacro: `.sinapsis/pack-anuncios/piloto.py cargar anuncios/cola/<regla> --nombre <regla>`. Contale qué entra hoy,
   qué queda para mañana (máximo por día de sus reglas) y el link de cada una.
5. Con su sí: `--aplicar` (nacen en pausa). Si dijo "lanzá" o "prendelo", `--aplicar --prender`.
6. Cerrá con una línea: cuándo se revisan (cada 3 h si el servidor está conectado) y que las decisiones vuelven a
   `aprendizajes/anuncios.md` para mejorar las próximas ediciones.
