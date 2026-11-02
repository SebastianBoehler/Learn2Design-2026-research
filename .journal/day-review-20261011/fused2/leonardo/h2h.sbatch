#!/bin/bash
# H2H (pre-registered Nov 2, docs/research/2026-11-02-h2h-protocol.md): four-hour S2fTX runs on the ten official
# Round 4 topologies and optimizer seeds, three arms (ctl library / res resonant natives, no library / mix library
# plus 8 resonant chains), compared run by run with seament's official scores. Four runs per node, 8 CPUs each
# (Q4 layout). Usage: sbatch h2h.sbatch G (G = 0..7, lines 4G+1..4G+4 of h2h_cases.txt). Readout: h2h_readout.py.
# Compile smoke: H2H_BUDGET=300 H2H_OUT=runs/h2h-smoke sbatch --qos=boost_qos_dbg --time=00:30:00 h2h.sbatch G
#SBATCH --job-name=l2d-h2h
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --gres=gpu:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=240G
#SBATCH --time=05:00:00
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/runs/h2h/%x-%j.out
set -euo pipefail
umask 077
L=/leonardo_work/AIFAC_P02_1675/l2d
module load python/3.11.7
. $L/venv/bin/activate
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONPATH=$L/src/differometor-fast/src:$L/src/fused2
cd $L/src/fused2
B=${H2H_BUDGET:-14400} O=$L/${H2H_OUT:-runs/h2h}
mkdir -p $O
# No pipe into the loop, so that `wait` sees the background sruns (Q5 launcher bug, Nov 1).
while read name t o flags; do
  srun --exclusive --ntasks=1 --gres=gpu:1 --cpus-per-task=8 --mem=60G --input=none \
    --output=$O/$name-$SLURM_JOB_ID.out \
    python fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget $B --topology-seed $t \
      --optimizer-seed $o --out $O/$name $flags &
done < <(sed -n "$((4 * $1 + 1)),$((4 * $1 + 4))p" leonardo/h2h_cases.txt)
wait
