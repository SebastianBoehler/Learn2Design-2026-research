#!/bin/bash
# PZ1 (pre-registered Nov 2, docs/research/2026-11-02-pz1-protocol.md): pz_sweep.py arms chart / resmid / librand on
# the 20 NC1 targets at NC1's budget. Four targets per node, one GPU and 8 CPUs each. Usage: sbatch pf1.sbatch G
# (G = 0..4, lines 4G+1..4G+4 of pf1_cases.txt). Readout: pz1_readout.py. Compile smoke for every target first:
#   PZ1_SMOKE=1 PZ1_OUT=runs/pz1-smoke sbatch --qos=boost_qos_dbg --time=00:30:00 pz1.sbatch G
#SBATCH --job-name=l2d-pz1
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=05:00:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/pz1/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
cd $L/src/fused2
O=$L/${PZ1_OUT:-runs/pz1}
ARGS=()
[ -n "${PZ1_SMOKE:-}" ] && ARGS=(--n 32 --steps 12 --deep-top 4 --deep-steps 20)
mkdir -p $O
# No pipe into the loop, so that `wait` sees the background sruns (Q5 launcher bug, Nov 1).
while read name t; do
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none \
    --output=$O/$name-$SLURM_JOB_ID.out \
    python pz_sweep.py --topology-seed $t --out $O/$name.json ${ARGS[@]+"${ARGS[@]}"} &
done < <(sed -n "$((4 * $1 + 1)),$((4 * $1 + 4))p" leonardo/pf1_cases.txt)
wait
