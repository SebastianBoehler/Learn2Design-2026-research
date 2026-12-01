#!/bin/bash
# DX1 (docs/research/2026-11-30-dx1-protocol.md): existence search, one opt.py process per GPU.
# Usage (from lab/dx1/campaign.py only): sbatch --account=.. --partition=.. --qos=.. --ntasks=N --gres=gpu:N
#   --mem=.. --time=.. --output=<root>/runs/slurm/%x-%j.out dx1.sbatch <root> <jobs file>
# <root> holds venv/python link (py), dff/src, src/dx1/*.py, runs/. Jobs-file lines: "name kill_s opt.py-args...".
#SBATCH --job-name=l2d-dx1
#SBATCH --cpus-per-task=8
set -euo pipefail
umask 077
ROOT=$1 JOBS=$2
[ -f $ROOT/env.sh ] && . $ROOT/env.sh
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$DX1_DFF/src
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
S=$ROOT/src/dx1 R=$ROOT/runs
# server-side chains: a job started with DX1_CHAIN=<name> submits its own successor (afterany on itself) through
# $ROOT/chains/<name>.sh, which stops after its deadline or when $ROOT/chains/<name>.stop exists
if [ -n "${DX1_CHAIN:-}" ] && [ -x $ROOT/chains/$DX1_CHAIN.sh ]; then $ROOT/chains/$DX1_CHAIN.sh $SLURM_JOB_ID || true; fi
mkdir -p $R/logs
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; nvidia-smi -L;
  $DX1_PY -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__)";
  sha256sum $S/*.py $JOBS; (cd $DX1_DFF/src && find . -name "*.py" | sort | xargs sha256sum | sha256sum); } \
  > $R/logs/probe-$SLURM_JOB_ID.txt 2>&1
while read -r name kill_s rest; do
  [ -z "$name" ] && continue
  [ -e $R/$name/result.json ] && continue
  rest=${rest//@DONORS/$S/donors.jsonl}; rest=${rest//@S/$S}; rest=${rest//@R/$R}
  # a line whose first argument is a .py script runs that script (output paths in its own args); else opt.py
  first=${rest%% *}
  if [[ $first == *.py ]]; then cmd="$S/$rest"; else cmd="$S/opt.py --out $R/$name $rest"; fi
  # shellcheck disable=SC2086
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=${DX1_MEM:-60G} --input=none \
    --output=$R/logs/$name-$SLURM_JOB_ID.err \
    timeout --signal=TERM --kill-after=90 $kill_s $DX1_PY $cmd &
done < $JOBS
wait
