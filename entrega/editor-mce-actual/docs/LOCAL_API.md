# API HTTP del editor local (API versión 2)

Referencia de las rutas que sirve `servidor.py` en la compu de cada persona. Sale del código de esta carpeta: `servidor.py`, `subidas.py`, `formatos_propios.py`, `youtube_pack.py`, `clips_largos.py`, `cambios_audio.py`, `recursos.py`, `business_token.py` y `origenes.py`. Lo que el código no deja claro dice «ver código».

La seguridad, los ajustes, el token firmado y el emparejado ya están explicados en [LOCAL_MODE.md](LOCAL_MODE.md). Acá se enlazan, no se repiten.

## 1. Introducción

- El servidor escucha **solo en `127.0.0.1`** (`BIND`). Puerto: `STUDIO_PORT`, si no `port` de `config.json`, si no `8800`.
- `GET /api/version` es la única ruta sin token. Devuelve:

  ```json
  {"app": "studio-mce", "api": 2, "version": "<SH.ENGINE_VERSION>", "device_id": null, "paired": false}
  ```

  `device_id` es el id guardado al emparejar (o `null`). `paired` es `true` solo si hay `device_id` **y** llaves públicas de Business válidas.
- `api` es `SH.API_VERSION` (hoy `2`). Sube cuando una ruta cambia de forma. Los cambios dentro de la versión 2 son **solo aditivos**: campos nuevos en respuestas y rutas nuevas. Una página que necesite subidas en partes pide `api >= 2` ([LOCAL_MODE.md §14](LOCAL_MODE.md), «Versión del contrato»).
- Todos los cuerpos de pedido son JSON salvo las subidas de archivo, que mandan los bytes crudos.

## 2. Autenticación y acceso

Todo pedido HTTP pasa por la clase `Guardia` de `servidor.py`, antes de llegar a la ruta. En orden:

| Paso | Regla | Si falla |
|---|---|---|
| 1 | `Origin`, `Authorization` o `Host` repetidos | `400 {"error":"cabecera repetida"}` |
| 2 | `Host` tiene que ser `127.0.0.1[:puerto]` o `localhost[:puerto]` | `421`, cuerpo de texto `host` |
| 3 | `Origin`, si viene: la página propia del motor (`http://127.0.0.1:<puerto>`, `http://localhost:<puerto>`) o un origen de `allowed_origins` | `403 {"error":"origen"}` |
| 4 | `OPTIONS` a `/api/…` desde un origen de Business: preflight | ver CORS abajo |
| 5 | `Range` con más de un rango (una coma) en `/api/…` | `416 {"error":"range"}` |
| 6 | Toda ruta `/api/…` salvo `/api/version` pide token | `401 {"error":"llave"}` |
| 7 | `/api/version` solo con `GET` o `HEAD` | `405 {"error":"metodo"}` |
| 8 | Fuera de `/api` y de `/fuentes/`, solo si `serve_ui` está activo | `404`, cuerpo de texto `no` |

### Qué token se usa

- **Sin `Origin` o con el origen propio del motor:** el token local de la instalación, en `Authorization: Bearer <token>`, comparado en tiempo constante (`SH.token_ok`). Nunca en la URL. El dueño de los datos es `local`. Detalle en [LOCAL_MODE.md §3 y §6](LOCAL_MODE.md).
- **Con un `Origin` de Business:** solo el token firmado de Business, también en `Authorization: Bearer`. El token local con ese origen da `401`. Verificación en `business_token.verify`:
  - JWS compacto, `alg` `EdDSA` (Ed25519), `kid` de la lista `business_public_keys`. Máximo 4096 caracteres.
  - `iss` en `allowed_origins`, `aud` = `studio-engine:<device_id>`, `scp` incluye `studio`.
  - Ventana: `0 < exp − iat ≤ 300` (5 minutos), con 60 s de tolerancia de reloj.
  - Sin llaves, sin `device_id` o sin orígenes: se rechaza todo (falla cerrado).
  - **Anti-reenvío:** en `POST`, `PUT`, `DELETE` y `PATCH` se guarda `(jti, huella)` hasta `exp + 60 s`. La huella es `método|ruta|query|X-Upload-Offset|Content-Length`. El mismo par dos veces es `401`. `GET` y `HEAD` reusan el token.
  - Cualquier falla es `401 {"error":"llave"}`, sin motivo. El dueño de los datos es `w-<wsp>`.
  - Claims completos y orden de verificación: [LOCAL_MODE.md §12](LOCAL_MODE.md).

### `POST /api/entrar`

Ruta vieja de la página propia del motor. Comprueba el token y devuelve lo mínimo para pintar la app. Business usa `GET /api/sesion`.

- Respuesta: `{"ok": true, "nombre": "tu estudio", "formatos": {id: nombre}, "musica_link": bool}`.
- Error: `401 {"ok": false, "error": "Ese token no es el de este Studio."}`. En la práctica la Guardia corta antes con `401 {"error":"llave"}`.

### CORS

Solo para orígenes de `allowed_origins` (por defecto el origen de producción de Business, `DEFAULT_ORIGIN` en `origenes.py`; `http://localhost:3000` solo con `allow_dev_origin: true`). La página propia del motor no lleva CORS.

