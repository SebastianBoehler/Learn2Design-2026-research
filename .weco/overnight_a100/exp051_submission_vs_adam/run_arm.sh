#!/usr/bin/env bash
set -euo pipefail

campaign_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$campaign_dir/../../.." && pwd)"
python_bin="${L2D_PYTHON:-$repo_root/.venv/bin/python}"

export JAX_ENABLE_COMPILATION_CACHE=false
unset JAX_COMPILATION_CACHE_DIR
export PYTHONHASHSEED=0
export PYTHONPATH="$campaign_dir:$repo_root${PYTHONPATH:+:$PYTHONPATH}"
exec "$python_bin" "$campaign_dir/runner.py" "$@"
