# studio-engine image. Build context: engine/.
#   docker build -t studio-engine engine/
#   docker run --rm --read-only --tmpfs /tmp --network none --cap-drop ALL \
#     --security-opt no-new-privileges --user 10001 studio-engine selftest
ARG PYTHON_IMAGE=python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

FROM ${PYTHON_IMAGE} AS deps
COPY requirements.lock /tmp/requirements.lock
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir --require-hashes --only-binary=:all: -r /tmp/requirements.lock \
 && /opt/venv/bin/pip uninstall -y pip setuptools wheel \
 && find /opt/venv -name '__pycache__' -prune -exec rm -rf {} +

FROM ${PYTHON_IMAGE} AS runtime
ARG MEDIA_TOOLS_VERSION=7:5.1.9-0+deb12u1
# upgrade: Debian security fixes that the pinned base does not carry yet (trivy, S-021).
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && apt-get install -y --no-install-recommends "ffmpeg=${MEDIA_TOOLS_VERSION}" \
 && rm -rf /var/lib/apt/lists/* \
 && (pip uninstall -y pip setuptools wheel || true) \
 && groupadd --gid 10001 studio \
 && useradd --uid 10001 --gid 10001 --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin studio \
 && mkdir -p /work /opt/studio/models /opt/studio/fonts \
 && chown 10001:10001 /work

COPY --from=deps /opt/venv /opt/venv
COPY studio_engine /opt/studio/app/studio_engine
COPY LICENSES /opt/studio/LICENSES
# Caption fonts (OFL-1.1) baked in so renders never depend on the host's fonts.
COPY fonts /opt/studio/fonts

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONPATH=/opt/studio/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STUDIO_ENGINE_WORKDIR_ROOT=/work \
    STUDIO_ENGINE_MODELS_DIR=/opt/studio/models \
    STUDIO_ENGINE_FONTS_DIR=/opt/studio/fonts \
    STUDIO_ENGINE_LOCAL_TRANSCRIPTION=0

USER 10001:10001
WORKDIR /work
ENTRYPOINT ["python", "-m", "studio_engine"]
CMD ["selftest"]