- Respuestas a un origen de Business: `Access-Control-Allow-Origin: <ese origen exacto>`, `Vary: Origin`, `Access-Control-Expose-Headers: Content-Disposition, Content-Range, Accept-Ranges`, `Access-Control-Allow-Private-Network: true`. Nunca `*`, nunca credenciales.
- Preflight (`OPTIONS` a `/api/…`): sin token. `Access-Control-Request-Method` tiene que estar en `GET, POST, PUT, DELETE, OPTIONS` y cada encabezado pedido en `authorization, content-type, x-upload-offset, range`. Si no: `403 {"error":"preflight"}`. Si sí: `204` con `Access-Control-Allow-Methods`, `Access-Control-Allow-Headers: Authorization, Content-Type, X-Upload-Offset, Range` y `Access-Control-Max-Age: 600`.
- Todas las respuestas llevan además las cabeceras de seguridad de `CABECERAS_SEG` ([LOCAL_MODE.md §3](LOCAL_MODE.md)).

### `serve_ui` (decisión S-049)

`SH.serve_ui(cfg)`: si `config.json` trae `serve_ui` como `true`/`false`, gana ese valor. Si no, la página propia se sirve solo en una compu **sin** `device_id`. En una compu emparejada solo responden `/api/…` y `/fuentes/…`. Todo lo demás (`/`, `index.html`, archivos de `web/`) es `404` con texto `no`. La configuración se relee en cada pedido.

## 3. Estados de un trabajo

El campo `estado` de un trabajo toma exactamente estos valores:

| `estado` | Qué significa | Acciones posibles |
|---|---|---|
| `en cola` | Esperando su turno. `posicion` dice el lugar. | `cancelar` → `cancelado`. `borrar`. |
| `trabajando` | El obrero lo está procesando (uno a la vez). | `cancelar` (marca y mata los procesos; termina en `cancelado`). No se puede `borrar` (`400`). |
| `revisar` | Reel escuchado, espera que la persona apruebe el corte. | `aprobar` → `en cola`. `cancelar` → `cancelado`. `borrar`. |
| `elegir` | Video largo de clips: espera que la persona elija los momentos. | `clips/{tid}/elegir` → `en cola`. `borrar`. No se puede `cancelar` (`400`). |
| `listo` | Terminado. En un trabajo de clips, los hijos ya están en la cola. | `cambios`, `cambios/borrador`, `textos`, `youtube`, `otro-estilo`, `video`, `portada`. `borrar`. |
| `error` | Falló. `error` trae un mensaje para la persona. | `borrar`. |
| `cancelado` | Lo frenó la persona. | `borrar`. |

Transiciones que hace el motor solo:

- `en cola` → `trabajando` → `revisar` (si `revisar` es verdadero y no es `sin_corte`) o → `listo`.
- Clips: `en cola` → `trabajando` → `elegir`; después de elegir, `en cola` → `trabajando` → `listo`.
- Cualquier falla → `error`. Si existe la marca de cancelado → `cancelado`.
- Al arrancar el servidor (`reencolar`), todo lo que estaba en `en cola` o `trabajando` vuelve a `en cola`.

`otro-estilo` y `cambios` no cambian el estado del trabajo: crean uno nuevo en `en cola` (ver §5.3).

## 4. Errores

### Formas

Hay dos formas, según la ruta:

1. **`_err` de `subidas.py`** (la forma nueva):

   ```json
   {"error": "<código>", "mensaje": "<texto en español para la persona>", "...": "campos extra"}
   ```

   Campos extra según el caso: `offset`, `size`, `max_bytes`, `parte_max`, `libre_bytes`, `necesario_bytes`.
2. **`servidor.py` y los otros módulos:** `{"error": "<código>"}` con un código corto, o `{"error": "<texto en español>"}` donde el texto mismo va en `error`. Algunos agregan `mensaje`.

Algunas respuestas no son JSON (ver §4.3).

### 4.1 Códigos

