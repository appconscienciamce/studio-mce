#!/usr/bin/env bash
# Builds the engine image and runs the hardening checks of T-09 / checklist (Linux host with Docker).
set -euo pipefail
cd "$(dirname "$0")/.."
IMAGE="${IMAGE:-studio-engine:check}"
HARDEN=(--rm --read-only --tmpfs /tmp --network none --cap-drop ALL --security-opt no-new-privileges --user 10001 --cpus 4 --memory 8g)

docker build -q -t "$IMAGE" engine/ >/dev/null
echo "image size: $(docker image ls "$IMAGE" --format '{{.Size}}')"

start=$(date +%s.%N)
docker run "${HARDEN[@]}" "$IMAGE" selftest
echo "selftest wall seconds: $(echo "$(date +%s.%N) - $start" | bc)"

[ "$(docker run --rm --entrypoint id "$IMAGE" -u)" = "10001" ] || { echo "image must run as uid 10001"; exit 1; }
docker run --rm --network none --entrypoint sh "$IMAGE" -c 'command -v ffmpeg && command -v ffprobe' >/dev/null \
  || { echo "image is missing the media tools"; exit 1; }
docker run --rm --read-only --network none --user 10001 --entrypoint sh "$IMAGE" -c \
  'if touch /opt/probe-write 2>/dev/null; then exit 1; fi; for t in gcc cc make pip; do command -v $t && exit 1; done; exit 0' \
  || { echo "image is writable outside /work or ships build tools"; exit 1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 - "$tmp/job.json" <<'PY'
import json, sys
job = json.load(open("kit/fixtures/engine-job-probe.json"))["job"]
job["inputs"][0]["url"] = "https://example.com/source.mp4"
json.dump(job, open(sys.argv[1], "w"))
PY
set +e
out=$(docker run "${HARDEN[@]}" --tmpfs /work:uid=10001,gid=10001 -v "$tmp/job.json:/job.json:ro" \
  -e STUDIO_ENGINE_INPUT_HOSTS=example.com "$IMAGE" run --job /job.json --workdir /work)
code=$?
set -e
echo "$out" | tail -1
[ "$code" = "2" ] || { echo "blocked network must end with exit 2, got $code"; exit 1; }
echo "container checks ok"
