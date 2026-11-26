#!/bin/bash
# HV1 (Nov 26, docs/research/2026-11-26-hv1-protocol.md): successive-halving multistart on differometor_fast,
# arms resonly / lib on the ten official Round 4 topologies, 1 h wall budget (compile included), best merit vs time.
# Four runs per node, one GPU and 8 CPUs each. Usage: sbatch hv1.sbatch G (G = 0..4, lines 4G+1..4G+4 of hv1_cases.txt).
# Smoke: HV1_BUDGET=240 HV1_OUT=runs/hv1-smoke sbatch --qos=boost_qos_dbg --time=00:20:00 hv1.sbatch G
#SBATCH --job-name=l2d-hv1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=01:30:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/hv1/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
cd $L/src/fused2
BUD=${HV1_BUDGET:-3600} O=$L/${HV1_OUT:-runs/hv1}
mkdir -p $O
while read name t arm; do
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none \
    --output=$O/$name-$SLURM_JOB_ID.out \
    python halving_sweep.py --topology-seed $t --arm $arm --budget-s $BUD --out $O/$name.json &
done < <(sed -n "$((4 * $1 + 1)),$((4 * $1 + 4))p" leonardo/hv1_cases.txt)
wait