| Código | HTTP | Dónde | Cuándo |
|---|---|---|---|
| `cabecera repetida` | 400 | Guardia | `Origin`, `Authorization` o `Host` repetidos |
| `origen` | 403 | Guardia | `Origin` fuera de la lista |
| `preflight` | 403 | Guardia | Preflight con método o encabezado no permitido |
| `range` | 416 | Guardia | Más de un rango en `Range` |
| `llave` | 401 | Guardia y rutas | Sin token, token inválido, vencido o reenviado |
| `metodo` | 405 | Guardia | `/api/version` con un método que no es `GET`/`HEAD` |
| `no` | 404 | trabajos, carruseles, recursos | No existe o es de otro dueño |
| `no` | 400 | `aprobar`, `cancelar`, `borrar` | El trabajo no está en un estado que lo permita |
| `datos` | 400 | varias rutas | Cuerpo JSON inválido o campos con valores inválidos |
| `formato` | 400 | `subir`, `otro-estilo` | Estilo que no existe para este dueño |
| `usar_subidas` | 400 | `subir`, `clips/subir` | Pedido de un origen de Business: tiene que usar `/api/subidas`. Trae `mensaje`. |
| `previa_pendiente` | 404 | `previa` | La vista previa todavía no se generó |
| `datos` | 400 | subidas | Cuerpo que no es un objeto JSON |
| `kind` | 400 | subidas: crear | `kind` desconocido |
| `extension` | 400 | subidas: crear | Sin nombre o extensión no permitida para el tipo |
| `size` | 400 | subidas: crear | `size` no entero o menor que el mínimo del tipo |
| `tope` | 413 | subidas: crear | Más que el máximo del tipo (trae `max_bytes`) |
| `sha256` | 400 | subidas: crear | Falta la huella o no son 64 hexadecimales |
| `params` | 400 | subidas: crear | `params` no es objeto, más de 30, opción desconocida o valor de más de 4000 caracteres |
| `formato` | 400 | subidas: crear | `params.formato` no existe |
| `fotos` | 400 | subidas: crear | El estilo pide fotos propias y no alcanzan. `mensaje` = «Subí al menos N fotos en Recursos.». **Agregado el 2026-12-26 (S-053/S-055).** |
| `demasiadas` | 429 | subidas: crear | 8 sesiones abiertas para este dueño |
| `disco` | 507 | subidas: crear | No hay espacio (trae `libre_bytes`, `necesario_bytes`) |
| `no` | 404 | subidas | La sesión no existe, venció o es de otro dueño |
| `ocupada` | 409 | subidas: PUT, DELETE, terminar | Hay una parte o un «terminar» en curso |
| `terminada` | 409 | subidas: PUT | La sesión ya terminó |
| `offset` | 400 | subidas: PUT | Falta `X-Upload-Offset` o no es un número |
| `largo` | 411 | subidas: PUT | Falta `Content-Length` |
| `offset` | 409 | subidas: PUT | La parte no empieza donde quedó la subida (trae `offset`) |
| `vacia` | 400 | subidas: PUT | `Content-Length: 0` |
| `parte` | 413 | subidas: PUT | Parte de más de 16 MB (trae `parte_max`) |
| `excede` | 413 | subidas: PUT | La parte se pasa del `size` declarado |
| `disco` | 507 | subidas: PUT | Quedan menos de 256 MB libres, o falló la escritura |
| `parte` | 400 | subidas: PUT | Llegaron más o menos bytes que `Content-Length` |
| `sha256` | 400 | subidas: terminar | La huella del cuerpo no es la de crear |
| `tamano` | 409 | subidas: terminar | Faltan partes (trae `offset`, `size`) |
| `sha256` | 422 | subidas: terminar | El archivo llegó dañado. Se borra la sesión. |
| `formato` | 422 | subidas: terminar | `ffprobe` dice que no es un contenedor del tipo. Se borra la sesión. |
| `ffprobe` | 503 | subidas: terminar | Falta ffmpeg en la compu. Se borra la sesión. |
| `biblioteca` | 400 | subidas: terminar (`resource`) | La biblioteca rechazó el archivo (tipo, tope de 600 archivos o de 8 GB) |
| `entrega` | 500 | subidas: terminar | Falló crear el trabajo. Si el archivo sigue, trae `offset` y `size` y se puede reintentar. |

### 4.2 Errores con texto en `error`

Varias rutas de `servidor.py` y de los módulos ponen el mensaje para la persona directamente en `error`. Se listan en cada ruta (§5). Los HTTP que usan: `400` (dato que falta o estado que no corresponde), `403` (música desde link apagada), `404` (no encontrado), `413` (archivo muy pesado), `501` (falta yt-dlp), `502` (la IA no respondió o devolvió algo inválido), `503` (IA no disponible).

En `POST /api/subir` y en `otro-estilo`, la falta de fotos responde `400 {"error": "Subí al menos N fotos en Recursos.", "mensaje": <lo mismo>}`: el texto va en `error`, no el código `fotos` (ver §9).

### 4.3 Respuestas que no son JSON

- `421` de Host: texto `host`.
- `404` con texto `no`: rutas de archivos (`video`, `crudo`, `portada`, `musica/{mid}/archivo`, `recursos/{rid}/archivo`) y lo que corta `serve_ui`.
- Lo que responde Starlette por su cuenta (método no permitido en una ruta con `methods`, ruta inexistente, excepción no atrapada): ver código de Starlette.

## 5. Rutas

Todas piden token salvo `/api/version`. «Dueño» = `local` o `w-<wsp>`. Un id de otro dueño responde como si no existiera. Las rutas sin `methods` en la tabla de `servidor.py` aceptan cualquier método (ver §9); acá se documenta el que usa la app.

### 5.1 Sesión

#### `GET /api/version`
Sin token. Ver §1.

#### `POST /api/entrar`
Ver §2.

#### `GET /api/sesion`
Lo que necesita una página para dibujar las pantallas. Reemplaza a `/api/entrar` para Business.

```json
{
  "ok": true, "api": 2, "version": "<ENGINE_VERSION>",
  "formatos": {"<id>": "<nombre>"},
  "subtitulos": {"estilos": ["basico", "basico-fotos", "basica", "E8"], "disponible": true,
                 "fuentes": [{"id": "poppins", "nombre": "Clásica", "familia": "Poppins", "peso": 600,
                              "mayusculas": false, "cursiva": false}]},
  "capacidades": {
    "clips": true, "ia": true, "subidas": true, "previa": true,
    "musica_link": false, "animados": false,
    "estilos_animados": [], "fotos_minimas": {"neon": 4, "puntos": 4, "paneles": 3}
  },
  "limites": {"reel_bytes": 4294967296, "clips_bytes": 8589934592, "clips_segundos": 10800, "parte_bytes": 16777216},
  "espacio_libre_bytes": 123
}
```

