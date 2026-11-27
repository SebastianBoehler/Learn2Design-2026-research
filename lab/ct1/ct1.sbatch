#!/bin/bash
# CT1 (docs/research/2026-11-27-ct1-protocol.md): four-hour S2fTX runs with alternative commit rules on the ten
# official Round 4 topologies and optimizer seeds; one A100 and 8 CPUs per run, H2H's layout and flags.
# Usage: sbatch ct1.sbatch CASES G OUT   (runs lines 4G+1..4G+4 of CASES: "name topo optseed runner flags...")
# Partial node: sbatch --ntasks=N --gres=gpu:N --mem=$((60*N))G ct1.sbatch CASES G OUT
# Smoke: CT1_BUDGET=600 sbatch --qos=boost_qos_dbg --time=00:30:00 ct1.sbatch smoke_cases.txt 0 runs/ct1/smoke
#SBATCH --job-name=l2d-ct1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=04:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/ct1/slurm/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
export CT1_HX1_DIR=$L/src/hx1
cd $L/src/fused2
CASES=$1 G=$2 O=$L/$3
mkdir -p $O
while read name t o rest; do
  [ -n "${CT1_BUDGET:-}" ] && rest=$(echo "$rest" | sed -E "s/--budget [0-9]+/--budget ${CT1_BUDGET}/")
  [ -n "${CT1_BUDGET_GLOBAL:-}" ] && [[ $name == global-* ]] && rest=$(echo "$rest" | sed -E "s/--budget [0-9]+/--budget ${CT1_BUDGET_GLOBAL}/")
  rest=${rest//frozen\//$L\/src\/ct1\/frozen\/}
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none \
    --output=$O/$name-$SLURM_JOB_ID.out \
    python $L/src/ct1/runner.py --topology-seed $t --optimizer-seed $o --out $O/$name $rest &
done < <(sed -n "$((4 * G + 1)),$((4 * G + 4))p" $L/src/ct1/$CASES)
wait
