#!/bin/bash
# ST2 Galvani controller (docs/operations/mlcloud.md; copy of lab/gs1/galvani/submit.sh for sweep.py): lock, nonce
# reservation, no-clobber ledger, hash-checked script bytes on stdin, held submit, scontrol verification, release of
# that job only.   submit.sh QDIR TASK CASE TOPO OUT TIME ARGS...   -> prints the job ID
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/st2
CTL=/mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/st2
mkdir -p -m 700 "$CTL/ledger" "$CTL/reserve" "$R/slurm"
QDIR=$1 TASK=$2 CASE=$3 TOPO=$4 OUT=$5 TIME=$6; shift 6; ARGS="$*"
[[ "$TASK" =~ ^[A-Za-z0-9._-]+$ && "$TOPO" =~ ^[0-9]+$ ]] || { echo "bad task/topology" >&2; exit 2; }
[[ "$OUT" == "$R/runs/"* && ( -z "$QDIR" || "$QDIR" == "$R/queue"* ) ]] || { echo "path outside campaign" >&2; exit 2; }
exec 8>"$CTL/lock-$TASK"; flock -n 8 || { echo "locked $TASK" >&2; exit 3; }
for f in "$CTL/ledger/$TASK.json" "$CTL/reserve/$TASK" "$OUT/$CASE.json"; do
  [ -e "$f" ] && { echo "exists: $f" >&2; exit 4; }
done
[ "$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,"",$2); print $2}')" = galvani ] || { echo "not galvani" >&2; exit 5; }
NONCE=st2-$(python3 -c 'import uuid;print(uuid.uuid4().hex[:12])')
( set -o noclobber; echo "$NONCE $(date -u +%FT%TZ)" > "$CTL/reserve/$TASK" ); chmod 600 "$CTL/reserve/$TASK"
squeue -u "$USER" -h -o "%k" | grep -qx -- "$NONCE" && { echo "nonce in queue" >&2; exit 6; }
SCRIPT=$(cat "$R/src/job.sbatch"); SHA=$(printf '%s\n' "$SCRIPT" | sha256sum | cut -c1-64)
OUTJ=$(printf '%s\n' "$SCRIPT" | sbatch --hold --parsable --account=gehler --partition=a100-galvani --qos=normal \
  --comment="$NONCE" --job-name="l2d-st2-$CASE" --time="$TIME" \
  --export=ALL,ST2_CASE="$CASE",ST2_T="$TOPO",ST2_OUT="$OUT",ST2_QDIR="$QDIR",ST2_ARGS="$ARGS")
JOB=${OUTJ%%;*}
[[ "$JOB" =~ ^[0-9]+$ ]] || { echo "bad sbatch reply $OUTJ" >&2; exit 7; }
( set -o noclobber; printf '{"task":"%s","nonce":"%s","job_id":"%s","cluster":"galvani","user":"%s","account":"gehler","partition":"a100-galvani","qos":"normal","script_sha256":"%s","case":"%s","topology_seed":"%s","args":"%s","out":"%s","time":"%s","submitted_utc":"%s"}\n' \
  "$TASK" "$NONCE" "$JOB" "$USER" "$SHA" "$CASE" "$TOPO" "$ARGS" "$OUT" "$TIME" "$(date -u +%FT%TZ)" \
  > "$CTL/ledger/$TASK.json" ); chmod 600 "$CTL/ledger/$TASK.json"
grep -q "\"job_id\":\"$JOB\"" "$CTL/ledger/$TASK.json" || { echo "ledger readback failed" >&2; exit 8; }
J=$(scontrol show job "$JOB")
ok=1
for kv in "Account=gehler" "Partition=a100-galvani" "QOS=normal" "Comment=$NONCE" "JobState=PENDING"; do
  grep -q "$kv" <<<"$J" || ok=0
done
grep -q "UserId=$USER(" <<<"$J" || ok=0
if [ $ok = 1 ]; then
  scontrol release "$JOB"
  echo "$JOB"
else
  scancel "$JOB"; echo "verification failed; held job $JOB cancelled" >&2; exit 9
fi
