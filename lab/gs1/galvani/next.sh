#!/bin/bash
# GS1-G lane chain (as lab/ct1/galvani/next.sh, without CT1's conditional lines): launch the next queued run of QDIR
# through submit.sh. Called once per lane from the login node to start, then by each finished job (job.sbatch).
# Under a queue lock: STOP file in QDIR -> nothing is launched. QDIR/tasks.txt lines:
#   "name kind topology_seed optimizer_seed budget_s [flags...]"  (lab/gs1/gs1.sbatch's job-file format)
# Log: QDIR/next.log; launched runs: QDIR/launched.txt ("name job utc").
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g
QDIR=$1 TIME=${2:-05:00:00} OUTD=$R/runs/$(basename "$1")
exec 7>"$QDIR/lock"; flock -w 120 7
log() { echo "$(date -u +%FT%TZ) ${SLURM_JOB_ID:-login} $*" >> "$QDIR/next.log"; }
[ -e "$QDIR/STOP" ] && { log "STOP present"; exit 0; }
touch "$QDIR/ptr" "$QDIR/launched.txt"
P=$(cat "$QDIR/ptr"); P=${P:-0}
LINE=$(sed -n "$((P + 1))p" "$QDIR/tasks.txt")
[ -z "$LINE" ] && { log "queue empty"; exit 0; }
read -r NAME KIND T O BUD FLAGS <<<"$LINE"
echo $((P + 1)) > "$QDIR/ptr"
JOB=$(bash $R/src/gs1/submit.sh "$QDIR" "$(basename "$QDIR")-$NAME" "$NAME" "$KIND" "$T" "$O" "$BUD" "$OUTD" "$TIME" \
  $FLAGS 2>>"$QDIR/next.log") || { log "submit failed for $NAME"; exit 1; }
echo "$NAME $JOB $(date -u +%FT%TZ)" >> "$QDIR/launched.txt"; log "$NAME -> $JOB"
