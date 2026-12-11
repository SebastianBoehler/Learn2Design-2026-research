#!/bin/bash
# Agent toolkit Galvani controller (docs/operations/mlcloud.md contract; lab/hx5/galvani/submit.sh with the lab root
# and two kinds): lock, nonce reservation, no-clobber ledger, hash-checked script bytes on stdin, held submit,
# scontrol verification, release of that job only.
#   submit.sh TASK NAME KIND METHOD TOPO OSEED BUDGET OUT TIME [FLAGS...]  -> prints the job ID (METHOD relative to $R)
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab
CTL=/mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/lab
mkdir -p -m 700 "$CTL/ledger" "$CTL/reserve" "$R/slurm"
TASK=$1 NAME=$2 KIND=$3 METHOD=$4 TOPO=$5 OSEED=$6 BUD=$7 OUT=$8 TIME=$9; shift 9; FLAGS="$*"
[[ "$TASK" =~ ^[A-Za-z0-9._-]+$ && "$NAME" =~ ^[A-Za-z0-9._-]+$ && "$KIND" =~ ^(search|runner)$ ]] || { echo "bad task/name/kind" >&2; exit 2; }
[[ "$METHOD" =~ ^methods/[A-Za-z0-9._/-]+\.py$ && "$FLAGS" =~ ^[A-Za-z0-9._=:\ -]*$ ]] || { echo "bad method/flags" >&2; exit 2; }
[[ "$TOPO" =~ ^[0-9]+$ && "$OSEED" =~ ^[0-9]+$ && "$BUD" =~ ^[0-9]+$ ]] || { echo "bad numbers" >&2; exit 2; }
[[ "$OUT" == "$R/runs/"* && -f "$R/$METHOD" ]] || { echo "path outside campaign or method missing" >&2; exit 2; }
exec 8>"$CTL/lock-$TASK"; flock -n 8 || { echo "locked $TASK" >&2; exit 3; }
for f in "$CTL/ledger/$TASK.json" "$CTL/reserve/$TASK" "$OUT/$NAME/result.json"; do
  [ -e "$f" ] && { echo "exists: $f" >&2; exit 4; }
done
[ "$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,"",$2); print $2}')" = galvani ] || { echo "not galvani" >&2; exit 5; }
NONCE=lab-$(python3 -c 'import uuid;print(uuid.uuid4().hex[:12])')
( set -o noclobber; echo "$NONCE $(date -u +%FT%TZ)" > "$CTL/reserve/$TASK" ); chmod 600 "$CTL/reserve/$TASK"
squeue -u "$USER" -h -o "%k" | grep -qx -- "$NONCE" && { echo "nonce in queue" >&2; exit 6; }
SCRIPT=$(cat "$R/src/lab/job.sbatch"); SHA=$(printf '%s\n' "$SCRIPT" | sha256sum | cut -c1-64)
MSHA=$(sha256sum "$R/$METHOD" | cut -c1-64)
OUTJ=$(printf '%s\n' "$SCRIPT" | sbatch --hold --parsable --account=gehler --partition=a100-galvani --qos=normal \
  --comment="$NONCE" --job-name="l2d-lab-$NAME" --time="$TIME" \
  --export=ALL,LAB_NAME="$NAME",LAB_KIND="$KIND",LAB_METHOD="$METHOD",LAB_T="$TOPO",LAB_O="$OSEED",LAB_BUD="$BUD",LAB_OUT="$OUT",LAB_FLAGS="$FLAGS")
JOB=${OUTJ%%;*}
[[ "$JOB" =~ ^[0-9]+$ ]] || { echo "bad sbatch reply $OUTJ" >&2; exit 7; }
( set -o noclobber; printf '{"task":"%s","nonce":"%s","job_id":"%s","cluster":"galvani","user":"%s","account":"gehler","partition":"a100-galvani","qos":"normal","script_sha256":"%s","name":"%s","kind":"%s","method":"%s","method_sha256":"%s","topology_seed":"%s","optimizer_seed":"%s","budget":"%s","flags":"%s","out":"%s","time":"%s","submitted_utc":"%s"}\n' \
  "$TASK" "$NONCE" "$JOB" "$USER" "$SHA" "$NAME" "$KIND" "$METHOD" "$MSHA" "$TOPO" "$OSEED" "$BUD" "$FLAGS" "$OUT" "$TIME" "$(date -u +%FT%TZ)" \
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
  echo "$JOB $MSHA"
else
  scancel "$JOB"; echo "verification failed; held job $JOB cancelled" >&2; exit 9
fi
