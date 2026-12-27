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
# Modelos de voz de Hugging Face, fijados por commit (revisión). Licencia: faster-whisper (Systran) MIT.
# Los usan los estilos que vuelven a escuchar el corte y el respaldo de la transcripción (S-046). La transcripción
# del corte la hace studio-engine con su propio modelo (large-v3-turbo, MIT), verificado por sha256.
# Cada modelo trae, además del commit, el sha256 de cada archivo que se usa: el instalador baja solo esos archivos y
# los compara uno por uno antes de darlos por buenos (los de LFS coinciden con el oid que publica Hugging Face).
_SHA_TJSON = "fb7b63191e9bb045082c79fd742a3106a12c99513ab30df4a0d47fa6cb6fd0ab"   # sha256 of tokenizer.json (same file in both models)
_SHA_VOCAB = "34ce3fe1c5041027b3f8d42912270993f986dbc4bb34cf27f951e34a1e453913"   # sha256 of vocabulary.txt
MODELOS_HF = [
    ("Systran/faster-whisper-medium", "08e178d48790749d25932bbc082711ddcfdfbc4f", {
        "config.json": "3622a2ddc41ec0e0fd4e68c13c6830f03b90c38d89aaad184de02c8c642cf807",
        "model.bin": "9b45e1009dcc4ab601eff815b61d80e60ce3fd8c74c1a14f4a282258286b51ae",
        "tokenizer.json": _SHA_TJSON,
        "vocabulary.txt": _SHA_VOCAB,
    }),
    ("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120", {
        "config.json": "b55496ac7940a7ae47d2c01eab40edfd8701feec1229d9cce3b40014383fb828",
        "model.bin": "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671",
        "tokenizer.json": _SHA_TJSON,
        "vocabulary.txt": _SHA_VOCAB,
    }),
]
# Navegador de HyperFrames: chrome-headless-shell (Chrome for Testing, BSD-3-Clause), versión fija. sha256 del
# ejecutable que queda en disco, por plataforma; animados.py lo compara antes de usarlo y falla cerrado si no coincide
# o si la plataforma no está en la lista. Sale de chrome-for-testing-public/152.0.7977.30/<plataforma>/ en
# storage.googleapis.com (lo baja HyperFrames con @puppeteer/browsers); entre paréntesis, el sha256 del .zip.
CHROME_HS_VER = "152.0.7977.30"
CHROME_HS = {  # (sistema, procesador) -> sha256 del ejecutable
    ("Linux", "x86_64"): "6642ab58861e8dedcd195e1fe090f76dae4cff8476f971911a11781e7ec7d2da",   # (zip 1b150320...42d55221)
    ("Darwin", "arm64"): "ed7c5c6aff7cc4dd88ee7746c0df97f08a454180b62b7063fc961ba42e10b6a1",   # (zip 1db16c16...c996e8c79)
    ("Darwin", "x86_64"): "916b5f5fb511e0d4c19c2c2ad6d6d30bb614ca56ed006cfae185a91aae09c023",  # (zip 48bf06f3...a0033a)
    ("Windows", "AMD64"): "909fa4a0d2866f5b5b6cabd0a3b3545edeaf84db361148dbc8e992e25e61e7e6",  # (zip 5d7df999...6e4275e)
}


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
