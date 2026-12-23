# Cómo levantar el editor completo en un servidor

El editor espera su código y su motor en rutas fijas bajo `/opt`. En esta carpeta están todos los archivos con esas mismas rutas, así que no hay que tocar código: se copian tal cual.

## 1. Qué va dónde

| De este repo | Al servidor |
|---|---|
| `entrega/editor-mce-actual/` (sin la carpeta `opt/`) | `/opt/editor-consciente/` |
| `entrega/editor-mce-actual/opt/creativos/` | `/opt/creativos/` |
| `entrega/editor-mce-actual/opt/estudio-ia/` | `/opt/estudio-ia/` |

```bash
sudo mkdir -p /opt/editor-consciente
sudo rsync -a --exclude opt/ entrega/editor-mce-actual/ /opt/editor-consciente/
sudo rsync -a entrega/editor-mce-actual/opt/ /opt/
sudo chmod +x /opt/creativos/audio/deep-filter
```

## 2. Programas del sistema

Versiones que corren hoy en producción:

- Ubuntu 24.04, Python 3.12.3, ffmpeg 6.1.1, Node 22.
- HyperFrames por `npx`: lo usan los estilos con animación (`opt/estudio-ia/paquete/motor/armar_e3.py` y `armar_e4.py`).
- `yt-dlp`: lo usa la descarga de música desde un link.

### Fuentes

Los subtítulos y títulos usan las tipografías de `extras/fuentes/`. Todas son de Google Fonts, con licencia OFL. Se instalan en el sistema así, para que también las encuentre ffmpeg:

```bash
sudo mkdir -p /usr/local/share/fonts/creativos
sudo cp /opt/editor-consciente/extras/fuentes/*.ttf /usr/local/share/fonts/creativos/
sudo apt install -y fonts-noto-color-emoji && sudo fc-cache -f
```

## 3. Entornos de Python

Hay tres entornos. Cada uno tiene su lista exacta de paquetes en `requisitos/`:

```bash
python3.12 -m venv /opt/creativos/venv-wx   && /opt/creativos/venv-wx/bin/pip install -r requisitos/requirements-creativos-venv-wx.txt
python3.12 -m venv /opt/creativos/venv      && /opt/creativos/venv/bin/pip install -r requisitos/requirements-creativos-venv.txt
python3.12 -m venv /opt/estudio-ia/venv     && /opt/estudio-ia/venv/bin/pip install -r requisitos/requirements-estudio-ia-venv.txt
```

- `venv-wx`: el motor, con WhisperX, faster-whisper y MediaPipe. Es el que necesita GPU o, si no hay, mucho CPU.
- `venv`: los scripts sueltos de `/opt/creativos`.
- `estudio-ia/venv`: el servidor del editor (Starlette y uvicorn) y los estilos con IA.

Los modelos de transcripción los bajan faster-whisper y WhisperX la primera vez que se usan. Si el servidor no puede salir a internet, hay que bajarlos antes.

## 4. Configuración y llaves

- `config.example.json` → copiarlo como `/opt/editor-consciente/config.json` y completar `host` y `puerto`.
- `opt/estudio-ia/datos/llaves.example.json` → copiarlo como `/opt/estudio-ia/datos/llaves.json`.
- Variables de entorno: están en `.env.example`. Para los estilos con imágenes hace falta `APIMART_KEY`.

## 5. Arrancar

```bash
cd /opt/editor-consciente && /opt/estudio-ia/venv/bin/python servidor.py
```

Escucha en `127.0.0.1:8800`. Delante va un proxy que sirve `web/` y manda `/api` a ese puerto. En producción lo hace Caddy, y `editor-consciente.service` es la unidad de systemd que lo mantiene corriendo.

## 6. Qué cambió respecto del servidor original

- **Licencias:** `licencia.py` y `licencia_compu.py` siempre habilitan. En MCE el acceso lo maneja Business.
- **Efectos de sonido:** los de `opt/creativos/anunciante-supremo/public/sfx/` y `opt/creativos/edicion/e3/proy/assets/sfx/` son propios, sintetizados con ffmpeg. Tienen los mismos nombres que los originales, que venían de un kit de terceros. Se pueden reemplazar por otros con el mismo nombre.
- **Material personal:** no están los videos, la música ni la marca de Alex. Tampoco los estilos hechos para clientes particulares.
- **CapCut:** la transcripción con CapCut (`capcut/foco.py`, `transcribir_capcut.py`) maneja la app de escritorio en Windows con `pyautogui` y `pywinauto`. En un servidor no corre y queda fuera de V1, como se acordó.
- **`deep-filter`:** es el binario de DeepFilterNet 0.5.6 para limpiar el audio, el mismo que corre en producción.
- **Fuentes:** las de `opt/estudio-ia/paquete/fuentes/` tienen licencia OFL. El archivo de licencia está al lado de cada una.
