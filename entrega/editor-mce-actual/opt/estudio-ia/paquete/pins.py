"""Everything the installer downloads that is not a Python package, pinned by version and sha256.
Shared by instalar.py and chequeo.py so both agree on what a good file is."""
import hashlib
import os
import sys
import urllib.request

TIMEOUT = 60   # seconds for each network read; a stalled download fails instead of hanging the installer
# Modelo de la cara: Google MediaPipe, Apache-2.0. Va dentro del repo; si falta se baja de la ruta versionada y se verifica.
CARA_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
CARA_SHA = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
# Limpiador de voz: DeepFilterNet 0.5.6 (MIT o Apache-2.0), binario oficial de GitHub fijado por versión y SHA-256.
DF_VER = "0.5.6"
DF_ARCH = {  # (sistema, procesador) -> (archivo del release, sha256)
    ("Windows", "AMD64"): ("x86_64-pc-windows-msvc.exe", "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915"),
    ("Darwin", "arm64"): ("aarch64-apple-darwin", "4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081"),
    ("Darwin", "x86_64"): ("x86_64-apple-darwin", "d3be84003acb7c23e738ad7f70a158ec779a8d233a82e7fa3e717d112eb5b50f"),
    ("Linux", "x86_64"): ("x86_64-unknown-linux-musl", "70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da"),
    ("Linux", "aarch64"): ("aarch64-unknown-linux-gnu", "14e02a1c0028f3ca0bdf83b62b3336e56ba0556894ef295a95e8573f06557166"),
}
# Modelos de voz de Hugging Face, fijados por commit (revisión). Licencias: faster-whisper (Systran) MIT; alineación wav2vec2 Apache-2.0.
MODELOS_HF = [
    ("Systran/faster-whisper-medium", "08e178d48790749d25932bbc082711ddcfdfbc4f"),
    ("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120"),
    ("jonatasgrosman/wav2vec2-large-xlsr-53-spanish", "96d7e9b4e4a78af515a3c6d3cee7c0826045d276"),
]
NLTK_URL = "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip"
NLTK_SHA = "e57f64187974277726a3417ca6f181ec5403676c717672eef6a748a7b20e0106"
# whisperx fetches this sentence tokenizer at alignment time if it is missing, so it is installed here (NLTK_DATA points at it).


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def bajar_verificado(url, destino, sha, timeout=TIMEOUT):
    """Download to a temp file with a timeout, verify the SHA-256 and only then put it in place."""
    if not url.startswith("https://"):
        raise OSError("solo se baja por https")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + ".tmp"
    h = hashlib.sha256()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r, open(tmp, "wb") as f:
            for b in iter(lambda: r.read(1 << 20), b""):
                h.update(b)
                f.write(b)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    if h.hexdigest() != sha:
        os.remove(tmp)
        sys.exit(f"FALLO: {os.path.basename(destino)} no coincide con el SHA-256 esperado. No se instaló.")
    os.replace(tmp, destino)
