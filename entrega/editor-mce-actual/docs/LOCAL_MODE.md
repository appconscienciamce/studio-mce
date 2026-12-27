# Studio MCE en la compu de cada persona (modo local)

Decisión del 2026-12-23: el motor corre **solo en la computadora de cada persona** (Windows 10 o más nuevo, macOS; Linux también anda). Lo instala después un plugin de Claude Code que pide permiso en cada paso. No hay Docker ni servidor alojado. MCE Business (otra app) es el lado de identidad, proyectos y resultados; la persona maneja todo desde su propio Claude.

Este documento describe lo que hace el código de esta carpeta (`entrega/editor-mce-actual/`) en ese modo.

## 1. Qué corre acá y qué no

| Corre en la compu | Sale de la compu |
|---|---|
| Servidor local (Starlette) en `127.0.0.1`, la app web que abre el navegador, ffmpeg, la transcripción (faster-whisper + WhisperX), la detección de cara (MediaPipe), el limpiador de voz (DeepFilterNet), los 4 estilos base | Solo el **texto** (transcripción, pedidos) y las **fotos achicadas** que pide la IA, hacia MCE Business (sección 5). Los videos y los archivos terminados no se suben a ningún lado. |

## 2. Carpeta y estructura

`STUDIO_HOME` (variable de entorno) cambia la carpeta. Por defecto:

- Windows: `%LOCALAPPDATA%\StudioMCE`
- macOS: `~/Library/Application Support/StudioMCE`
- Linux: `~/.local/share/studio-mce`

```
STUDIO_HOME/
  config.json        ajustes (sección 4)
  editor/            servidor, web y fuentes          (de editor-mce-actual/, sin opt/, capcut/ ni tests/)
  creativos/         motor de video y scripts         (de editor-mce-actual/opt/creativos/)
  estudio-ia/        paquete: instalar.py, chequeo.py (de editor-mce-actual/opt/estudio-ia/)
  venv/              entorno de Python que crea el instalador
  herramientas/      deep-filter (limpiador de voz)
  modelos/hf/        modelos de voz, fijados por commit
  datos/             biblioteca, música, marca, carruseles y local_token
  trabajos/          una carpeta por video
```

Toda la lógica de rutas está en `studio_home.py`. No quedan rutas absolutas de servidor en el código.

## 3. Seguridad del servidor local

- Escucha **solo en `127.0.0.1`** (puerto 8800, `port` en `config.json` o `STUDIO_PORT`). Nunca en `0.0.0.0`.
- Todo lo que empieza con `/api/` pide `Authorization: Bearer <token>`, comparado en tiempo constante. **No hay token en la URL** (se sacó `?k=`): las fotos, videos y audios se piden con `fetch` y el encabezado, y la página les da una URL local `blob:`.
- El token es **uno por instalación**: 32 bytes al azar (`secrets.token_urlsafe`), se crea la primera vez que arranca el servidor y queda en `STUDIO_HOME/datos/local_token` (modo `600` en macOS y Linux; en Windows queda dentro del perfil del usuario). No es la llave `est_` de nadie y no sirve en MCE Business.
- Se rechaza cualquier `Host` que no sea `127.0.0.1` o `localhost` (defensa contra DNS rebinding).
- **CORS solo para MCE Business, con lista de orígenes.** `config.json` → `allowed_origins` (por defecto `https://business.conscienciamce.com`). Un pedido con `Origin` que no es la lista ni la propia página del motor (`http://127.0.0.1:<puerto>` / `localhost`) se rechaza con **403 antes de leer el cuerpo**, también si es un pedido «simple». Para un origen de la lista el motor responde con `Access-Control-Allow-Origin` = ese origen exacto (nunca `*`, nunca credenciales ni cookies), `Vary: Origin`, `Access-Control-Expose-Headers: Content-Disposition, Content-Range, Accept-Ranges` y `Access-Control-Allow-Private-Network: true`. El preflight (`OPTIONS`) se contesta sin token, solo para esos orígenes, y solo acepta los métodos `GET, POST, PUT, DELETE, OPTIONS` y los encabezados `Authorization, Content-Type, X-Upload-Offset, Range` (otro método o encabezado: 403). `http://localhost:3000` (servidor de desarrollo de Business) entra **solo** con `allow_dev_origin: true`. Las entradas mal formadas de la lista se descartan (solo `https://host[:puerto]`, sin ruta, sin `*`, sin `null`).
- **El token local no sirve para el navegador de Business.** Un pedido con `Origin` de Business y solo el token local responde 401 (con las cabeceras CORS para que la página lo lea); el navegador usa el token firmado de Business (sección 12). El token local queda para el CLI y el plugin (sin `Origin`) y para la página propia del motor.
- Cabeceras `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store` y una política CSP estricta (`default-src 'self'; connect-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'`; los scripts y estilos en línea siguen permitidos porque la página los usa). Los textos que vienen de archivos, formatos o respuestas de la IA se escapan antes de dibujarse.
- La página guarda el token en `sessionStorage` (se olvida al cerrar la pestaña).
- Se sacó la descarga `/descargar/windows`: el plugin instala.

