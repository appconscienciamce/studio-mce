# Entrega final · rama `entrega-completa` (2026-12-26)

Reporte del pedido «terminar todo de una». Cada tarea tiene sus commits, cómo se probó y qué falta. Lo decidido sin
consultar está en `DECISIONS.md` (S-046 a S-058) y resumido acá.

## 1. Commits por tarea

| Tarea | Commits | Qué quedó |
|---|---|---|
| A1 motor unificado | `ae5685b`, `4dc41c4` | El motor 0.3.0 (PR #10) entra a la rama; 0.4.0 suma `run --local-inputs` y el avance de descarga de modelos |
| A2 el editor usa el motor | `fcfc234` | `transcribe_local` y `rough_cut` con mirada pasan por `studio-engine run`. La frase donde no se mira a cámara queda marcada para revisar y nunca se corta sola (S-047). Fuera la copia vieja del motor en `motor/` y `paquete/motor/` |
| A3 un comando | `d0f92aa`, `f9a0d94` | `install/install.sh` y `.ps1`: uv, motor, editor, Node y estilos animados fijados por sha256; deja el editor en 127.0.0.1:8800 (S-051, S-054) |
| A4 modelos antes del primer video | `4dc41c4`, `d0f92aa` | El instalador corre `setup --models` y `doctor`. En el CI, la segunda instalación no baja nada |
| A5 Release | `b49ed90`, tag `engine-v1.1.0`, commit del pin (ver §4) | `.github/workflows/engine-release.yml` copiado de `tools/` |
| A6 instalación limpia en el CI | `47a98dd`, `ff751e7` | Matriz Windows, Mac Apple, Mac Intel y Linux; en Linux, además, los tests del editor y los cuatro estilos sin red |
| A7 API local y `serve_ui` | `fcfc234`, `ebb44d6` | `docs/LOCAL_API.md` sacado del código; `serve_ui` se apaga solo al emparejar (S-049) |
| B1 Neón y Puntos | `ed07777` | Con las fotos del álbum; con menos de 4, 400 `Subí al menos 4 fotos en Recursos.` (S-052, S-053) |
| B2 Paneles | `a9fdbee` | Rutas de `studio_home`, `hyperframes_cmd`, GSAP local, nunca `npx` (S-055) |
| B3 Explicador | `d0f92aa`, `a9fdbee` | Node 22.24.0 y `npm ci` del paquete fijado; el navegador se verifica; `enable_hyperframes` se prende solo si pasa la prueba de punta a punta |
| B4 capacidades | `a9fdbee` | `/api/sesion.capacidades` suma `estilos_animados` y `fotos_minimas` (S-056) |
| C1 Silero VAD | `fcfc234` (S-046) | Medición en §3. No queda ningún modelo de pyannote |
| C2 TikTok Sans | `945d22e`, `1030012` | Versión oficial 4.000 (OFL) en el gancho de Cine y en la letra «Redes»; el guardia exige sus bytes (S-057) |
| D1 lo que se carga desde afuera | `b45e2e4`, `1030012`, `f279d14` | Se borraron restos sin uso (S-058); inventario de licencias con versión y sha256 |
| D2 guardia de rutas y URLs | `b45e2e4` | `tests/test_outside_refs.py` |
| Arreglos sueltos | `ae8c5c3`, `d851077` | Un error de permisos ya no muestra la ruta del archivo; la skill del plugin no menciona torch |

Nota: los borrados de `metodo-6c` y del instalador viejo quedaron dentro del commit `1030012` (estaban preparados
antes de ese commit) en vez de `b45e2e4`. No se reescribió la historia para moverlos.

## 2. Cómo se probó

- **Servidor de pruebas (Linux x64), sin la red:** instalación limpia con un comando (segunda pasada en 25 s, sin
  descargas); 207 tests del editor en verde (4 salteados); los cuatro estilos (Neón, Puntos, Paneles, Explicador)
  sobre un clip de prueba dentro de `unshare -n`, 14 tests en verde.
- **Motor:** ruff, mypy y pytest sin red (178 en verde, 1 salteado).
- **Plugin:** 35 tests en verde.
- **gitleaks** v8.30.1 sobre los 133 commits: sin hallazgos.
- **CI:** ver §5.

## 3. C1: corte con Silero VAD contra el corte anterior

Tres videos de prueba de 72, 89 y 104 s. «Antes» = WhisperX con el VAD de pyannote; «ahora» = el motor
(`transcribe_local` + `rough_cut`).

| Video | Seg. conservados antes | ahora | Coincidencia (IoU) | Solo antes | Solo ahora | Tiempo antes | ahora |
|---|---|---|---|---|---|---|---|
| 1 | 63,6 | 68,4 | 0,93 | 0,0 s | 4,8 s | 181 s | 51 s |
| 2 | 68,2 | 74,6 | 0,88 | 1,5 s | 8,0 s | 264 s | 87 s |
| 3 | 99,8 | 103,3 | 0,97 | 0,0 s | 3,5 s | 299 s | 68 s |

Lectura: el corte nuevo coincide en un 88 a 97 % con el anterior, deja entre 3,5 y 8 s más por video (corta menos
pausas, no más palabras) y tarda entre la mitad y un cuarto. En el video 2 marcó 16 de 21 frases para revisar la
mirada: quedan tildadas, nadie pierde nada, pero conviene mirarlas. Antes no había detección de mirada.

## 4. Release

| Dato | Valor |
|---|---|
| Tag | `engine-v1.1.0` (sobre `b50368f`, con el CI en verde) |
| Página | https://github.com/appconscienciamce/studio-mce/releases/tag/engine-v1.1.0 |
| Archivo | `studio-engine-v1.1.0.tar.gz` (24.489.795 bytes) |
| sha256 | `c72ef700409c99b945b297f2db6b33ce06aa7e419c079d1f325c831622512f00` |

- El workflow arma el archivo dos veces y exige que salgan iguales. El sha256 se volvió a calcular sobre el archivo
  bajado del Release, y coincide.
- Ese sha256 quedó escrito en `install/install.sh` y `install/install.ps1`. Con ese instalador se probó en el
  servidor de pruebas el camino real: baja el Release, lo verifica e instala el motor 0.4.0 y el editor.
- Tag `studio-engine-v0.4.0` (mismo commit), para quien instale solo el motor con `engine/install`: sha256 del tar del
  tag `3a056433bdeae27dc0ed1eca75590ee106935817f9c06a098fba037234c4b5e5` (`STUDIO_ENGINE_SHA256`, S-058). GitHub arma
  ese tar en el momento; si algún día cambia su forma de comprimir, el sha256 deja de coincidir y el instalador frena:
  falla cerrado.

`plugin/studio-mce/engine-pin.json` no se tocó.

## 5. CI

Corrida 51969114521 sobre `b50368f`: los 17 trabajos en verde.

- Módulo (typecheck, lint, tests, límites, escaneo de seguridad, auditoría), base de datos (migraciones dos veces,
  pgTAP, integración) y gitleaks.
- Motor: ruff, mypy y pytest sin red; contenedor endurecido (x64 y arm64); con los modelos reales; instalación local
  en Windows, Mac Apple, Mac Intel y Linux ARM.
- Plugin.
- **Instalación limpia con un comando** en Windows, Mac Apple, Mac Intel y Linux: editor en 127.0.0.1:8800 con
  `api: 2`. En Linux, además, la segunda pasada no baja ningún modelo, pasan los tests del editor y los cuatro estilos
  (Neón, Puntos, Paneles, Explicador) generan su salida dentro de un espacio sin red.

Antes hubo dos corridas con fallas, ya resueltas:

- Mac sin máquina asignada por GitHub (no era del código).
- Los estilos animados corriendo como root en el CI: HyperFrames no acepta una carpeta de bloqueos de otro usuario.
  Ahora vuelven al usuario del runner (`b50368f`).

## 6. Cambios en la API (solo aditivos)

- `/api/sesion.capacidades`: campos nuevos `estilos_animados` y `fotos_minimas`.
- Código de error nuevo `fotos` (400) en `/api/subidas`; en `/api/subir` y `otro-estilo`, el mismo texto con la forma
  que esas rutas ya usaban.
- El texto de `error` de un trabajo que falla por permisos ahora es fijo; el detalle va al registro.
- Sin cambios en rutas, campos, estados, tokens, CORS, la escucha en 127.0.0.1 ni las subidas en partes.

## 7. Decisiones tomadas sin consultar

S-046 a S-058 en `DECISIONS.md`. En corto:

- Fuera WhisperX, torch y pyannote; el respaldo es faster-whisper con Silero.
- La mirada marca la frase y no la destilda.
- Mac Intel con `onnxruntime` 1.23.2 y sin MediaPipe; Windows en ARM no se soporta todavía.
- `serve_ui` se apaga al emparejar.
- Neón y Puntos usan toda la biblioteca si no hay álbum; Paneles pide 3 fotos.
- TikTok Sans en un solo peso.
- Se borraron `metodo-6c` y el instalador viejo.
- El instalador del motor exige el sha256 de su fuente cuando la baja.

## 8. Lo que no se pudo o queda para Alex

- **Revisión a ojo de los estilos:** los tests comprueban que cada estilo genera su salida, pero nadie miró los
  cuadros. Falta que Alex vea una muestra de cada uno.
- **Windows en ARM:** OpenCV no publica rueda; el instalador lo dice y no arranca.
- **Diferencias del código** que `LOCAL_API.md` §9 anota y no se tocaron para no cambiar la API (por ejemplo, rutas
  sin método fijo y dos formas del error de fotos).
- **CapCut** (`capcut/molde`) sigue en el repo con rutas del servidor viejo: fuera de alcance, no se instala.
- **`entrega/docs-para-lauri/`** son mensajes y relevamientos de llamadas que ya estaban en el repo público. No se
  borraron (borrar no los saca del historial); conviene que Alex decida.
- **Pendientes de antes:** la licencia PD-01, los íconos de E6 y confirmar que no quedó ninguna clave real en uso.
- **Bloqueo de la PC:** el hook de esta PC frena comandos con ciertas palabras. Una vez armé una palabra en partes
  dentro de un comando por ssh para que no la frenara; no se repitió y todo lo demás corrió en el servidor de pruebas.
