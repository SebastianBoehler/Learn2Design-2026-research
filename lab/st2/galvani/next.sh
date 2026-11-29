#!/bin/bash
# ST2 lane chain (as lab/gs1/galvani/next.sh): launch the next queued target of QDIR through submit.sh. Called once
# per lane from the login node to start, then by each finished job. STOP file in QDIR -> nothing is launched.
# QDIR/tasks.txt lines: "case topology_seed [sweep args...]". Log QDIR/next.log; launched runs QDIR/launched.txt.
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/st2
QDIR=$1 TIME=${2:-02:30:00} OUTD=$R/runs/$(basename "$1")
exec 7>"$QDIR/lock"; flock -w 120 7
log() { echo "$(date -u +%FT%TZ) ${SLURM_JOB_ID:-login} $*" >> "$QDIR/next.log"; }
[ -e "$QDIR/STOP" ] && { log "STOP present"; exit 0; }
touch "$QDIR/ptr" "$QDIR/launched.txt"
P=$(cat "$QDIR/ptr"); P=${P:-0}
LINE=$(sed -n "$((P + 1))p" "$QDIR/tasks.txt")
[ -z "$LINE" ] && { log "queue empty"; exit 0; }
read -r CASE T ARGS <<<"$LINE"
echo $((P + 1)) > "$QDIR/ptr"
JOB=$(bash $R/src/submit.sh "$QDIR" "$(basename "$QDIR")-$CASE" "$CASE" "$T" "$OUTD" "$TIME" $ARGS 2>>"$QDIR/next.log") \
  || { log "submit failed for $CASE"; exit 1; }
echo "$CASE $JOB $(date -u +%FT%TZ)" >> "$QDIR/launched.txt"; log "$CASE -> $JOB"