## 4. Ajustes (`STUDIO_HOME/config.json`)

| Clave | Por defecto | Qué hace |
|---|---|---|
| `business_url` | `""` | Dirección de MCE Business. La escribe el paso de emparejado. |
| `device_token` | `""` | Token de **esta compu** para Business (`std_…`). La escribe `emparejar.py pair` (sección 13). Nunca viene en el código ni en variables de entorno. |
| `team_styles` | `false` | Habilita los estilos reservados al equipo (ninguno viene en esta entrega). Reemplaza la lista de nombres que estaba escrita en el servidor. |
| `allow_music_download` | `false` | Permite traer música desde un link (yt-dlp). Ver sección 7. |
| `enable_hyperframes` | `false` | Habilita los estilos animados. Ver sección 7. |
| `business_public_keys` | `[]` | Llaves públicas de firma de Business: `[{"kid":"…","ed25519_public":"<base64url, 32 bytes>"}]`. Las escribe el emparejado. **Vacía = ningún token del navegador entra** (falla cerrado). Para rotar, se listan las dos llaves con `kid` distinto y después se saca la vieja. |
| `device_id` | `""` | Id de **esta compu** en Business. Lo escribe el paso de emparejado. Si está vacío, `/api/version` dice `paired: false`. |
| `allowed_origins` | `["https://business.conscienciamce.com"]` | Orígenes web que pueden llamar al motor desde el navegador (sección 3). Reemplaza la lista por defecto. |
| `custom_business` | `false` | Lo escribe `pair --custom-business` después de que la persona confirma por teclado una dirección de Business que no es la de producción. Sin esto, el token solo viaja a `https://business.conscienciamce.com`; una `business_url` distinta en `config.json` se trata como compu sin emparejar. |
| `pre_pair` | `{}` | Cómo estaban `allowed_origins` y `allow_dev_origin` antes de emparejar; se restauran al desemparejar. No se edita a mano. |
| `allow_dev_origin` | `false` | Acepta también `http://localhost:3000`. Solo para desarrollar Business; nunca en una compu de uso real. |
| `port` | `8800` | Puerto local. |

El archivo se escribe con permisos de dueño donde el sistema lo permite. Las claves que no están en esta tabla se ignoran.

### Rutas públicas y de sesión

| Ruta | Token | Respuesta |
|---|---|---|
| `GET /api/version` | no (pasa por Host y Origin) | `{"app":"studio-mce","api":2,"version":"1.1.1","device_id":null\|"…","paired":bool}`. Con esto la página encuentra «su» compu y negocia versión (`api` sube cuando una ruta cambia de forma). |
| `GET /api/sesion` | sí | `{ok, api, version, formatos, subtitulos:{estilos,disponible}, capacidades:{clips,ia,subidas,previa,musica_link,animados,estilos_animados,fotos_minimas}, limites:{reel_bytes,clips_bytes,clips_segundos,parte_bytes}, espacio_libre_bytes}`. Reemplaza a `/api/entrar` para Business. |

## 5. Contrato del endpoint de IA (lo que MCE Business tiene que ofrecer)

Todas las llamadas de IA (planificar un estilo, textos para publicar, carruseles, describir fotos) van a **un solo endpoint**. Implementación en `ai_provider.py`; no existe ninguna otra ruta de IA ni clave de terceros.

```
POST {business_url}/api/studio/local/ai
Authorization: Bearer {device_token}
Content-Type: application/json

{
  "kind": "text" | "vision",
  "system": "instrucciones para el modelo",
  "messages": [{"role": "user", "content": "..."}],
  "max_tokens": 16000,
  "images": ["<base64 de un jpeg>", "..."]      // solo con kind = "vision"; sin prefijo data:
}

200 → { "text": "respuesta del modelo" }
```

- `text`: hasta 16000 tokens de salida, timeout del cliente 180 s. `vision`: hasta 400 tokens, de 1 a 3 imágenes jpeg achicadas a 768 px de lado, timeout 120 s.
- El cliente no elige modelo: lo decide Business.
- Errores que el cliente entiende: `401/403` (token desconocido o revocado: «Business no reconoce esta compu…»), `429` (límite de uso), `413`/`422` (pedido inválido), `5xx`. Cualquier otro código se muestra como «Business no pudo responder».
- El cliente **no sigue redirecciones**, exige `https://` (`http://` solo para `localhost`) y corta respuestas de más de 4 MB, para que el token nunca viaje a otro destino.
- Si la compu no está emparejada (`business_url` o `device_token` vacíos) los estilos con IA fallan con el mensaje **«Conectá Studio con Business desde Claude»**; los estilos sin IA siguen andando.

Recomendaciones para el lado de Business: un token por compu y por persona, revocable; límites de uso por token; no guardar el texto ni las imágenes más que lo necesario para facturar o depurar.