| Campo | Qué es |
|---|---|
| `formatos` | Estilos que este dueño puede usar (`formatos_de`). Los estilos animados solo aparecen si están habilitados. |
| `subtitulos.estilos` | Estilos donde valen las opciones de subtítulos (`SUBS_CONFIG`). `disponible` = el módulo `subs_opciones` del motor cargó. |
| `subtitulos.fuentes` | Opcional (desde 1.1.1, solo si `disponible`): las letras que acepta `subs.fuente`, en el orden de `subs_opciones.FUENTES`. `familia` y `peso` son los de `/fuentes/fuentes.css` para mostrar la muestra; `mayusculas` dice si el subtítulo sale en mayúsculas y `cursiva` si la letra es cursiva. Un `fuente` desconocido se toma como `poppins`. |
| `capacidades.clips` | Siempre `true`. |
| `capacidades.ia` | `ai_provider.paired()`: hay emparejado para llamar a la IA de Business. |
| `capacidades.subidas`, `previa` | Siempre `true`. |
| `capacidades.musica_link` | `allow_music_download` de `config.json`. |
| `capacidades.animados` | `SH.hyperframes_enabled()`: `enable_hyperframes` activo y renderizador instalado. |
| `capacidades.estilos_animados` | Estilos de `formatos_ia.ESTILOS_HF` que están en `formatos`. Vacío si los animados están apagados. **Agregado el 2026-12-26 (S-056).** |
| `capacidades.fotos_minimas` | `{estilo: cantidad}` de fotos propias que pide cada estilo de fotos, solo los que están en `formatos`. **Agregado el 2026-12-26 (S-056).** |
| `limites` | Topes en bytes y segundos: reel, video largo, duración del video largo, parte de subida. |
| `espacio_libre_bytes` | Disco libre donde viven los trabajos, o `null` si no se pudo leer. |

Los valores de `fotos_minimas` salen de `formatos_ia.FOTOS_MINIMAS`; los del ejemplo son los de hoy.

Error: `401 {"error":"llave"}`.

### 5.2 Subidas

Ver §6 para el protocolo completo.

#### `POST /api/subir` (solo token local)
Sube un reel en un solo pedido. Cuerpo: los bytes del video. Query:

| Campo | Tipo | Qué hace |
|---|---|---|
| `nombre` | texto | Nombre del archivo (hasta 80). La extensión tiene que ser `.mp4 .mov .m4v .webm`. |
| `formato` | texto | Id del estilo. Por defecto `basica`. |
| `titulo`, `cta` | texto | Hasta 140 y 80. |
| `revisar` | `"0"`/`"1"` | `"0"` saltea «Revisá el corte». Por defecto sí se revisa. |
| `audio` | `"0"`/`"1"` | `"0"` apaga la limpieza de voz. |
| `sin_corte` | `"1"` | El video ya viene editado: no se corta. También se detecta en `indicaciones`. |
| `indicaciones` | texto | Hasta 1200. |
| `recursos` | texto | `""` nada, `*`/`todos`/`1` todo, o el nombre de un álbum. Los estilos de fotos usan todo por defecto. |
| `transcripcion` | `rapida`/`calidad` | Cualquier otro valor = `whisperx`. CapCut está apagado en la instalación local. |
| `musica` | id | Una canción del dueño (12 hex). |
| `vol_musica` | `suave`/`media`/`fuerte` | Por defecto `media`. |
| `subs` | JSON | Opciones de subtítulos; las limpia `subs_opciones`. |

Respuesta: el trabajo (§5.3). Errores: `400 usar_subidas`, `400 formato`, `400` fotos (texto en `error`), `400 "Subí un video .mp4 o .mov"`, `413 "El video pesa más de 4 GB."`, `400 "El archivo llegó vacío."` (menos de 10 000 bytes).

#### `POST /api/subidas`, `GET|PUT|DELETE /api/subidas/{uid}`, `POST /api/subidas/{uid}/terminar`
Ver §6.

### 5.3 Trabajos

Un trabajo en respuesta (`publico`) trae: `id, nombre, formato, formato_nombre, titulo, cta, estado, paso, pasos, creado, terminado, duracion, aviso, error, posicion, revisar, audio_ia, seg_audio, seg_maquina, origen, indicaciones, version, recursos, usados, tipo, origen_clips, hijos, n_momentos` y `progreso`. Los que no aplican vienen en `null`.

`progreso` = `{etapa, paso, de, porcentaje, mensaje}`. Detalle en [LOCAL_MODE.md §14](LOCAL_MODE.md), «Avance».

#### `GET /api/trabajos`
Lista de los trabajos del dueño, del más nuevo al más viejo. Error: `401 llave`.

#### `GET /api/trabajos/{tid}`
Un trabajo. `tid` tiene que cumplir `[\w-]{6,40}`. Error: `404 no`.

#### `POST /api/trabajos/{tid}/cancelar`
Solo en `en cola`, `trabajando` o `revisar`. Respuesta `{"ok": true}`. Errores: `404 no`, `400 no`.

#### `POST /api/trabajos/{tid}/borrar`
Borra la carpeta del trabajo. Cualquier estado salvo `trabajando`. Respuesta `{"ok": true}`. Errores: `404 no`, `400 no`.

#### `POST /api/trabajos/{tid}/otro-estilo`
Mismo video, otro estilo. Reusa el crudo y el corte aprobado. Cuerpo: `{formato, titulo?, cta?, indicaciones?, recursos?}`. Respuesta: el trabajo **nuevo** (`origen` = el trabajo original de la cadena, `version` 1). Errores: `404 no`, `400 "Este video todavia no tiene el corte hecho."`, `400 formato`, `400` fotos (texto en `error`).

