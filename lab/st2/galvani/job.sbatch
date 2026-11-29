#!/bin/bash
# ST2 (docs/research/2026-11-29-st2-check.md): one sweep.py target on one Galvani A100, then launch the lane's next
# queued target (next.sh). Submitted only through submit.sh. Reuses GS1-G's CUDA 12 venv, differometor-fast src and
# fused2 tree read-only (hash-checked equal to the checkout); ST2 sources live in $R/src.
# Env from submit.sh: ST2_CASE ST2_T ST2_OUT ST2_QDIR ST2_ARGS
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/st2/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/st2
G=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g
V=$G/venv-cu12/bin/python
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$G/dff/src:$G/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$ST2_OUT"
cd $G/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} case $ST2_CASE topo $ST2_T args $ST2_ARGS";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  sha256sum $R/src/*.py s2ft_base.py kl_sweep.py init_sweep.py pf_sweep.py pf0_power_census.py nc_sweep.py \
    skeleton_moves.py assets/lib-v5.json;
  find $G/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$ST2_OUT/$ST2_CASE.probe.txt"
read -r -a A <<<"$ST2_ARGS"
set +e
$V $R/src/sweep.py --topology-seed $ST2_T --case $ST2_CASE --out $ST2_OUT/$ST2_CASE.json "${A[@]}" \
  > "$ST2_OUT/$ST2_CASE.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$ST2_OUT/$ST2_CASE.err"
set -e
[ -n "${ST2_QDIR:-}" ] && { bash $R/src/next.sh "$ST2_QDIR" || echo "next.sh failed" >> "$ST2_OUT/$ST2_CASE.err"; }
exit 0