## 6. Dónde está cada token

| Token | Archivo | Para qué |
|---|---|---|
| Token local de la instalación | `STUDIO_HOME/datos/local_token` | Abrir `/api/` del servidor de esta compu. Lo pega la persona una vez en la página (o lo usa el plugin). |
| Token firmado de Business (navegador) | No se guarda: llega en cada pedido, dura 5 minutos | Abrir `/api/` desde `https://business.conscienciamce.com`. Lo emite Business para UNA compu (sección 12). |
| Token de la compu hacia Business | `STUDIO_HOME/config.json` → `device_token` | Llamar al endpoint de IA. Lo escribe `emparejar.py pair` (sección 13). |

Ninguno debe copiarse a mensajes, repos ni capturas.

## 7. Qué está apagado y por qué

| Función | Estado | Motivo |
|---|---|---|
| Generación de imágenes con IA (`gen_img.py`, `formatos_ia.imagenes`) | Eliminada. | Dependía de una cuenta de ApiMart de terceros (clave y gasto por imagen). |
| Estilos *Tarjetas de luz*, *Ilustración* y *Paneles* | Fuera de la lista. | Existían para mostrar imágenes generadas. Volver a prenderlos requiere que usen fotos de la biblioteca de la persona o del negocio. |
| *Básico con fotos* y *Cine con imágenes* | Andan, pero **solo con las fotos y videos de «Mis fotos y videos»** (los que sube la persona o el negocio). Sin biblioteca se comportan como *Básico* y *Cine*. | No se generan imágenes. |
| Estilos *Explicador* y *Paneles* (HyperFrames) | Prendidos solo en la compu donde la instalación pasó la prueba sin red (`animados.py instalar`, que deja `enable_hyperframes: true`). | El navegador de HyperFrames (chrome-headless-shell 152.0.7977.30) se baja una vez, en la instalación, y se compara con el sha256 de su plataforma en `pins.py`; si no coincide, o la plataforma no tiene uno, quedan apagados. GSAP 3.12.5 va copiado en `vendor/gsap` con su licencia estándar gratuita. Durante un render nada sale a internet (S-055, S-060). |
| Música desde un link (yt-dlp) | Apagado: `allow_music_download: false`. La pantalla oculta la opción. | Bajar audio de YouTube, Instagram o TikTok puede ir contra sus condiciones de uso. Si alguien lo prende, es bajo su responsabilidad; se ofrece subir el archivo. Para prenderlo hay que instalar a propósito `instalar.py --musica-link` (yt-dlp fijado con hashes; el servidor **no** usa un yt-dlp del PATH ni otra versión) y el link tiene que ser público: se rechazan direcciones internas, usuario y contraseña en el link y puertos raros. |
| Transcripción con CapCut (`capcut/`, `transcripcion.py`) | El código queda en el repo pero **no se instala** (`NOT_INSTALLED` en `studio_home.py`) y `servidor.CAPCUT = False`. | Maneja la app de escritorio de CapCut con el mouse y el teclado, solo en Windows. |
| Diarización (separar hablantes) | Nunca se llama. | Los modelos de pyannote para diarizar son restringidos (acceso con condiciones) y de licencia dudosa. Hay un test que falla si aparece `DiarizationPipeline`, `use_auth_token` o `HF_TOKEN`. |
| Llaves `est_`, `llaves.json`, licencias por compu, `/descargar/windows`, pantalla de llave de ApiMart | Eliminados. | El acceso es el token de la instalación y la identidad es MCE Business. |

## 8. Modelos que se cargan

Todos se descargan una sola vez al instalar, **fijados por commit**, dentro de `STUDIO_HOME/modelos/hf/`. Las herramientas del motor corren con `HF_HUB_OFFLINE=1` y sin telemetría de Hugging Face, así que no bajan nada mientras se edita (el servidor fuerza `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE` y `HF_DATASETS_OFFLINE` en `1` aunque el entorno diga otra cosa). Lo único más que el alineador de WhisperX bajaba solo en tiempo de uso era el tokenizador de frases `punkt_tab` de NLTK (desde GitHub): ahora lo baja el instalador, verificado por SHA-256, a `modelos/nltk_data/` (`NLTK_DATA`).

| Qué | Modelo | Licencia (según su ficha) |
|---|---|---|
| Transcripción | `Systran/faster-whisper-medium` y `…-small` (faster-whisper + CTranslate2) | MIT |
| Alineación palabra por palabra | `jonatasgrosman/wav2vec2-large-xlsr-53-spanish` | Apache-2.0 |
| Detección de pausas (VAD) | Punto de control de pyannote que **viene dentro del paquete WhisperX** (`assets/pytorch_model.bin`). No se baja ni se pide token (revisado en el código de whisperx 3.8.6: el VAD de pyannote carga ese archivo local; el VAD alternativo Silero sí haría `torch.hub.load` desde GitHub y por eso no se usa). | **A verificar** antes de distribuir (es de pyannote, aparte del código de WhisperX, que es BSD-2). Alternativa: VAD de faster-whisper (Silero, MIT). |
| Cara | MediaPipe `face_landmarker.task` v1 (en el repo, SHA-256 `64184e22…c9ff`) | Apache-2.0 |
| Limpieza de voz | DeepFilterNet 0.5.6, binario oficial por sistema, verificado con SHA-256 | MIT o Apache-2.0 (a elección) |

