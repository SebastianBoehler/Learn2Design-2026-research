#!/bin/bash
# GX1 (docs/research/2026-11-29-gx1-protocol.md): one run on one Galvani A100, then launch the lane's next queued run
# (next.sh). Copy of lab/gs1/galvani/job.sbatch with GX1's kinds: ct1 = lab/ct1/runner.py unchanged, gx1 =
# lab/gx1/gx1_runner.py. Venv: GS1-G's CUDA 12 venv (sb/gs1g/venv-cu12), never rebuilt. Submitted only via submit.sh.
# Env from submit.sh: GX1_NAME GX1_KIND GX1_T GX1_O GX1_BUD GX1_OUT GX1_QDIR GX1_FLAGS.
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gx1/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gx1
V=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/venv-cu12/bin/python
C=$R/src/ct1 H=$R/src/hx1 X=$R/src/gx1
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$R/dff/src:$R/fused2 CT1_HX1_DIR=$H GX1_CT1_DIR=$C
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$GX1_OUT"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} venv $V";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  $V -m pip freeze 2>/dev/null | sha256sum;
  sha256sum $C/*.py $C/frozen/*.py $H/*.py $X/*.py s2ftx.py s2ft_base.py fused_runner.py fused_kernel.py \
    assets/lib-v4.json;
  find $R/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$GX1_OUT/$GX1_NAME.probe.txt"
S2="--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v4.json"
read -r -a REST <<<"$GX1_FLAGS"
case $GX1_KIND in
  ct1) cmd=($V $C/runner.py --topology-seed $GX1_T --optimizer-seed $GX1_O --out $GX1_OUT/$GX1_NAME $S2
            --budget $GX1_BUD "${REST[@]//frozen\//$C/frozen/}") ;;
  gx1) cmd=($V $X/gx1_runner.py --topology-seed $GX1_T --optimizer-seed $GX1_O --out $GX1_OUT/$GX1_NAME $S2
            --budget $GX1_BUD "${REST[@]//frozen\//$C/frozen/}") ;;
  *) echo "bad kind $GX1_KIND" >&2; exit 2 ;;
esac
# CT1-Galvani's kill: budget + 45 min, ABRT first so the fault handler dumps the stack.
kill_s=$(( GX1_BUD + 2700 ))
echo "cmd ${cmd[*]}" >> "$GX1_OUT/$GX1_NAME.probe.txt"
set +e
timeout --signal=ABRT --kill-after=60 $kill_s "${cmd[@]}" > "$GX1_OUT/$GX1_NAME.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$GX1_OUT/$GX1_NAME.err"
set -e
[ -n "${GX1_QDIR:-}" ] && { bash $X/galvani/next.sh "$GX1_QDIR" || echo "next.sh failed" >> "$GX1_OUT/$GX1_NAME.err"; }
exit 0
