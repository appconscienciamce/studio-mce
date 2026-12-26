#!/usr/bin/env bash
# Engine timings for COMPATIBILITY_REPORT §7: every media kind on synthetic 30 s / 60 s / 3 min sources,
# inside the hardened container limited to 4 vCPU / 8 GB (Linux host with Docker). Prints one JSON line per run.
set -euo pipefail
cd "$(dirname "$0")/.."
IMAGE="${IMAGE:-studio-engine:measure}"
HARDEN=(--rm --read-only --tmpfs /tmp --network none --cap-drop ALL --security-opt no-new-privileges --user 10001
        --cpus 4 --memory 8g --tmpfs /work:uid=10001,gid=10001,size=4g)

docker build -q -t "$IMAGE" engine/ >/dev/null
data=$(mktemp -d)
trap 'rm -rf "$data"' EXIT
cp tools/engine-measure.py "$data/"
chmod -R a+rwX "$data"

for secs in 30 60 180; do
  docker run "${HARDEN[@]}" -v "$data:/m" --entrypoint python "$IMAGE" /m/engine-measure.py prepare "$secs" "/m/s$secs"
  echo "# source ${secs} s"
  for run in "extract_audio" "rough_cut" "render_reel basic" "render_reel cinema"; do
    read -r kind style <<<"$run"
    # shellcheck disable=SC2086 # style is empty for the kinds without one
    docker run "${HARDEN[@]}" -v "$data:/m:ro" --entrypoint python "$IMAGE" /m/engine-measure.py measure "$kind" "/m/s$secs" $style
  done
done