#### `POST /api/trabajos/{tid}/cambios`
Versión nueva con lo que pidió la persona. Mismo estilo; la anterior queda. Cuerpo: `{pedido}` (3 a 1200 caracteres). Si el pedido nombra el título, la IA escribe uno nuevo. Respuesta: el trabajo nuevo (`version` + 1). Errores: `404 no`, `400 "Este video todavía no está listo."`, `400 "Escribí o dictá qué querés cambiar."`.

#### `POST /api/trabajos/{tid}/textos`
Textos para publicar. Solo en `listo`. Cuerpo: `{red?: "instagram"|"tiktok"|"youtube", otra?: bool}`. Queda en caché por red; `otra` pide una versión distinta. Respuesta: `{descripcion, hashtags, titulos: [3]}`. Errores: `404 no` (no existe o no está listo), `400 "Todavía no tengo la transcripción de este video."`, `502 "No pude escribirlos ahora. Probá de nuevo en un momento."`.

#### `POST /api/trabajos/{tid}/youtube`
Paquete para YouTube (`youtube_pack.py`). Solo en `listo`. Cuerpo: `{otra?: bool}`. Respuesta: `{titulos: [3], descripcion, etiquetas, ganchos: [3], capitulos: [{t, txt}], dur, corto}`. Los capítulos solo salen si el video dura 90 s o más y quedan al menos 3 válidos. Errores: `404 no`, `400 "Todavía no tengo la transcripción de este video."`, `502 "No pude prepararlo ahora. Probá de nuevo en un momento."`.

### 5.4 Frases y revisión del corte

#### `GET /api/trabajos/{tid}/frases`
Las frases del corte: `[{i, a, b, txt, estado, motivo}]`. `a` y `b` en segundos del crudo. `estado` lo escribe `recepcion.py` (`QUEDA`, `RETOMA` o `REVISAR`; ver código). Error: `404 no` (sin trabajo o sin frases todavía).

#### `POST /api/trabajos/{tid}/aprobar`
La persona aprobó el corte. Solo en `revisar`. Cuerpo: `{quedan: [i, …]}`: los índices que quedan; el resto pasa a retoma. Respuesta: el trabajo, ya en `en cola`. Errores: `404 no`, `400 no` (no está en `revisar`), `400 datos`.

#### `GET /api/trabajos/{tid}/previa`
Copia liviana 480p del crudo, `video/mp4`, con `Range`. Errores: `404 previa_pendiente`, `404 no`. Detalle en [LOCAL_MODE.md §14](LOCAL_MODE.md).

#### `GET /api/trabajos/{tid}/crudo`
El video original, para escuchar una frase. Error: `404` texto `no`.

### 5.5 Estilos

No hay una ruta propia. La lista de estilos viene en `formatos` de `/api/sesion` (y de `/api/entrar`). Los estilos animados y las fotos mínimas, en `capacidades` (§5.1). Los estilos donde entran fotos propias vienen en `estilos` de `GET /api/recursos`.

### 5.6 Marca y ajustes

#### `GET /api/marca`
La marca del dueño, o `{}`.

#### `POST /api/marca`
Cuerpo con estos campos de texto (tope de caracteres): `nombre` 80, `tonos` 200, `siempre` 300, `nunca` 300, `firma` 140, `publico` 300, `frases` 600, `color` 7 (`#RRGGBB`, si no queda vacío), `letra` 10 (`serif`, `moderna` o vacío), `usuario` 40. Reemplaza la marca entera. Respuesta: `{"ok": true, ...campos}`. Error: `400 datos`.

#### `GET /api/ajustes`
Solo lectura. Respuesta: `{ok, local: true, capcut, emparejado, business_url, equipo, musica_link}` y, solo para el dueño `local`, `home`. Error: `401 {"error":"llave","local":true}`.

### 5.7 Carruseles e historias

#### `POST /api/carrusel`
Crea un carrusel o una secuencia de historias con IA. Cuerpo:

| Campo | Tipo | Qué hace |
|---|---|---|
| `tipo` | `"historias"` o cualquier otro | Otro = carrusel. |
| `texto` | texto | Idea o guion (hasta 6000). Mínimo 12 caracteres. |
| `tid` | id | En lugar de `texto`: usa lo que se dijo en ese video. |
| `placas` | número | Carrusel 4 a 10 (7 por defecto); historias 3 a 7 (5 por defecto). |
| `etapas` | `[{nombre, guia}]` | Solo historias: 3 a 9 etapas en orden. Si vienen, fijan la cantidad. |
| `objetivo` | texto | Solo historias con etapas. |
| `indicaciones` | texto | Hasta 600. |
| `formato` | id | Un formato propio (§5.8). |
| `diseno` | objeto | Se guarda tal cual (valores hasta 40). |

Respuesta: el carrusel guardado `{id, tipo, creado, tema, origen, slides: [{titulo, texto, sticker?, etapa?}], caption, formato?, diseno}`. Se guardan los últimos 60. Errores: `400 datos`, `404 "No encontré ese video."`, `400 "Todavía no tengo lo que dijiste en ese video."`, `400 "Contame la idea con un poco más de detalle."`, `503 "La IA no está disponible en este momento."`, `502 "No pude escribir el carrusel ahora. Probá de nuevo en un momento."`.

