#!/bin/bash
# submit_stages.sh DIR PREFIX [PARTITION] [JOBS]: submit JOBS (default DIR/jobs.txt) to Slurm, one job per command line. '# STAGE X' headers
# start a stage; each stage waits (afterok) for every job of the stage before it in the file, except stages A and D,
# which start immediately (independent primary/secondary chains). Commands run from DIR with $PY set to the venv python
# (override with PY=...; also optional QOS=, EXCLUDE=, GRES=, CPUS=, MEM=, TIME=).
set -euo pipefail
DIR=$1; PREFIX=$2; PART=${3:-cpu-galvani}; JOBS=${4:-$DIR/jobs.txt}
PY=${PY:-/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python}
mkdir -p "$DIR/slurm"
stage=""; prev_ids=""; cur_ids=""; n=0
flush() { prev_ids=$cur_ids; cur_ids=""; }
while IFS= read -r line; do
  case "$line" in
    "# STAGE "*) flush; stage=${line:8:1}; [[ "$stage" == A || "$stage" == D ]] && prev_ids=""; continue ;;
    "#"*|"") continue ;;
  esac
  dep=(); [ -n "$prev_ids" ] && dep=(--dependency=afterok:${prev_ids%:})
  id=$(sbatch --parsable --account=gehler --partition="$PART" ${QOS:+--qos=$QOS} ${EXCLUDE:+--exclude=$EXCLUDE} ${GRES:+--gres=$GRES} --nodes=1 --ntasks=1 --cpus-per-task=${CPUS:-4} --mem=${MEM:-16G} \
       --time=${TIME:-03:00:00} ${dep[@]+"${dep[@]}"} --job-name="$PREFIX-$stage" --output="$DIR/slurm/%x-%j.out" \
       --export=ALL,JAX_PLATFORMS=cpu,PY=$PY --wrap="cd $DIR && $line")
  cur_ids="$cur_ids$id:"; n=$((n+1))
done < "$JOBS"
echo "submitted $n jobs"