`pyannote-audio` se instala porque WhisperX lo exige como dependencia, pero **la diarización no se carga**.

## 9. Licencias de lo que viaja con el código

| Pieza | Dónde | Licencia | Nota |
|---|---|---|---|
| DeepFilterNet (binario Linux musl) | `opt/creativos/audio/deep-filter` | MIT o Apache-2.0 | Es el mismo binario del release 0.5.6 (mismo SHA-256 que figura en `instalar.py`). Windows y macOS se bajan verificados. |
| MediaPipe face_landmarker | `opt/creativos/edicion/modelos/` | Apache-2.0 | |
| Tipografías | `extras/fuentes/` y `opt/estudio-ia/paquete/fuentes/` | SIL OFL 1.1 (Anton, Bebas Neue, Cinzel, DM Serif Display, Instrument Serif, Inter, Montserrat, Nunito, Playfair Display, Poppins, TikTok Sans) | TikTok Sans volvió como versión oficial 4.000 con su `OFL.txt` y sha256 fijados (ver `extras/fuentes/LEEME.md`); la usan el gancho de Cine y la letra «Redes» de los subtítulos. Cada familia tiene su aviso en `extras/fuentes/OFL-<Familia>.txt`. La app no pide fuentes a Google: las sirve desde `/fuentes/` y las copia junto a cada composición animada. |
| GSAP 3.12.5 | `opt/creativos/vendor/gsap/` | GreenSock «standard no-charge» | Solo lo usan los estilos animados (se prenden cuando su prueba pasa en esa compu). Ver sección 7. |
| ffmpeg 9.1 | `STUDIO_HOME/motor/assets/ffmpeg-*` | GPL (por libx264) | Lo baja y verifica el instalador del motor (sha256 fijado en `engine/studio_engine/assets.py`); el editor lo pone primero en el PATH y lo usa **como proceso aparte**. |
| Node 22.24.0, HyperFrames 0.9.61, chrome-headless-shell 152.0.7977.30 | `STUDIO_HOME/herramientas/` | MIT, Apache-2.0, BSD-3-Clause | Los baja el instalador con sha256 fijado (Node), `npm ci` del lock (HyperFrames) y el digest que fija HyperFrames (navegador). Nada se baja durante un trabajo. |
| Efectos de sonido | `opt/creativos/anunciante-supremo/public/sfx/`, `…/e3/proy/assets/sfx/` | Propios | Sintetizados con ffmpeg. |
| `cryptography` 51.0.1 (48.0.1 en Mac Intel) (verificación Ed25519) | `requisitos/studio-local.in`, `lock-cpu.txt` (con hashes) | Apache-2.0 o BSD-3-Clause (a elección) | Solo se usa `Ed25519PublicKey.verify`. Sin esta librería el motor no puede verificar nada y **rechaza** todo token de Business. Licencia tomada del proyecto, sin revisión legal. |
| Librerías de Python (faster-whisper MIT con su VAD Silero MIT, ctranslate2 MIT, onnxruntime MIT, mediapipe y opencv-python-headless Apache-2.0, numpy BSD, Pillow HPND, Starlette y uvicorn BSD-3, cryptography Apache-2.0 o BSD-3). Sin WhisperX, torch ni pyannote desde S-046 | Las instala `instalar.py` con versión exacta y sha256 (`lock-cpu.txt`, `--no-deps`). | Según cada paquete | Licencias tomadas de cada proyecto, sin revisión legal. |

## 10. Instalar y revisar

Sin permisos de administrador, con un comando (`install/install.sh` en macOS y Linux, `install/install.ps1` en Windows).
Desde una carpeta del Release ya verificada (lo que hace el plugin) o desde un clon:

```
STUDIO_SOURCE=<carpeta editor-mce-actual> sh <carpeta editor-mce-actual>/install/install.sh
python STUDIO_HOME/estudio-ia/paquete/chequeo.py              # revisa todo y el estado del emparejado
```

Instala studio-engine con su Python 3.12 privado, el ffmpeg fijado y sus modelos; el editor con `--require-hashes`;
Node 22.24.0 y los estilos animados; y deja el editor andando en 127.0.0.1:8800. Sin `STUDIO_SOURCE` baja el Release
que tiene fijado y lo compara con su sha256. `instalar.py` solo (`opt/estudio-ia/paquete/instalar.py`) es un paso de ese
instalador y necesita el motor ya instalado.

Tests (no tocan la red ni la carpeta real): `STUDIO_HOME=<carpeta temporal> python -m unittest discover -s tests`.

## 11. Límites conocidos

