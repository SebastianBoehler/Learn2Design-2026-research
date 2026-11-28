#!/bin/bash
# GS1-G (docs/research/2026-11-28-gs1-galvani-addendum.md): one GS1 run on one Galvani A100, then launch the lane's
# next queued run (next.sh), so the chain survives the operator's SSH session. Submitted only through submit.sh.
# Same kinds and flags as lab/gs1/gs1.sbatch (Leonardo); source tree copied from Leonardo $L/src (manifest-checked).
# Env from submit.sh: GS1_NAME GS1_KIND GS1_T GS1_O GS1_BUD GS1_OUT GS1_QDIR GS1_FLAGS [GS1_VENV, smoke only].
#SBATCH --account=gehler
#SBATCH --partition=a100-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g
V=${GS1_VENV:-$R/venv-cu12}/bin/python
C=$R/src/ct1 H=$R/src/hx1 G=$R/src/gs1
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$R/dff/src:$R/fused2 CT1_HX1_DIR=$H
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$GS1_OUT"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} venv $V";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  $V -m pip freeze 2>/dev/null | sha256sum;
  sha256sum $C/*.py $C/frozen/*.py $H/*.py $H/train-v1.json $G/*.py $G/cands/*.py s2ftx.py s2ft_base.py \
    fused_runner.py fused_kernel.py assets/lib-v4.json;
  find $R/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$GS1_OUT/$GS1_NAME.probe.txt"
S2="--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v4.json"
read -r -a REST <<<"$GS1_FLAGS"
case $GS1_KIND in
  ct1) cmd=($V $C/runner.py --topology-seed $GS1_T --optimizer-seed $GS1_O --out $GS1_OUT/$GS1_NAME $S2
            --budget $GS1_BUD "${REST[@]//frozen\//$C/frozen/}") ;;
  ann) cmd=(env GS1_CT1_DIR=$C $V $G/runner_anneal.py --topology-seed $GS1_T --optimizer-seed $GS1_O
            --out $GS1_OUT/$GS1_NAME $S2 --budget $GS1_BUD "${REST[@]//gs1\//$G/}") ;;
  ctl) cmd=($V fused_runner.py --topology-seed $GS1_T --optimizer-seed $GS1_O --out $GS1_OUT/$GS1_NAME $S2
            --budget $GS1_BUD) ;;
  hx1) cmd=($V $H/evaluator.py --candidate $G/${REST[0]} --topology-seed $GS1_T --budget-s $GS1_BUD
            --train $H/train-v1.json --require-gpu --out $GS1_OUT/$GS1_NAME.json) ;;
  *) echo "bad kind $GS1_KIND" >&2; exit 2 ;;
esac
# hx1: HX1's kill (budget + 840 s, its clock includes start-up). S2fTX/CT1: CT1-Galvani's budget + 45 min, ABRT first
# so the fault handler dumps the stack (Galvani start-up took up to ~21 min outside the budget).
if [ $GS1_KIND = hx1 ]; then kill_s=$(( GS1_BUD + 840 )); else kill_s=$(( GS1_BUD + ${GS1_GRACE_S:-2700} )); fi
echo "cmd ${cmd[*]}" >> "$GS1_OUT/$GS1_NAME.probe.txt"
set +e
timeout --signal=ABRT --kill-after=60 $kill_s "${cmd[@]}" > "$GS1_OUT/$GS1_NAME.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$GS1_OUT/$GS1_NAME.err"
set -e
[ -n "${GS1_QDIR:-}" ] && { bash $G/next.sh "$GS1_QDIR" || echo "next.sh failed" >> "$GS1_OUT/$GS1_NAME.err"; }
exit 0
