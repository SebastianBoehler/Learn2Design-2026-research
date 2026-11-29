#!/bin/bash
# HX5 (docs/research/2026-11-29-hx5-protocol.md): one global40-frame run on one Galvani A100. Submitted only through
# submit.sh. Runs lab/hx5/hx5_runner.py (CT1 runner, policy global, racing module = HX5 candidate, lib-v5).
# Env from submit.sh: HX5_NAME HX5_CAND HX5_T HX5_O HX5_BUD HX5_OUT.
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx5/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx5
V=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/venv-cu12/bin/python
C=$R/src/ct1 H=$R/src/hx1 X=$R/src/hx5
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$R/dff/src:$R/fused2 CT1_HX1_DIR=$H HX5_CT1_DIR=$C HX5_DIAG=$X/donor-diag-table.json HX5_TRAIN=$X/train-hx5.json.gz
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$HX5_OUT"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} venv $V";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  $V -m pip freeze 2>/dev/null | sha256sum;
  sha256sum $C/*.py $H/*.py $X/*.py $X/donor-diag-table.json $X/train-hx5.json.gz $R/$HX5_CAND s2ftx.py s2ft_base.py fused_runner.py \
    fused_kernel.py assets/lib-v5.json;
  find $R/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$HX5_OUT/$HX5_NAME.probe.txt"
cmd=($V $X/hx5_runner.py --policy global --global-frac 0.40 --threshold -0.3 --steered $R/$HX5_CAND
     --topology-seed $HX5_T --optimizer-seed $HX5_O --out $HX5_OUT/$HX5_NAME
     --k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v5.json --budget $HX5_BUD)
echo "cmd ${cmd[*]}" >> "$HX5_OUT/$HX5_NAME.probe.txt"
set +e
timeout --signal=ABRT --kill-after=60 $(( HX5_BUD + 2400 )) "${cmd[@]}" > "$HX5_OUT/$HX5_NAME.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$HX5_OUT/$HX5_NAME.err"
exit 0
