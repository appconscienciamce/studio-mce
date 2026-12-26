# studio-engine image. Build context: engine/. Multi-arch: linux/amd64 and linux/arm64 (Oracle Ampere).
#   docker build -t studio-engine engine/                      # base: the six kinds, no ML
#   docker build --target ml -t studio-engine:ml engine/       # + transcribe_local and gaze detection
#   docker buildx build --platform linux/amd64,linux/arm64 ...  # both architectures from one Dockerfile
#   docker run --rm --read-only --tmpfs /tmp --network none --cap-drop ALL \
#     --security-opt no-new-privileges --user 10001 studio-engine selftest
# The ml image never downloads at run time: models are provisioned once into the models volume with
#   docker run --rm --user 10001 -v studio-models:/opt/studio/models studio-engine:ml \
#     assets fetch whisper-large-v3-turbo face-landmarker
ARG PYTHON_IMAGE=python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

FROM ${PYTHON_IMAGE} AS deps
COPY requirements.lock /tmp/requirements.lock
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir --require-hashes --only-binary=:all: -r /tmp/requirements.lock \
 && /opt/venv/bin/pip uninstall -y pip setuptools wheel \
 && find /opt/venv -name '__pycache__' -prune -exec rm -rf {} +

FROM ${PYTHON_IMAGE} AS deps-ml
COPY requirements.lock requirements-ml.lock /tmp/
# --no-deps: the lock is the whole closure on purpose (see requirements-ml.in).
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir --require-hashes --only-binary=:all: -r /tmp/requirements.lock \
 && /opt/venv/bin/pip install --no-cache-dir --require-hashes --only-binary=:all: --no-deps -r /tmp/requirements-ml.lock \
 && /opt/venv/bin/pip uninstall -y pip setuptools wheel \
 && find /opt/venv -name '__pycache__' -prune -exec rm -rf {} +

FROM ${PYTHON_IMAGE} AS media
ARG MEDIA_TOOLS_VERSION=7:5.1.9-0+deb12u1
# upgrade: Debian security fixes that the pinned base does not carry yet (trivy, S-021).
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && apt-get install -y --no-install-recommends "ffmpeg=${MEDIA_TOOLS_VERSION}" \
 && rm -rf /var/lib/apt/lists/* \
 && (pip uninstall -y pip setuptools wheel || true) \
 && groupadd --gid 10001 studio \
 && useradd --uid 10001 --gid 10001 --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin studio \
 && mkdir -p /work /opt/studio/models \
 && chown 10001:10001 /work /opt/studio/models
COPY studio_engine /opt/studio/app/studio_engine
COPY LICENSES /opt/studio/LICENSES
# Caption fonts (OFL-1.1) ship inside the package, so renders never depend on the host's fonts.
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/opt/studio/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STUDIO_ENGINE_MODE=container \
    STUDIO_ENGINE_WORKDIR_ROOT=/work \
    STUDIO_ENGINE_MODELS_DIR=/opt/studio/models \
    STUDIO_ENGINE_FONTS_DIR=/opt/studio/app/studio_engine/fonts \
    STUDIO_ENGINE_ASSET_DOWNLOADS=0 \
    STUDIO_ENGINE_LOCAL_TRANSCRIPTION=0 \
    STUDIO_ENGINE_GAZE_DETECTION=0
WORKDIR /work
ENTRYPOINT ["python", "-P", "-m", "studio_engine"]
CMD ["selftest"]

FROM media AS ml
# The face model's runtime opens EGL/GLES even on CPU.
RUN apt-get update \
 && apt-get install -y --no-install-recommends libegl1 libgles2 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=deps-ml /opt/venv /opt/venv
# MPLCONFIGDIR: the face library imports matplotlib, which wants a writable config folder (/tmp is the tmpfs).
ENV STUDIO_ENGINE_LOCAL_TRANSCRIPTION=1 \
    STUDIO_ENGINE_GAZE_DETECTION=1 \
    MPLCONFIGDIR=/tmp/matplotlib
USER 10001:10001

# Default target (last stage): the base image, unchanged in behaviour.
FROM media AS runtime
COPY --from=deps /opt/venv /opt/venv
USER 10001:10001