#### `POST /api/carrusel/una`
Rehace una placa o historia. Cuerpo: `{tipo?, slides: [...], i, etapa?, guia?, indicaciones?, formato?}`. Respuesta: `{titulo, texto, sticker?, etapa?}`. No guarda nada. Errores: `400 datos` (JSON, `i` o `slides` inválidos), `503 "La IA no está disponible en este momento."`, `502 "No pude rehacerla ahora. Probá de nuevo."`.

#### `GET /api/carruseles`
Los carruseles guardados del dueño (lista).

#### `POST /api/carruseles`
Edita o borra uno. Cuerpo: `{id, borrar?: bool, slides?: [...], diseno?: {}, caption?}`. En cada slide se aceptan `titulo`, `texto`, `sticker`, `etapa`, `combo`, `foto`, `fs` (0,6 a 1,6), `col` y `hlc` (`#RRGGBB`); hasta 12. Respuesta `{"ok": true}`. Errores: `400 datos`, `404 no`.

### 5.8 Formatos propios

#### `GET /api/formatos`
Los formatos propios del dueño (lista, hasta 30).

#### `POST /api/formatos`
- Crear: `{nombre, tipo?: "historias"|"carrusel", brief, portada?, diseno?, ejemplo?}`. `portada` = data URL `image/jpeg|png|webp` de hasta 250 000 caracteres (si no, queda vacía). `diseno` acepta `plantilla`, `combo`, `medida`, `alternar`. `ejemplo` hasta 10 `{titulo, texto}`. Respuesta: el formato creado, con `id` y `creado`.
- Borrar: `{id, borrar: true}`. Respuesta `{"ok": true}` (también si el id no existía).
- Errores: `400 datos`, `400 "Ponele un nombre al formato."`, `400 "Contá en el brief cómo es el formato (para qué sirve, qué va en cada placa, el tono)."` (brief de menos de 15).

### 5.9 Clips de un video largo

Trabajo de `tipo` `clips`. Pasos: `Subido`, `Escuchando el video`, `Buscando los mejores momentos`, `Elegí tus clips`, `Cortando los clips`, `Listo`.

#### `POST /api/clips/subir` (solo token local)
Cuerpo: los bytes. Query: `nombre` (`.mp4 .mov .m4v .webm .mkv`), `cuantos` (3 a 6, 5 por defecto), `largo` (`cortos` 15–30 s, `medios` 30–60 s, `largos` 60–90 s; `medios` por defecto), `tema` (hasta 200). Respuesta: el trabajo. Errores: `400 usar_subidas`, `400 "Subí un video .mp4 o .mov"`, `413 "El video pesa más de 8 GB."`, `400 "El archivo llegó vacío."`. Más de 3 horas termina en `estado` `error`.

#### `GET /api/clips/{tid}`
`{momentos: [{i, a, b, titulo, gancho, por_que, puntaje}], estado, hijos: [trabajos], elegidos, formato}`. Error: `404 "Todavía no están los momentos."`.

#### `POST /api/clips/{tid}/elegir`
Solo en `elegir`. Cuerpo: `{clips: [i] (hasta 6), formato?, silencios?: bool, titulos?: {i: texto}, subs?, indicaciones?}`. `formato` fuera de `FORMATOS` pasa a `basico`. Respuesta: el trabajo en `en cola`. Cada clip después es un trabajo hijo propio con `origen_clips`. Errores: `400 "Estos clips ya se están cortando o todavía no están listos."` (también si el trabajo no existe), `400 "Elegí al menos un clip."`.

### 5.10 Cambios con revisión

#### `POST /api/trabajos/{tid}/cambios/borrador`
La IA convierte el pedido en una lista de cambios para revisar. No crea nada; después se aplica con `POST …/cambios`. Cuerpo: `{pedido}` (3 a 1200). Respuesta: `{cambios: [{que, detalle}] (hasta 8), no_se_puede: [texto] (hasta 4), resumen}`. Errores: `400 "Este video todavía no está listo."` (también si no existe), `400 "Escribí o dictá qué querés cambiar."`, `503 "La IA no está disponible en este servidor."`, `502 "No pude entender el pedido ahora. Probá de nuevo en un momento."`.

#### `POST /api/trabajos/{tid}/cambios/audio`
Nota de voz a texto (faster-whisper local). Cuerpo: los bytes del audio (hasta 25 MB). Respuesta: `{texto}` (hasta 1200). Errores: `404 no`, `413 "El audio es muy largo (máximo 10 minutos)."`, `400 "El audio llegó vacío."`, `400 "No se escucha nada en el audio."`, `502 "No pude escuchar el audio. Probá de nuevo o escribilo."`.

### 5.11 Recursos (Mis fotos y videos)

#### `GET /api/recursos`
`{items: [{id, tipo, nombre, album, etiqueta, estado, dur, orient, creado}], albumes, ocupado, tope, estilos}`. `tipo` es `foto` o `video`. `estado` de un recurso: `procesando`, `etiquetando`, `listo` o `error`. `tope` = 8 GB por dueño. `estilos` = estilos donde entran las fotos propias.

