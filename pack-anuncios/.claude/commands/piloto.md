---
description: Cómo vienen tus anuncios según tus reglas: qué pausar, qué escalar y qué espera tu sí
---
El motor está en `.sinapsis/pack-anuncios/piloto.py`. Corrélo parado en la carpeta del cerebro
(Windows: `py -3`, Mac/Linux: `python3`). Hablale al dueño en simple.

1. Si no existe `.sinapsis/meta.json`: falta conectar Meta. Guialo con `conocimiento/pack-anuncios/04-conectar-meta.md`
   paso por paso (de a un paso, esperando que te diga "listo"; si se traba, pedile una captura). Al final que
   corra él mismo `python3 .sinapsis/pack-anuncios/piloto.py conectar` o use "Conectar Meta" del panel: el token
   se pega ahí, NUNCA en el chat. Si te lo pega en el chat igual, decile que lo revoque y genere otro.
2. Si no hay archivos en `anuncios/reglas/`: corré primero /configurar-anuncios.
3. Corré `piloto.py revisar` (simulacro) y contale el resultado en 4-6 líneas: qué pausaría, qué propone
   escalar, si saltó algún techo o freno. Si saltó el freno semanal, explicale que el problema suele estar
   en la oferta o la página, no en el anuncio.
4. Si quiere que se aplique: `piloto.py revisar --aplicar` (pausa solo si sus reglas dicen pausar_solo: si;
   lo demás queda como propuesta).
5. Propuestas: `piloto.py propuestas`. Cada subida de presupuesto la aprueba ÉL: ejecutá `piloto.py aprobar <n>`
   solo cuando te lo diga con el número delante. Nunca la apruebes por tu cuenta.
6. Botón "Anunciar" (cargar creativos): los archivos (mp4/mov/jpg/png) van en una carpeta. Primero
   `piloto.py cargar <carpeta>` (simulacro: muestra qué entra hoy y el link con UTM de cada uno). Con su OK:
   `piloto.py cargar <carpeta> --aplicar` (nacen en PAUSA) o `--aplicar --prender` si pidió lanzar.
   Un conjunto + un anuncio por archivo, nombre = nombre del archivo, copia el molde del último conjunto de la
   campaña y respeta el máximo por día de sus reglas. Si se cargó algo por error: `piloto.py deshacer <archivo> --aplicar`.
7. Si vende por llamada o chat y cerró una venta: `piloto.py venta <nombre-de-la-regla> <monto> [nota]`.
8. Para que corra solo en su servidor, cada 3 horas (crontab -e):
   `0 */3 * * * cd ~/sinapsis && python3 .sinapsis/pack-anuncios/piloto.py revisar --aplicar >> anuncios/piloto.log 2>&1`
   Con Telegram cargado en .sinapsis/meta.json (telegram_token, telegram_chat) le avisa cada vez.
