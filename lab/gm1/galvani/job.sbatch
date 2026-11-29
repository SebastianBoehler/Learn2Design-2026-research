#!/bin/bash
# GM1 offline start check (lab/gm1/gm_sweep.py) on one Galvani A100: one target, one arm. Submitted only through
# submit.sh (held, nonce in --comment, ledger, verified, released). CUDA 12 venv and differometor-fast source of GS1-G.
# Env from submit.sh: GM_NAME GM_T GM_ARM GM_STARTS GM_OUT GM_EXTRA. GM_ARM=train trains the model instead
# (lab/gm1/train.py, GM_STARTS = dataset, GM_OUT = model .pkl; GM_T unused).
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gm1/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gm1
G=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g
V=$G/venv-cu12/bin/python
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1 PYTHONPATH=$G/dff/src:$R/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$(dirname "$GM_OUT")"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} venv $V";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  sha256sum $R/gm1/*.py gm_sweep.py init_sweep.py skeleton_moves.py s2ft_base.py "$GM_STARTS";
  find $G/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$GM_OUT.probe.txt"
read -r -a EXTRA <<<"${GM_EXTRA:-}"
set +e
if [ "$GM_ARM" = train ]; then
  $V $R/gm1/train.py --data "$GM_STARTS" --out "$GM_OUT" "${EXTRA[@]}" > "$GM_OUT.err" 2>&1
  echo "exit $? $(date -u +%FT%TZ)" >> "$GM_OUT.err"; exit 0
fi
$V gm_sweep.py --topology-seed "$GM_T" --starts "$GM_STARTS" --arms "${GM_ARM//+/,}" --out "$GM_OUT" "${EXTRA[@]}" \
  > "$GM_OUT.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$GM_OUT.err"
exit 0
