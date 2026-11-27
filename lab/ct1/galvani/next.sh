#!/bin/bash
# CT1 lane chain: launch the next queued run of QDIR through submit.sh. Called once per lane from the login node to
# start, then by each finished job (job.sbatch), so the chain survives the operator's SSH session. Under a queue lock:
#   * STOP file in QDIR -> nothing is launched;
#   * at most MAX launched runs (QDIR/max) - the A100-hour cap;
#   * a line marked `cond` (thr03/thr05/rel) is first checked against this queue's own ctl run of the same case
#     (equiv.py): decision-equivalent at 0.33 -> recorded in QDIR/imputed.txt and skipped, else launched.
#   * QDIR/res-<case> (optional, "CPUS MEM"): per-case Slurm resources (R4 c2 hangs in compile with too few CPUs).
# QDIR/tasks.txt lines: "name topo oseed cond|run flags...". Log: QDIR/next.log.
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/ct1
V=/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python
QDIR=$1 TIME=${2:-05:00:00} OUTD=$R/runs/$(basename "$1")
exec 7>"$QDIR/lock"; flock -w 120 7
log() { echo "$(date -u +%FT%TZ) ${SLURM_JOB_ID:-login} $*" >> "$QDIR/next.log"; }
[ -e "$QDIR/STOP" ] && { log "STOP present"; exit 0; }
touch "$QDIR/ptr" "$QDIR/launched.txt" "$QDIR/imputed.txt"
MAX=$(cat "$QDIR/max")
while :; do
  P=$(cat "$QDIR/ptr"); P=${P:-0}
  LINE=$(sed -n "$((P + 1))p" "$QDIR/tasks.txt")
  [ -z "$LINE" ] && { log "queue empty"; exit 0; }
  read -r NAME T O KIND FLAGS <<<"$LINE"
  if [ "$(wc -l < "$QDIR/launched.txt")" -ge "$MAX" ]; then log "cap $MAX reached before $NAME"; exit 0; fi
  echo $((P + 1)) > "$QDIR/ptr"
  if [ "$KIND" = cond ]; then
    CASE=${NAME#*-}; ARM=${NAME%%-*}
    D=$($V $R/src/equiv.py "$ARM" "$OUTD/ctl-$CASE/result.json" "$(cat "$QDIR/margin")" 2>>"$QDIR/next.log" || echo run)
    if [ "$D" = ctl ]; then echo "$NAME" >> "$QDIR/imputed.txt"; log "$NAME = ctl (imputed)"; continue; fi
  fi
  CASE=${NAME#*-}; CPUS=8 MEM=64G
  [ -f "$QDIR/res-$CASE" ] && read -r CPUS MEM < "$QDIR/res-$CASE"
  JOB=$(CT1_CPUS=$CPUS CT1_MEM=$MEM bash $R/src/submit.sh "$QDIR" "$(basename "$QDIR")-$NAME" "$NAME" "$T" "$O" "$OUTD" "$TIME" $FLAGS 2>>"$QDIR/next.log") \
    || { log "submit failed for $NAME"; exit 1; }
  echo "$NAME $JOB $(date -u +%FT%TZ)" >> "$QDIR/launched.txt"; log "$NAME -> $JOB"
  exit 0
done
