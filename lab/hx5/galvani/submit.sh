#!/bin/bash
# HX5 Galvani controller (docs/operations/mlcloud.md contract; GS1-G's submit.sh with HX5 paths and one kind):
# lock, nonce reservation, no-clobber ledger, hash-checked script bytes on stdin, held submit, scontrol verification,
# release of that job only.
#   submit.sh TASK NAME CAND TOPO OSEED BUDGET OUT TIME   -> prints the job ID   (CAND relative to $R)
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx5
CTL=/mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/hx5
mkdir -p -m 700 "$CTL/ledger" "$CTL/reserve" "$R/slurm"
TASK=$1 NAME=$2 CAND=$3 TOPO=$4 OSEED=$5 BUD=$6 OUT=$7 TIME=$8
[[ "$TASK" =~ ^[A-Za-z0-9._-]+$ && "$NAME" =~ ^[A-Za-z0-9._-]+$ && "$CAND" =~ ^cands/[A-Za-z0-9._/-]+\.py$ ]] || { echo "bad task/name/cand" >&2; exit 2; }
[[ "$TOPO" =~ ^[0-9]+$ && "$OSEED" =~ ^[0-9]+$ && "$BUD" =~ ^[0-9]+$ ]] || { echo "bad numbers" >&2; exit 2; }
[[ "$OUT" == "$R/runs/"* && -f "$R/$CAND" ]] || { echo "path outside campaign or candidate missing" >&2; exit 2; }
exec 8>"$CTL/lock-$TASK"; flock -n 8 || { echo "locked $TASK" >&2; exit 3; }
for f in "$CTL/ledger/$TASK.json" "$CTL/reserve/$TASK" "$OUT/$NAME/result.json"; do
  [ -e "$f" ] && { echo "exists: $f" >&2; exit 4; }
done
[ "$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,"",$2); print $2}')" = galvani ] || { echo "not galvani" >&2; exit 5; }
NONCE=hx5-$(python3 -c 'import uuid;print(uuid.uuid4().hex[:12])')
( set -o noclobber; echo "$NONCE $(date -u +%FT%TZ)" > "$CTL/reserve/$TASK" ); chmod 600 "$CTL/reserve/$TASK"
squeue -u "$USER" -h -o "%k" | grep -qx -- "$NONCE" && { echo "nonce in queue" >&2; exit 6; }
SCRIPT=$(cat "$R/src/hx5/job.sbatch"); SHA=$(printf '%s\n' "$SCRIPT" | sha256sum | cut -c1-64)
CSHA=$(sha256sum "$R/$CAND" | cut -c1-64)
OUTJ=$(printf '%s\n' "$SCRIPT" | sbatch --hold --parsable --account=gehler --partition=a100-galvani --qos=normal \
  --comment="$NONCE" --job-name="l2d-hx5-$NAME" --time="$TIME" \
  --export=ALL,HX5_NAME="$NAME",HX5_CAND="$CAND",HX5_T="$TOPO",HX5_O="$OSEED",HX5_BUD="$BUD",HX5_OUT="$OUT")
JOB=${OUTJ%%;*}
[[ "$JOB" =~ ^[0-9]+$ ]] || { echo "bad sbatch reply $OUTJ" >&2; exit 7; }
( set -o noclobber; printf '{"task":"%s","nonce":"%s","job_id":"%s","cluster":"galvani","user":"%s","account":"gehler","partition":"a100-galvani","qos":"normal","script_sha256":"%s","name":"%s","cand":"%s","cand_sha256":"%s","topology_seed":"%s","optimizer_seed":"%s","budget":"%s","out":"%s","time":"%s","submitted_utc":"%s"}\n' \
  "$TASK" "$NONCE" "$JOB" "$USER" "$SHA" "$NAME" "$CAND" "$CSHA" "$TOPO" "$OSEED" "$BUD" "$OUT" "$TIME" "$(date -u +%FT%TZ)" \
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
