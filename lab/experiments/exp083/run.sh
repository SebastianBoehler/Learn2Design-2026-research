#!/bin/bash
set -euo pipefail
cd /workspace/exp083
mkdir -p results
python3.12 -m venv venv312
venv312/bin/pip install --disable-pip-version-check --only-binary=:all: 'jax[cuda13]==0.9.0.1' 'dfbench[cuda13]==0.3.3' 'differometor==0.0.5' 'optax==0.2.8' 'numpy==2.4.6' 'h5py==3.16.0'
export JAX_ENABLE_X64=1 PYTHONHASHSEED=0
for repeat in $(seq 0 11); do
  if (( repeat % 2 == 0 )); then modes='plain traced'; else modes='traced plain'; fi
  for mode in $modes; do
    # Leave 12 minutes for a row and retrieval before the provider cutoff.
    if (( $(date +%s) + 720 >= $(cat deadline_epoch) )); then exit 0; fi
    export JAX_COMPILATION_CACHE_DIR="/workspace/exp083/cache/${repeat}-${mode}"
    args=()
    if [[ $mode == traced ]]; then args+=(--instrumented); fi
    timeout 600 venv312/bin/python -m lab.experiments.exp083.worker --repeat "$repeat" "${args[@]}" --output "results/${repeat}-${mode}.json"
  done
done