#### `POST /api/recursos/subir`
Un archivo por pedido. Cuerpo: los bytes. Query: `nombre`, `album`. Fotos `.jpg .jpeg .png .webp .heic .heif` (60 MB), videos `.mp4 .mov .m4v .webm` (2 GB). Respuesta: `{id, tipo, nombre, album, estado}`. Errores: `400` con el texto de la biblioteca (tipo, tope de 600 archivos, biblioteca llena), `413 "«nombre» pesa demasiado (máximo N MB)."`, `400 "«nombre» llegó vacío."`. A diferencia de `/api/subir`, esta ruta no responde `usar_subidas` a Business; ver código.

#### `POST /api/recursos/{rid}`
`rid` = `r` + 8 hex. Cuerpo: `{borrar: true}` o `{etiqueta?, album?}`. Respuesta: `{"ok": true}` o `{"ok": true, etiqueta, album}`. Errores: `404 no`, `400 datos`.

#### `GET /api/recursos/{rid}/archivo`
El archivo o su miniatura (`?mini=1`). `image/jpeg` o `video/mp4`. Error: `404` texto `no`.

### 5.12 Música

#### `GET /api/musica`
`{items: [{id, nombre, mb, t}]}`, de la más nueva a la más vieja.

#### `POST /api/musica/subir`
Cuerpo: los bytes. Query: `nombre` con extensión `.mp3 .m4a .wav .aac .ogg .flac`. Hasta 60 MB. Respuesta `{ok, id, nombre}`. Errores: `400 "Subí la música en mp3, m4a, wav, aac, ogg o flac."`, `413 "La música pesa más de 60 MB."`, `400 "El archivo de música llegó vacío."`.

#### `POST /api/musica/link`
Baja el audio de un link con yt-dlp. Apagado salvo `allow_music_download`. Cuerpo: `{url}`. Respuesta `{ok, id, nombre}`. Errores: `403` (apagado), `400` (link inválido, rechazado por `urlguard`, o no se pudo bajar: el texto dice el motivo), `501` (falta la pieza de yt-dlp fijada por el instalador).

#### `GET /api/musica/{mid}/archivo`
La canción. Error: `404` texto `no`.

#### `DELETE /api/musica/{mid}`
Respuesta `{"ok": true}`. Error: `404 "No encontré esa canción."`.

### 5.13 Archivos de salida

#### `GET /api/trabajos/{tid}/video`
El `final.mp4`. `Content-Disposition: inline`, o `attachment` con `?bajar=1`. Nombre `<nombre>-editado.mp4`. Error: `404` texto `no`.

#### `GET /api/trabajos/{tid}/portada`
JPEG de 360 px, del final, la vista previa o el crudo, en ese orden. Se genera una vez. Error: `404` texto `no`.

`previa` y `crudo`: §5.4.

### 5.14 Estáticos

- `GET /` y `Mount("/")`: la página propia del motor (`web/`). Solo si `serve_ui` está activo (§2).
- `GET /fuentes/…`: las fuentes OFL que trae el editor. Siempre se sirven, también en una compu emparejada.

## 6. Subidas en partes

Implementación: `subidas.py`. Una sesión es del dueño que la creó: otro dueño recibe `404 no`. Cada pedido que modifica algo (crear, cada `PUT`, terminar, `DELETE`) necesita su propio token firmado de Business, también para reintentar el mismo pedido (§2). Más contexto en [LOCAL_MODE.md §14](LOCAL_MODE.md).

### 6.1 Tipos

| `kind` | Extensiones | Tope | Mínimo | `params` aceptados |
|---|---|---|---|---|
| `video` | `.mp4 .mov .m4v .webm` | 4 GB | 10 000 B | `formato titulo cta revisar audio indicaciones sin_corte recursos transcripcion musica vol_musica subs` |
| `clips` | además `.mkv` | 8 GB | 10 000 B | `cuantos largo tema` |
| `music` | `.mp3 .m4a .wav .aac .ogg .flac` | 60 MB | 2000 B | ninguno |
| `resource` | fotos y videos de §5.11 | 60 MB foto, 2 GB video | 2000 B | `album` |

Los valores de `params` se guardan como texto: `true` → `"1"`, `false` → `"0"`, objetos y listas → JSON. Son las mismas opciones que la subida de un pedido toma en la query (§5.2).

### 6.2 Crear: `POST /api/subidas`

```json
{"kind": "video", "filename": "mi video.mp4", "size": 123456789, "sha256": "<64 hex>", "params": {"formato": "basica"}}
```

- `filename`: se queda solo el nombre sin carpetas, caracteres imprimibles, hasta 120.
- `size`: entero en bytes.
- `sha256`: obligatorio.
- En `video` se valida el estilo (`formato`) y que alcancen las fotos propias (`fotos`).
- Disco: `libre − lo reservado por otras sesiones ≥ size + 2 GB`.

Respuesta `201`:

```json
{"id": "<16 hex>", "kind": "video", "nombre": "mi video.mp4", "size": 123456789, "offset": 0,
 "parte_max": 16777216, "terminada": false, "vence": "AAAA-MM-DDTHH:MM:SSZ"}
```

`vence` = última actividad + 24 h. Errores: `datos`, `kind`, `extension`, `size`, `tope`, `sha256`, `params`, `formato`, `fotos`, `demasiadas`, `disco` (§4.1).

### 6.3 Parte: `PUT /api/subidas/{id}`

- Encabezados: `X-Upload-Offset: <bytes que el motor ya tiene>` y `Content-Length` (1 a 16 777 216).
- Cuerpo: los bytes tal cual (en el navegador, `Blob.slice`).
- La parte se escribe en el offset exacto. Si llega cortada, con bytes de más o falla el disco, el archivo vuelve a como estaba antes de esa parte.
- Una sola parte a la vez por sesión.

