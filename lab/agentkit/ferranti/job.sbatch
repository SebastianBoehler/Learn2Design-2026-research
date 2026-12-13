#!/bin/bash
# Agent toolkit (lab/agentkit/README.md): one run on one Ferranti H100. Same steps as lab/agentkit/galvani/job.sbatch
# (GS1-G engine trees and venv, checked by `lab run identity`). search = hx5_runner.py (CT1 global policy, racing
# module = METHOD, lib-v5; BASE = steered-r14); runner = METHOD is a full runner script taking the CT1/S2fTX flags.
# Submitted only via lab/agentkit/slurm/submit.sh with this cluster's cluster.env.
# Env from submit.sh: LAB_NAME LAB_KIND LAB_METHOD LAB_T LAB_O LAB_BUD LAB_OUT LAB_FLAGS.
#SBATCH --account=gehler
#SBATCH --partition=h100-ferranti
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/weka/gehler/gfh527/learn2design/lab/slurm/%x-%j.out
#SBATCH --exclude=mlcbm002  # Dec 14 2026: jax cuda12 plugin fails there and runs fall back to CPU (b210 c1/c2, b212 c8/c9)
set -euo pipefail
umask 077
R=/weka/gehler/gfh527/learn2design/lab
V=/weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python
C=$R/src/ct1 H=$R/src/hx1 X=$R/src/hx5
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$R/dff/src:$R/fused2 CT1_HX1_DIR=$H HX5_CT1_DIR=$C GX1_CT1_DIR=$C
export HX5_DIAG=$X/donor-diag-table.json HX5_TRAIN=$X/train-hx5.json.gz LAB_SRC=$R/src
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$LAB_OUT"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} venv $V";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  $V -m pip freeze 2>/dev/null | sha256sum;
  sha256sum $C/*.py $H/*.py $X/*.py $X/donor-diag-table.json $X/train-hx5.json.gz $R/$LAB_METHOD s2ftx.py s2ft_base.py \
    fused_runner.py fused_kernel.py assets/lib-v5.json $(ls ../libs/*.json 2>/dev/null);
  find $R/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$LAB_OUT/$LAB_NAME.probe.txt"
S2="--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v5.json"
read -r -a REST <<<"${LAB_FLAGS:-}"
case $LAB_KIND in
  search) cmd=($V $X/hx5_runner.py --policy global --global-frac 0.40 --threshold -0.3 --steered $R/$LAB_METHOD
               --topology-seed $LAB_T --optimizer-seed $LAB_O --out $LAB_OUT/$LAB_NAME $S2 --budget $LAB_BUD
               "${REST[@]}") ;;  # LAB_FLAGS last: e.g. --library ../libs/lib-v6.json (outside the engine tree) overrides S2's library (LIB6)
  runner) cmd=($V $R/$LAB_METHOD --topology-seed $LAB_T --optimizer-seed $LAB_O --out $LAB_OUT/$LAB_NAME $S2
               --budget $LAB_BUD "${REST[@]}") ;;
  *) echo "bad kind $LAB_KIND" >&2; exit 2 ;;
esac
echo "cmd ${cmd[*]}" >> "$LAB_OUT/$LAB_NAME.probe.txt"
# Fail fast when JAX sees no GPU: a CPU fallback runs the whole budget at ~10 rows/s instead of ~150 (Dec 14 2026).
if ! $V -c "import jax,sys; sys.exit(0 if any(d.platform == 'gpu' for d in jax.devices()) else 1)" >/dev/null 2>&1; then
  echo "no GPU visible to JAX on $(hostname); run not started" > "$LAB_OUT/$LAB_NAME.err"
  exit 3
fi
set +e
timeout --signal=ABRT --kill-after=60 $(( LAB_BUD + 2400 )) "${cmd[@]}" > "$LAB_OUT/$LAB_NAME.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$LAB_OUT/$LAB_NAME.err"
exit 0
