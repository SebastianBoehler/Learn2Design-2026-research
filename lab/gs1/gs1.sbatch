#!/bin/bash
# GS1 (docs/research/2026-11-28-gs1-protocol.md): global-search-first arms on the ten official Round 4 topologies
# (and HX2 fresh set 2 ctl gaps), up to four runs per node, one A100 and 8 CPUs each (H2H's layout).
# Usage: sbatch [--time=..] [--ntasks=N --gres=gpu:N --mem=$((60*N))G] gs1.sbatch JOBS_FILE OUT_DIR
#   JOBS_FILE lines: "name kind topology_seed optimizer_seed budget_s [flags...]"
#     kind ct1  -> lab/ct1/runner.py with H2H ctl's S2fTX flags plus [flags] (frozen/ -> $L/src/ct1/frozen/)
#     kind ctl  -> fused2/fused_runner.py with H2H ctl's flags (S2fTX + lib-v4 on its own schedule)
#     kind hx1  -> lab/hx1/evaluator.py on candidate [flags] (path relative to $L/src/gs1)
#     kind ann  -> lab/gs1/runner_anneal.py (CT1 runner, racing replaced by anneal.py) with H2H's flags plus [flags]
# Smoke: sbatch --qos=boost_qos_dbg --time=00:30:00 gs1.sbatch smoke.txt runs/gs1/smoke
#SBATCH --job-name=l2d-gs1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=04:40:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/gs1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2 CT1_HX1_DIR=$L/src/hx1
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
G=$L/src/gs1 H=$L/src/hx1 C=$L/src/ct1
O=$L/$2
mkdir -p $O
cd $L/src/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID"; nvidia-smi -L;
  sha256sum $C/*.py $C/frozen/*.py $H/evaluator.py $H/context.py $H/sandbox.py $H/train-v1.json $G/cands/*.py $G/anneal.py $G/runner_anneal.py \
    s2ftx.py s2ft_base.py fused_runner.py assets/lib-v4.json; } > $O/probe-$SLURM_JOB_ID.txt
S2="--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v4.json"
while read -r name kind t o bud rest; do
  [ -z "$name" ] && continue
  case $kind in
    ct1) cmd=(python $C/runner.py --topology-seed $t --optimizer-seed $o --out $O/$name $S2 --budget $bud
              ${rest//frozen\//$C\/frozen\/}) ;;
    ann) cmd=(env GS1_CT1_DIR=$C python $G/runner_anneal.py --topology-seed $t --optimizer-seed $o --out $O/$name $S2
              --budget $bud ${rest//gs1\//$G\/}) ;;
    ctl) cmd=(python fused_runner.py --topology-seed $t --optimizer-seed $o --out $O/$name $S2 --budget $bud) ;;
    hx1) cmd=(python $H/evaluator.py --candidate $G/$rest --topology-seed $t --budget-s $bud --train $H/train-v1.json
              --require-gpu --out $O/$name.json) ;;
    *) echo "bad kind $kind" >&2; exit 2 ;;
  esac
  # hx1: HX1's kill (budget + 840 s); S2fTX/CT1: budget + 30 min (Leonardo start-up is 2-4 min).
  if [ $kind = hx1 ]; then kill_s=$(( bud + 840 )); else kill_s=$(( bud + 1800 )); fi
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none --output=$O/$name.err \
    timeout --signal=KILL $kill_s "${cmd[@]}" &
done < $1
wait
