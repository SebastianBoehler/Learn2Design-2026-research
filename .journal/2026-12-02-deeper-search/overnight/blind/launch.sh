#!/bin/bash
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../../.." && pwd)
cd "$here"
shasum -a 256 -c SHA256SUMS
for name in c2 c8 c9; do
    test ! -e "$here/result-$name.json"
done
export PYTHONPATH="$repo" JAX_PLATFORMS=cpu OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR=/tmp/l2d-response-mpl
cd "$repo"
for name in c2 c8 c9; do
    date '+%F %T %Z'
    "$repo/.venv/bin/python" "$here/run.py" "$name"
done
date '+%F %T %Z'
