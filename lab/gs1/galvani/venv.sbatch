#!/bin/bash
# GS1-G (docs/research/2026-11-28-gs1-galvani-addendum.md): build the Galvani venv with Leonardo's exact package set
# (requirements-leo.txt = `pip freeze` of /leonardo_work/AIFAC_P02_1675/l2d/venv: jax 0.9.0.1 + CUDA 12 plugin).
# The older Galvani venv (exp123) carries the CUDA 13 plugin, the only package difference to Leonardo; S2fTX's
# warmup hangs there on R4 c2/c3/c5/c7/c10. CPU job: no GPU is needed to install wheels.
#SBATCH --job-name=l2d-gs1g-venv
#SBATCH --account=gehler
#SBATCH --partition=cpu-galvani
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:45:00
#SBATCH --output=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g
V=$R/venv-cu12
[ -e "$V" ] && { echo "exists: $V" >&2; exit 4; }
/usr/bin/python3.11 -m venv "$V"
"$V/bin/pip" install --no-cache-dir --upgrade pip
"$V/bin/pip" install --no-cache-dir -r "$R/src/gs1/requirements-leo.txt"
"$V/bin/pip" freeze > "$R/venv-cu12.freeze.txt"
diff <(grep -v '^pip==' "$R/venv-cu12.freeze.txt" | sort) <(sort "$R/src/gs1/requirements-leo.txt") && echo "freeze equal to Leonardo"
