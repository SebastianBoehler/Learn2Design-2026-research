#!/bin/bash
# ST1 (docs/research/2026-11-28-st1-protocol.md): polish / relaxed-limit / re-imposition / hop continuations from our
# deepest four-hour Round 4 endpoints. One A100 and 8 CPUs per run, up to four runs per node (GS1's layout).
# Usage: sbatch [--ntasks=N --gres=gpu:N --mem=$((60*N))G] [--dependency=afterany:J] st1.sbatch JOBS_FILE
#   JOBS_FILE lines: "name kill_s script args..." ; script is runner.py or stages.py under $S;
#   tokens @S (source dir: starts.jsonl, hop-designs.jsonl) and @R (runs root) are substituted.
# Smoke: sbatch --qos=boost_qos_dbg --time=00:30:00 st1.sbatch jobs/smoke.txt
#SBATCH --job-name=l2d-st1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=01:10:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/st1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
S=$L/src/st1 R=$L/runs/st1
mkdir -p $R/logs
cd $L/src/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; nvidia-smi -L;
  sha256sum $S/*.py $S/*.jsonl polish.py polish_runner.py fused_kernel.py chart.py s2ft_base.py fused_runner.py; } \
  > $R/logs/probe-$SLURM_JOB_ID.txt
while read -r name kill_s script rest; do
  [ -z "$name" ] && continue
  rest=${rest//@S/$S}; rest=${rest//@R/$R}
  # shellcheck disable=SC2086
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$R/logs/$name.err \
    timeout --signal=KILL $kill_s python $S/$script $rest &
done < $1
wait