- Las vistas previas del video original (revisar el corte, elegir clips) se bajan completas como `blob:` al tocar «escuchar»: con originales de varios GB conviene una cookie `HttpOnly; SameSite=Strict` solo para medios, o un proxy de vista previa liviana.
- «Cancelar» mata el árbol de procesos del video (`taskkill /T /F` en Windows, `killpg` en macOS y Linux; ver `jobprocs.py`). Solo conoce los procesos que lanzó el servidor que sigue vivo: si se reinicia a mitad de un video, esos procesos no se pueden cancelar.
- Pesos de fuente que no vienen incluidos (por ejemplo Montserrat 500/700, Poppins 400/700, DM Mono, JetBrains Mono, tipografías propias de una marca) caen en la fuente más cercana o en la genérica del sistema.
- Los paquetes de Python se instalan desde `requisitos/lock-cpu.txt` o `lock-gpu.txt` con `--require-hashes` (y `pip.lock` fija pip). Se generaron para Python 3.12 con `uv pip compile --universal --generate-hashes` y **no se probó instalarlos de punta a punta** en esta entrega. Para regenerarlos: `uv pip compile requisitos/studio-local.in --universal --python-version 3.12 --generate-hashes --no-header --index-url https://pypi.org/simple --extra-index-url https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match -o requisitos/lock-cpu.txt` (y `/cu128` para `lock-gpu.txt`). `requisitos/requirements-*.txt` son versiones anteriores sin uso.
- Por pedido a la IA: máximo 8 imágenes y 4 MB (el límite de cuerpo de Vercel); si no, el cliente avisa sin enviar nada.
- El render de los estilos animados, la instalación completa y el emparejado no se probaron en esta entrega.

## 12. Token firmado de Business (navegador → motor)

El navegador no guarda ningún secreto largo: Business le da, por pedido de la persona, un token que dura 5 minutos y sirve para **una sola compu**. El motor lo verifica con la llave pública que guardó al emparejarse (`business_public_keys`). Implementación: `business_token.py` y `Guardia._autenticar_negocio` en `servidor.py`.

**Formato:** JWS compacto, `alg: EdDSA` (Ed25519), cabecera con `kid`. Se acepta solo `EdDSA` (nada de `none`, `HS256` ni otro; `crit` y `b64:false` se rechazan). Máximo 4 KB.

| Claim | Qué exige el motor |
|---|---|
| `iss` | Uno de los orígenes permitidos (`allowed_origins`). |
| `aud` | Exactamente `studio-engine:<device_id>` (texto, no lista): un token vale para UNA compu. Sin `device_id` guardado no entra nada. |
| `sub`, `org` | Texto de 1 a 64 caracteres `[A-Za-z0-9_-]` (persona, organización). |
| `wsp` | Negocio; define el dueño de los datos y el nombre de su carpeta. **Solo minúsculas, números y guion `[a-z0-9-]{1,64}`** (los ids de Business tienen que ser UUID en minúsculas): en un disco que no distingue mayúsculas dos negocios no pueden caer en la misma carpeta. |
| `scp` | Texto de permisos separados por espacio. **Tiene que incluir `studio`** (Business lo emite en cada token; si falta, 401). El resto (`jobs:rw media:r library:rw`) se guarda y todavía no recorta. |
| `iat`, `exp` | Enteros, `0 < exp − iat ≤ 300`. Se acepta un reloj corrido de ±60 s. |
| `jti` | 16 a 64 caracteres `[A-Za-z0-9_-]`. |

**Orden de verificación:** tamaño → formato → `alg` → `kid` conocido → firma → recién ahí los claims. Cualquier falla es **401** igual para todas (la página no se entera del motivo).

**Reenvío (replay):** `GET`/`HEAD` reusan el token (la página consulta el avance cada 2 s). Para `POST`/`PUT`/`DELETE` el motor guarda `(jti, huella del pedido)` hasta el vencimiento y rechaza (401) el **mismo pedido repetido con el mismo token**; la huella es método + ruta + query + `X-Upload-Offset` + `Content-Length` (el cuerpo no entra porque las subidas van en streaming de varios GB). Otro pedido con el mismo token pasa. **Decisión: Business emite un token por cada pedido que modifica algo** (`POST`/`PUT`/`DELETE`), y para reintentar un pedido idéntico también pide uno nuevo. La memoria es solo del proceso y está acotada (5 000 entradas por negocio, 50 000 en total; se limpia cada 15 s, no en cada pedido); como solo se anotan tokens con firma válida, no se llena con basura.

**Datos por negocio:** el dueño es `w-<wsp>`; el CLI/plugin y la página propia del motor son `local`. Trabajos (`dueno`), música, fotos y videos, marcas, formatos y carruseles se filtran por dueño, así que un negocio no ve ni toca lo de otro ni lo local (un trabajo ajeno responde como inexistente). Una persona con dos negocios tiene dos espacios separados. No hace falta mover los datos viejos: ya son de `local`.

