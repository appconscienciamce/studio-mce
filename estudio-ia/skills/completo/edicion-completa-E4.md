# Edición COMPLETA · estilo E4 "Explicador claro"

Para reels VERTICALES que explican una herramienta, un método o un "cómo hago X" (tutoriales cortos, herramientas, IA, procesos). Look de papel crema, limpio y muy animado:
- **La persona vive adentro de un celular** en el centro. Cuando hay una escena, el celular se va (o se achica a un costado) y vuelve solo.
- **Escenas que se arman en la palabra:** ventana de una app con filas que se activan, terminal que escribe un comando, "antes / después" con dos celulares, chips con tildes, comparación con ganador "Elegido", tarjetas de colores, grilla de variantes con las que "pegaron", archivo que se convierte en algo, y llamado a comentar una palabra.
- **Subtítulo grande** de 1 a 3 palabras debajo del celular, con las palabras clave en cursiva de color.
- Todo con los colores de SU marca. **Gratis**: no usa APIMART (no genera imágenes; usa cuadros del propio video).

## Requisitos
- Corte APROBADO (skill `edicion-basica`, pasos 1 a 3). Mejor si el video es vertical (en horizontal funciona, pero queda una columna al centro).
- **Node.js 22 o más nuevo** (igual que E3). PC con 8 GB: `--workers 2`.

## Pasos (con el Python de EstudioEdicion/.venv)
1. **Leé el corte** (`recepcion/palabras_bruto.json`) y marcá de qué habla cada tramo.
2. **Elegí escenas** (en un minuto: 7 a 11, con 2 a 6 segundos de celular solo entre algunas). Regla de oro: **cada elemento entra en el segundo exacto de la palabra que lo nombra**.
   - `gancho` (0 a 3 s): pregunta o promesa + número grande que cuenta si hay una cifra ("30 reels").
   - `telefono`: la persona con una etiqueta ("1 solo <em>video</em>"), con `rec` si habla de grabar.
   - `ventana`: cuando nombra una app, una herramienta o algo que se "conecta" (filas con `toggle` o `ok`).
   - `terminal`: cuando le pide algo a Claude o a una máquina; el comando se tipea solo. `contador` para "0 créditos", "0 pesos".
   - `antes_despues`: cuando contrasta crudo vs. editado, o antes vs. ahora.
   - `chips`: lista rápida de cosas que incluye (con `telefono: [0,-260,0.55]` para que la persona quede arriba).
   - `comparacion`: la opción vieja/cara (se tacha y va a la basura) vs. la suya (gana "Elegido"). Montos en USD.
   - `tarjetas`: 2 a 4 variantes o pasos, cada una con su color e ícono; etiqueta opcional.
   - `grilla`: "muchas versiones / muchas chances"; destaca 3 con vistas.
   - `archivo`: una skill, plantilla o documento que se convierte en algo (`destino`).
   - `cta`: "Comentá <PALABRA>" en los últimos 2-3 s. `placa_final` si prefiere nombre + "Seguime".
3. **Colores**: de `mi-marca.json` (acento, y si quiere fondo y tinta). Si no tiene, preguntale 1 color. NUNCA copies la paleta, el logo o la mascota de otra cuenta.
4. **Plan**: escribí `proyectos/<nombre>/plan_e4.json`. El formato completo, con un ejemplo de cada escena, está al principio de `motor/armar_e4.py`. Los textos con `<em>palabra</em>` salen en cursiva de color.
5. **Revisá antes de renderizar**: `python motor/armar_e4.py proyectos/<nombre> --solo-armar`; desde `proyectos/<nombre>/e4`: `npx hyperframes@0.9.61 lint` y `npx hyperframes@0.9.61 snapshot --at 2,8,15,25`. Mirá los PNG: nada se sale de la pantalla, el subtítulo no queda tapado y los textos entran en sus tarjetas.
6. **Render**: `python motor/armar_e4.py proyectos/<nombre> --workers 2` (`--borrador` para probar rápido) → `final_e4.mp4` con la música mezclada. Un minuto tarda unos 3 a 6 minutos en una PC común.

## Reglas de calidad
- Textos cortos dentro de las escenas (3 a 6 palabras por fila). Si no entra, se corta la frase, no se achica la letra.
- Las escenas no se pisan entre sí: el `a` de una es el `de` de la siguiente o más tarde.
- Que la cara se vea al menos 1/3 del video (celular solo o achicado), si no se pierde la persona.
- Corregí con `correcciones` lo que el transcriptor escribe mal (por ejemplo "cloud" → "Claude").
- Si una animación queda fuera de tiempo, ajustá el de/a o los t_ de esa escena: no toques el resto.

## Correcciones y mejoras
Cambios del alumno → editá `plan_e4.json` y volvé a correr el paso 6. El proyecto en `e4/` también se abre con `npx hyperframes@0.9.61 preview`. Si una escena que pide no existe, proponela con `proponer_mejora` (tipo "estilo").