Respuesta `200`: `{"offset": <nuevo>, "size": <total>, "completa": bool}`. Errores: `terminada`, `ocupada`, `offset` (400 y 409), `largo`, `vacia`, `parte` (413 y 400), `excede`, `disco`, `no`. Casi todos traen `offset` para retomar.

### 6.4 Estado: `GET /api/subidas/{id}`

Respuesta: `{id, kind, nombre, size, offset, parte_max, terminada, vence, resultado?}`. Después de terminar, `offset` = `size` y `resultado` trae lo creado. Error: `404 no`.

### 6.5 Terminar: `POST /api/subidas/{id}/terminar`

Cuerpo opcional `{"sha256": "<64 hex>"}`; si viene, tiene que ser el de crear. El motor:

1. Comprueba `offset == size` (`409 tamano` si no; la sesión sigue).
2. Calcula el sha256 del archivo (`422 sha256` si no coincide; se borra la sesión).
3. Mira el contenedor con `ffprobe` (`422 formato` o `503 ffprobe`; se borra la sesión). Las fotos no pasan por ffprobe.
4. Entrega el archivo a la misma creación que la subida de un pedido.

Respuesta `200`: la sesión con `terminada: true` y `resultado`:

| `kind` | `resultado` |
|---|---|
| `video`, `clips` | El trabajo (§5.3) |
| `music` | `{ok, id, nombre}` |
| `resource` | `{id, tipo, nombre, album, estado}` |

Repetir «terminar» sobre una sesión ya terminada devuelve lo mismo sin crear nada dos veces. Errores: `no`, `ocupada`, `datos`, `sha256`, `tamano`, `formato`, `ffprobe`, `biblioteca`, `entrega`.

### 6.6 Cancelar: `DELETE /api/subidas/{id}`

Borra la sesión y lo subido. Respuesta `{"ok": true}`. Errores: `404 no`, `409 ocupada`.

### 6.7 Recorrido de la página

1. `POST /api/subidas` y guardar `id`.
2. `PUT` de partes de hasta `parte_max`, cada una con `X-Upload-Offset` = el `offset` que devolvió la anterior.
3. Si se corta la red o llega un `409 offset`: `GET /api/subidas/{id}` y seguir desde su `offset`.
4. `POST /api/subidas/{id}/terminar`.
5. Avance de la subida = `offset / size`. Después, el avance del trabajo sale de `progreso` (§5.3).

Una sesión sin actividad por 24 h se borra (al crear una sesión, cada 10 minutos como mucho, y cada 30 minutos en segundo plano).

## 7. Límites

| Qué | Valor | Dónde |
|---|---|---|
| Reel | 4 GB | `MAX_BYTES` |
| Video largo | 8 GB y 3 horas | `clips_largos.MAX_BYTES`, `MAX_SEG` |
| Parte de subida | 16 MB | `subidas.PARTE_MAX` |
| Sesiones abiertas por dueño | 8 | `subidas.MAX_ACTIVAS` |
| Música | 60 MB | `musica_subir`, `subidas._tope` |
| Nota de voz | 25 MB | `cambios_audio.MAX_AUDIO` |
| Foto / video de recursos | 60 MB / 2 GB | `recursos.MAX_FOTO`, `MAX_VIDEO` |
| Biblioteca por dueño | 600 archivos, 8 GB | `recursos.TOPE_ITEMS`, `TOPE_BYTES` |
| Token firmado | 4096 caracteres, 300 s de vida | `business_token` |

## 8. Fuentes del código

| Tema | Archivo |
|---|---|
| Tabla de rutas, Guardia, CORS, `serve_ui` | `servidor.py` (final del archivo) |
| Token firmado y anti-reenvío | `business_token.py` |
| Orígenes permitidos | `origenes.py` |
| `serve_ui`, `API_VERSION`, `token_ok` | `studio_home.py` |
| Subidas | `subidas.py` |
| Formatos propios | `formatos_propios.py` |
| YouTube | `youtube_pack.py` |
| Clips | `clips_largos.py` |
| Cambios con revisión | `cambios_audio.py` |
| Biblioteca de recursos | `recursos.py` |

## 9. Diferencias conocidas del código

Se anotan para que nadie las tome por contrato:

- Falta de fotos: `subidas.py` responde `400 {"error":"fotos", "mensaje": …}`. `POST /api/subir` y `otro-estilo` responden con el texto en `error`, sin el código.
- Las rutas sin `methods` en la tabla (`/api/sesion`, `/api/trabajos`, `/api/trabajos/{tid}`, `/frases`, `/portada`, `/video`, `/crudo`, `/previa`, `/api/clips/{tid}`, `/api/recursos`, `/api/musica`, archivos) aceptan cualquier método, porque el envoltorio `R` hace que Starlette las trate como apps ASGI.
- Para un trabajo que no existe, `cambios/borrador` y `clips/{tid}/elegir` responden `400` con texto, no `404`.
- `POST /api/carrusel` con `placas` que no es un número no se atrapa: ver código.
- Un `PermissionError` al procesar: desde el 2026-12-26 `error` lleva un texto fijo («La compu no dejó abrir o guardar un archivo del video…») y el texto del sistema, que puede nombrar una ruta, va solo a `detalle`, que no se publica.