**Pedidos raros:** un `Origin`, `Authorization` o `Host` repetido es 400. Un trabajo de otro negocio responde 404 (igual que uno que no existe). `GET /api/ajustes` no muestra rutas locales (`home`) a una sesión de negocio. Los ids de música y de fotos se validan con una expresión estricta y el archivo resuelto tiene que quedar dentro de la carpeta del dueño.

**Rotación y revocación de llaves:** el motor acepta cualquier `kid` de la lista, y cada `kid` solo vale con su propia llave. Sacar un `kid` de la lista lo deja sin efecto al instante (la configuración se relee al cambiar `config.json`).

## 13. Emparejar esta compu con Business

La persona genera un código en Business (Studio > Computadora): 10 letras y números que se muestran como `XXXXX-XXXXX`, valen 10 minutos y se usan una sola vez. Después, en esta compu (el plugin de Claude lo corre pidiendo permiso):

```
python STUDIO_HOME/editor/emparejar.py pair XXXXX-XXXXX                 # emparejar con el Business de producción
python STUDIO_HOME/editor/emparejar.py pair                             # sin código: lo pide por teclado
python STUDIO_HOME/editor/emparejar.py pair XXXXX-XXXXX --name "Mi compu"   # con un nombre propio
python STUDIO_HOME/editor/emparejar.py status                           # ver el estado local
python STUDIO_HOME/editor/emparejar.py status --check                   # y preguntarle a Business
python STUDIO_HOME/editor/emparejar.py unpair                           # olvidar el emparejado en esta compu
```

- `pair` llama a `POST /api/studio/local/pair` y guarda en `config.json`: `business_url`, `device_id`, `device_token`, `business_public_keys` y `allowed_origins` (queda solo el origen de Business). **Nunca imprime ni registra el token.** El código no distingue mayúsculas, espacios ni el guion. Cualquier error del código (vencido, usado, mal escrito) se ve igual.
- **Solo el Business de producción.** Cualquier otra dirección exige `--business <https://…> --custom-business` **y** una confirmación escrita en una terminal (se imprime el host y hay que tipearlo igual); sin terminal interactiva se rechaza. Es lo que impide que un código y un token terminen en un sitio ajeno. El guardado marca `custom_business: true`, y solo así se usa esa dirección: `check_device`, el cliente de IA y `status` ignoran (como «sin emparejar») cualquier `business_url` que no sea la de producción sin esa marca. `http://localhost` solo con `--dev` y solo si `allow_dev_origin` está en `true` (lo escribe `pair --dev`).
- **Emisor (`iss`) de los tokens del navegador:** sale de `allowed_origins` (`origenes.allowed`), no de `business_url`. `pair` lo deja en el único origen emparejado y el desemparejado devuelve la lista que la persona tenía antes (`pre_pair`). Un token con otro `iss` (por ejemplo el de producción cuando se emparejó con un host propio, o al revés) se rechaza; hay pruebas de los dos casos.
- Emparejar sobre una compu ya emparejada avisa: el emparejado anterior sigue vivo en Business, hay que revocar la compu vieja en Studio > Computadora.
- Todo cambio de `config.json` se hace con un candado del sistema (archivo `config.lock`) y se escribe a un archivo temporal único (`mkstemp`, permisos de dueño, `fsync`, `os.replace`), así la línea de comandos y el servidor no se pisan. En Windows, `status` avisa si `STUDIO_HOME` quedó fuera del perfil del usuario (otras cuentas podrían leer el token).
- Cada pedido a Business tiene un tope total de 30 s (además del tiempo por lectura).
- Si Studio está apagado en Business, `pair` dice que todavía no está habilitado (la ruta responde 404); si Business está mal configurado responde 503 y se pide reintentar.
- **Revisión automática:** el servidor consulta `GET /api/studio/local/device` al arrancar y cada 10 minutos. `401` **dos veces seguidas con 60 s de diferencia** (compu revocada, desconocida o su dueña/o perdió el acceso; un solo 401 no cambia nada) → se borran el token, el `device_id` y las llaves y la compu queda sin emparejar (ningún token del navegador entra). Si responde `200`, también se actualizan las llaves desde `GET /api/studio/local/keys`, así se sigue una rotación (una llave que Business saca de la lista deja de valer). `404`, `5xx` o sin conexión no cambian nada: se reintenta a los 10 minutos. El registro no incluye secretos.
- `unpair` borra el emparejado solo en esta compu. **Business no tiene una ruta para revocar con el token de la compu**: para cortarla del todo, un owner/admin (o la misma persona) la revoca desde Studio > Computadora en Business.
- Pedidos de IA: el token va como `Authorization: Bearer std_…` a `/api/studio/local/ai`, con `X-Studio-Workspace` cuando se indica el negocio, y el cuerpo no puede pasar de 4 MB. `402` (sin saldo de IA) y `423` (términos sin aceptar) tienen mensaje propio.

## 14. Subidas en partes, vista previa liviana y avance (navegador → motor)

