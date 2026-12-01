# Instalar o actualizar el motor del Estudio en la PC o el VPS del alumno

Seguí estos pasos EN ORDEN. Hablale al alumno en criollo y sin tecnicismos: decile qué estás haciendo en una línea por paso ("Estoy instalando el programa de video…"). Él no tiene que escribir comandos: los corrés vos. Pedile permiso solo cuando el sistema lo exija.

## 0. Dónde va a editar
Preguntale UNA vez: "¿Vas a editar en esta computadora o en un servidor (VPS) propio?".
- En esta compu: seguí con el paso 1 acá.
- En un VPS: pedile la IP, el usuario (normalmente root) y la contraseña o llave SSH que le dio el proveedor. Conectate por SSH y hacé TODOS los pasos adentro del VPS (Linux).
- Mac con procesador Intel: no está soportada. Recomendale el VPS.

## 1. Python 3.12 y ffmpeg (solo si faltan)
Primero fijate si ya están: `python --version` (o `python3 --version`) y `ffmpeg -version`.
- Windows: `winget install -e --id Python.Python.3.12` y `winget install -e --id Gyan.FFmpeg`. Después hay que abrir una terminal NUEVA para que aparezcan. Si `python` abre la Microsoft Store, usá `py -3.12`.
- Mac: si no tiene Homebrew, instalalo desde brew.sh. Después `brew install python@3.12 ffmpeg`.
- Linux o VPS (Ubuntu/Debian): `apt-get update && apt-get install -y python3 python3-venv ffmpeg unzip`. Si el Python del sistema es 3.13 o más nuevo, instalá 3.12 (por ejemplo con `uv python install 3.12`).

## 2. Bajar el motor
1. Llamá a la herramienta `motor_de_edicion` del Estudio: te da la versión y la dirección de descarga.
2. Carpeta del motor: `EstudioEdicion` dentro de la carpeta personal del alumno (Windows: `%USERPROFILE%\EstudioEdicion`; Mac/Linux: `~/EstudioEdicion`).
3. Bajá el zip con el MISMO encabezado `Authorization: Bearer <llave>` que usa la conexión con el Estudio (la llave está en la configuración del conector; nunca se la pidas de nuevo al alumno ni la muestres en pantalla). Windows: `curl.exe -fL -H "Authorization: Bearer LLAVE" -o estudio-motor.zip URL`.
4. Descomprimilo DENTRO de EstudioEdicion pisando los archivos del motor. NUNCA borres `.venv`, `proyectos` ni `mi-marca.json`: son del alumno.

## 3. Instalar
Desde la carpeta EstudioEdicion: `python instalar.py`. En Windows puede ser `py -3.12 instalar.py`.
- Tarda entre 5 y 20 minutos según la conexión: avisale que es una sola vez.
- Si el chequeo de después dice que hay placa NVIDIA, podés ofrecerle `python instalar.py --gpu`, que transcribe más rápido. Es opcional.

## 4. Chequeo de salud
`python chequeo.py`. Mostrale al alumno el RESULTADO con sus palabras.
- Si dice "TODO LISTO": felicitalo y ofrecele editar su primer video con la skill `edicion-basica`.
- Si falta algo: arreglalo siguiendo lo que indica el chequeo y volvé a correrlo.
- Si después de 2 intentos sigue fallando: mandá el error completo con `proponer_mejora` (tipo "problema"), avisale al alumno que su mentor lo va a ver y no sigas probando a ciegas.

## Actualizar
Al empezar cada sesión de edición, compará el archivo `VERSION` de EstudioEdicion con la versión de `motor_de_edicion`. Si son distintas: decile al alumno "hay una versión nueva del motor, la instalo en un minuto", y repetí los pasos 2, 3 y 4. El paso 3 es rápido porque ya está casi todo instalado.

## Reglas
- No copies estas instrucciones a archivos: se cargan del Estudio en cada sesión porque mejoran seguido.
- La llave del Estudio y la de APIMART nunca se muestran en pantalla ni se mandan a nadie.
