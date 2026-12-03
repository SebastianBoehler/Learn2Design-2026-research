#!/bin/bash
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
cd "$repo"
deadline=$((SECONDS + 900))
while [[ ! -s "$here/radius-r3-c1-s2.json" || ! -s "$here/radius-r3-c3-s2.json" ]]; do
    if (( SECONDS >= deadline )); then
        printf '%s\n' 'Radius audit did not finish within the local observer window.' >&2
        exit 1
    fi
    sleep 10
done
exec env PYTHONPATH="$here/..:$repo" JAX_PLATFORMS=cpu OPENBLAS_NUM_THREADS=1 \
    MPLCONFIGDIR=/tmp/l2d-response-mpl "$repo/.venv/bin/python" "$here/adaptive_fit.py"