Una página de Business no manda un video de varios GB en un solo pedido ni puede retomarlo si se corta la conexión: lo sube en **partes de hasta 16 MB** dentro de una *sesión de subida*. Implementación: `subidas.py` (rutas) y `servidor.py` (`crear_reel`, `hacer_previa`, `previa`, `progreso`).

**Una página de Business no puede usar `POST /api/subir` ni `POST /api/clips/subir`** (responden `400 {"error":"usar_subidas"}`); esas rutas quedan solo para el token local (CLI/plugin y la página propia del motor).

### Rutas

| Ruta | Qué hace | Respuestas |
|---|---|---|
| `POST /api/subidas` | Crea la sesión. Cuerpo JSON: `{"kind":"video"\|"clips"\|"music"\|"resource","filename":"mi video.mp4","size":123456,"sha256":"<64 hex, obligatorio>","params":{...}}` | `201 {id, kind, nombre, size, offset:0, parte_max, terminada:false, vence}`. `400` (tipo, extensión, tamaño, opción desconocida, estilo inexistente), `413 tope` (más que el máximo del tipo), `429 demasiadas` (8 sesiones abiertas por negocio), `507 disco` |
| `PUT /api/subidas/{id}` | Escribe **una parte**. Encabezados: `X-Upload-Offset: <bytes que el motor ya tiene>` y `Content-Length` (obligatorio, ≤ 16 MB). Cuerpo: los bytes tal cual | `200 {offset, size, completa}`. `409 {error:"offset", offset}` si no empieza donde quedó el archivo (no se escribe nada). `400` parte vacía o cortada, `411` sin `Content-Length`, `413` parte de más de 16 MB o que se pasa del tamaño declarado, `507` sin espacio, `404` |
| `GET /api/subidas/{id}` | Dónde retomar: `{offset, size, terminada, vence, resultado?}` | `200`, `404` |
| `POST /api/subidas/{id}/terminar` | Cuerpo opcional `{"sha256": "..."}` (si viene tiene que ser el mismo de crear). Comprueba que `offset == size`, que el sha256 del archivo coincida y que sea de verdad un contenedor del tipo (ver abajo); después entrega el archivo a la **misma creación de trabajo** que la subida de un pedido | `200 {terminada:true, resultado}` (`resultado` = el trabajo, igual que antes). `409 tamano` si faltan partes (la sesión sigue), `422 sha256` (el archivo llegó dañado: se borra la sesión), `422 formato` (no es un video/audio válido del tipo: se borra la sesión), `500 entrega` (falló crear el trabajo: el archivo vuelve a su lugar y se puede pedir terminar de nuevo), `409 ocupada` (otro «terminar» o una parte está en curso). Repetirlo después de terminar devuelve el mismo `resultado` sin crear otro trabajo |
| `DELETE /api/subidas/{id}` | Cancela y borra lo subido | `200`, `404`, `409` si hay una parte en camino |

**Tipos y tope** (el mismo que la subida de un pedido): `video` → reel (.mp4 .mov .m4v .webm, 4 GB); `clips` → video largo (además .mkv, 8 GB); `music` → canción (60 MB); `resource` → foto (60 MB) o video (2 GB) de Mis fotos y videos. `params` acepta solo las opciones de ese tipo (las mismas que antes iban en la query): `video` = `formato titulo cta revisar audio indicaciones sin_corte recursos transcripcion musica vol_musica subs`; `clips` = `cuantos largo tema`; `resource` = `album`; `music` = ninguna. Los valores se mandan como texto (`"1"`/`"0"`); `subs` puede ser un objeto.

### Un token por parte
El motor guarda `(jti, huella)` de cada pedido que modifica algo y la huella es **método + ruta + query + `X-Upload-Offset` + `Content-Length`** (§12). Por eso **cada `PUT` de una parte necesita su propio token firmado**, igual que `POST` de crear y de terminar y que `DELETE`; y reintentar la misma parte (mismo offset, mismo largo) también pide un token nuevo, si no el motor lo ve como un reenvío y responde `401`. `GET` de la sesión reutiliza el token.

### Cómo se sube (guía para el cliente)
1. `POST /api/subidas` → guardar `id`. 2. Partes de 16 MB con `fetch` (cuerpo `Blob.slice`), `X-Upload-Offset` = lo que devolvió la parte anterior (`offset`). 3. Si se corta la red o hay `409`: `GET /api/subidas/{id}` y seguir desde su `offset`. 4. `POST …/terminar`. Mientras se sube, el avance sale de `offset / size`.

