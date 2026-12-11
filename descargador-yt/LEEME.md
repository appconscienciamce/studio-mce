# Descargador YT (descargador + transcriptor)

App de escritorio para **Mac y Windows** que baja videos, audio (MP3) y portadas de YouTube, Instagram,
TikTok y Pinterest, y **transcribe** videos o audios a texto (`.txt` + `.srt` con tiempos). Todo corre en la
computadora del usuario: no se sube nada a ningún servidor.

Por dentro usa [yt-dlp](https://github.com/yt-dlp/yt-dlp) para bajar, ffmpeg para convertir,
[Deno](https://deno.com) para que yt-dlp resuelva el desafío en JavaScript de YouTube, y
[whisper.cpp](https://github.com/ggml-org/whisper.cpp) con el modelo `large-v3-turbo` (q5) para transcribir.
La ventana es una página HTML (`ui.html`) que se muestra con [pywebview](https://pywebview.flowrl.com).

## Qué hay en cada carpeta

| Carpeta | Qué es |
|---|---|
| [`app/`](app/) | El código: `descargador.py` (servidor local + toda la lógica) y `ui.html` (la interfaz). El mismo código corre en Mac y en Windows. |
| [`armar/`](armar/) | Scripts para armar las apps para compartir desde una Mac: `bajar_componentes.sh`, `armar_mac.sh`, `armar_windows.sh`, `mac.spec` (PyInstaller) y el lanzador `.exe` de Windows en C (`lanzador-windows/`). |
| [`instrucciones/`](instrucciones/) | Instrucciones de instalación para quien recibe la app: `instrucciones.html` (se exporta a PDF) y los `LEEME` que van adentro de cada `.zip`. |

## Probarlo desde el código (Mac)

```bash
brew install yt-dlp ffmpeg deno whisper-cpp
python3 -m pip install pywebview
python3 app/descargador.py
```

Sin pywebview se abre en el navegador (`http://localhost:8765`). Los archivos van a `Descargas/YT Descargas`.

## Armar las apps para compartir

Todo se arma desde una Mac (también la de Windows, sin necesitar una PC con Windows):

```bash
brew install cmake uv mingw-w64
cd armar
./bajar_componentes.sh        # baja yt-dlp, ffmpeg, Deno, whisper.cpp y Python portátil (verifica sha256)
./armar_mac.sh arm64          # Mac con chip Apple
./armar_mac.sh x86_64         # Mac Intel (usa Rosetta)
./armar_windows.sh            # Windows 10/11 de 64 bits
```

Los tres `.zip` quedan en `armar/salida/`. Las versiones de cada componente están arriba de todo en
`bajar_componentes.sh`.

### Cómo queda cada versión

- **Mac** (`Descargador YT.app`, macOS 12 o más nuevo): PyInstaller con Python 3.13 de `uv`
  (python-build-standalone). yt-dlp, ffmpeg, ffprobe y Deno van en `Contents/Frameworks`; whisper-cli
  se compila estático desde el código fuente (con Metal en chip Apple, con AVX2 en Intel).
- **Windows** (carpeta portátil): `Descargador YT.exe` es un lanzador chico que abre
  `app\runtime\pythonw.exe` (Python *embeddable* oficial) con `app\descargador.py`. pywebview usa WebView2;
  si la PC no lo tiene, la app se abre en el navegador. whisper usa los binarios oficiales de whisper.cpp
  más las DLL de Visual C++ (paquete `msvc-runtime`).

## Cosas que costaron caro

- **No meter el Python ni los programas de Homebrew adentro de una app para compartir.** Homebrew compila
  para la versión de macOS de la máquina donde se arma: la primera versión de esta app solo abría en macOS 26
  con chip Apple. Por eso ahora todo viene de fuentes que sirven desde macOS 12.
- **Windows sin ventanas negras:** cada llamada a yt-dlp / ffmpeg / whisper usa `CREATE_NO_WINDOW`.
- **Acentos y emojis en los títulos:** yt-dlp corre con `--encoding utf-8` y la transcripción se escribe en una
  carpeta temporal y después se mueve al lado del archivo (whisper en Windows no entiende cualquier ruta).
- **yt-dlp se puede actualizar sin tocar la app:** se copia a la carpeta de datos
  (`~/Library/Application Support/Descargador YT` en Mac, `%APPDATA%\Descargador YT` en Windows) y el botón
  "Actualizar" corre `yt-dlp -U` ahí. Si una versión nueva de la app trae un yt-dlp más nuevo, lo reemplaza.
- **Sesión del navegador:** yt-dlp no soporta Arc. En Windows, Chrome/Edge/Brave suelen bloquear la lectura de
  la sesión, por eso la app recomienda Firefox.
- **Las apps no están firmadas por Apple ni Microsoft:** la primera vez Mac pide "Abrir igualmente" y Windows
  muestra "Windows protegió tu PC". Las instrucciones explican qué tocar.

## Pendiente

- Probar la versión de Windows en una PC con Windows real (se armó y revisó desde Mac).
- Si los errores se repiten, revisar `registro.txt` en la carpeta de datos de la app.