### Seguridad de las subidas
- **El `sha256` es obligatorio al crear** (64 hexadecimales) y se verifica al terminar.
- **El archivo tiene que ser lo que dice ser.** Al terminar, `ffprobe` (solo protocolo `file`) mira el contenedor: `video`/`clips` y videos de `resource` solo aceptan mov/mp4/matroska/webm; `music`, mp3/wav/m4a/ogg/flac/aac. Una lista HLS o un guion renombrado a `.mp4` se rechaza (`422 formato`) antes de que ninguna otra herramienta lo abra. Las fotos las decodifica Pillow, nunca ffmpeg. Además, **toda llamada a ffmpeg/ffprobe del motor sobre un archivo de la persona lleva `-protocol_whitelist file`** (no sigue `http:`, `concat:` ni listas que apunten a otros archivos).
- Un solo «terminar» a la vez por sesión (se marca ocupada antes de cualquier espera). Las partes se escriben fuera del bucle de eventos.
- Los pasos de ffmpeg sobre archivos de la persona tienen un tope de tiempo (vista previa: `max(10 min, 2 × duración)`; limpieza de audio: `max(15 min, 3 × duración)`) y, si lo pasan, se mata el proceso y sus hijos.
- Un pedido con más de un rango en `Range` (una coma) se rechaza con `416`.
- Cada sesión es del dueño de los datos (`local` o `w-<negocio>`): el id de otro negocio responde `404` en todas las rutas. El id es `[a-f0-9]{16}` y se valida estricto.
- Las partes se guardan en `STUDIO_HOME/subidas/<dueño>/<id>.parte`, una carpeta que ninguna ruta sirve. El nombre del archivo que manda la página nunca arma una ruta: se queda solo con el nombre sin carpetas y la extensión se revisa contra la lista del tipo.
- Antes de aceptar una sesión se comprueba el disco libre: `libre − lo que ya prometieron las otras sesiones abiertas ≥ tamaño + 2 GB`; si no, `507` con `libre_bytes` y `necesario_bytes`. Cada parte vuelve a comprobar que sobren 256 MB.
- Una parte que se corta a la mitad (o que trae más bytes que su `Content-Length`) se descarta entera: el archivo queda como estaba antes de esa parte.
- Una sesión sin actividad por 24 h se borra (al crear una nueva y cada 30 minutos en el servidor).

### Vista previa liviana
Al terminar de escuchar el video el motor genera `previa.mp4` junto al crudo: H.264 + AAC mono, lado corto de 480 px (nunca agranda), `-crf 32` con tope de 700 kbps, `+faststart` (ffmpeg con lista de argumentos, sin shell). Si falla no frena el trabajo (la página sigue sin vista previa). También se genera para el video largo de «Clips».
- `GET /api/trabajos/{id}/previa` → `video/mp4`, con **`Range`** (`206` y `Content-Range`), dueño estricto (`404` para otro negocio). Mientras no exista responde `404 {"error":"previa_pendiente"}`: la página reintenta cada 2 s mientras el trabajo está en «Escuchando el video». La página la baja con `fetch` y la reproduce como `blob:`; nunca descarga el original de varios GB.
- CORS: se aceptan `Range` en el preflight y se exponen `Content-Range` y `Accept-Ranges`.
- **Cómo pedirla:** con `fetch`, un token firmado nuevo y `Range` (`bytes=0-` o por partes), y reproducirla desde una URL `blob:`. No se usa un `<video src="…/previa">` pelado: un elemento de video no puede mandar el token.
- La portada (`GET /api/trabajos/{id}/portada`, JPEG de 360 px) se saca del final, de la vista previa o del crudo, en ese orden.

### Avance
`GET /api/trabajos/{id}` (y cada elemento de `GET /api/trabajos`) trae `progreso`, pensado para consultar cada 2 s: `{"etapa":"Escuchando el video","paso":1,"de":5,"porcentaje":30,"mensaje":""}`. El porcentaje es por etapa (el motor no sabe cuánto va a tardar cada una), nunca pasa de 99 hasta `listo`, y `mensaje` es el aviso, el error o una línea corta («En la fila (lugar 2)», «Esperando que revises el corte»), de 300 caracteres como máximo. **Nunca se devuelve el registro** (`registro.txt`) ni el detalle técnico del error.

### El negocio en las llamadas de IA
El trabajo guarda el `wsp` del token verificado con el que se creó (y sus derivados lo heredan). Cuando el trabajo corre, cada llamada a `/api/studio/local/ai` lleva `X-Studio-Workspace: <wsp>`; también las de una ruta como `textos` o `carrusel` (salen con el negocio del token de ese pedido) y la descripción de las fotos de Mis fotos y videos (sale con el negocio dueño de la biblioteca). Un trabajo local (CLI/plugin) no manda el encabezado. Es una variable de contexto (`formatos_ia.WORKSPACE`), no una global: el trabajo y los pedidos corren a la vez sin pisarse.

### Versión del contrato
`api` pasó de **1 a 2** (`GET /api/version` y `GET /api/sesion`): la subida de un solo pedido de un video o un video largo (`POST /api/subir`, `POST /api/clips/subir`) ahora responde `400 usar_subidas` a una página de Business. Las demás rutas no cambian de forma; las nuevas (`/api/subidas`, `/previa`, `progreso`) se suman. Una página que necesite subidas en partes tiene que pedir `api >= 2`.
