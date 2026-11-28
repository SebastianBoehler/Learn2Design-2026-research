#!/bin/bash
# HX4 Galvani controller (copy of lab/dl1/galvani/submit.sh; root sb/hx4, controller dir hx4, library fixed to lib-v5) (docs/operations/mlcloud.md contract): lock, nonce, no-clobber ledger, hash-checked
# script bytes on stdin, held submit, scontrol verification, release of the exact job only.
#   submit.sh TASK MODE NAME SEED OSEED CAND BUDGET OUT TIME CPUS LIB   -> prints the job ID (CPUS default 8)
set -euo pipefail
umask 077
R=/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx4
CTL=/mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/hx4
mkdir -p -m 700 "$CTL/ledger" "$CTL/reserve" "$R/slurm"
TASK=$1 MODE=$2 NAME=$3 SEED=$4 OSEED=$5 CAND=$6 BUDGET=$7 OUT=$8 TIME=$9 CPUS=${10:-8} LIB=${11:?library}
[[ "$CPUS" =~ ^(8|16)$ ]] || { echo "bad cpus" >&2; exit 2; }
[[ "$LIB" == assets/lib-v5.json ]] || { echo "bad lib" >&2; exit 2; }
[[ "$OSEED" =~ ^[0-9]+$ && "$SEED" =~ ^[0-9]+$ ]] || { echo "bad seed" >&2; exit 2; }
[[ "$TASK" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad task" >&2; exit 2; }
[[ "$OUT" == "$R/runs/"* ]] || { echo "out outside campaign" >&2; exit 2; }
exec 9>"$CTL/lock-$TASK"; flock -n 9 || { echo "locked $TASK" >&2; exit 3; }
for f in "$CTL/ledger/$TASK.json" "$CTL/reserve/$TASK" "$OUT/$NAME.json"; do
  [ -e "$f" ] && { echo "exists: $f" >&2; exit 4; }
done
[ "$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,"",$2); print $2}')" = galvani ] || { echo "not galvani" >&2; exit 5; }
NONCE=hx4-$(python3 -c 'import uuid;print(uuid.uuid4().hex[:12])')
( set -o noclobber; echo "$NONCE $(date -u +%FT%TZ)" > "$CTL/reserve/$TASK" ); chmod 600 "$CTL/reserve/$TASK"
squeue -u "$USER" -h -o "%k" | grep -qx -- "$NONCE" && { echo "nonce in queue" >&2; exit 6; }
SCRIPT=$(cat "$R/src/job.sbatch"); SHA=$(printf '%s\n' "$SCRIPT" | sha256sum | cut -c1-64)
OUTJ=$(printf '%s\n' "$SCRIPT" | sbatch --hold --parsable --account=gehler --partition=a100-galvani --qos=normal \
  --comment="$NONCE" --job-name="l2d-hx4-$TASK" --time="$TIME" --cpus-per-task="$CPUS" --mem=$((8 * CPUS))G \
  --export=ALL,HX1_MODE="$MODE",HX1_NAME="$NAME",HX1_SEED="$SEED",HX1_OSEED="$OSEED",HX1_CAND="$CAND",HX1_BUDGET="$BUDGET",HX1_OUT="$OUT",DL1_LIB="$LIB")
JOB=${OUTJ%%;*}
[[ "$JOB" =~ ^[0-9]+$ ]] || { echo "bad sbatch reply $OUTJ" >&2; exit 7; }
( set -o noclobber; printf '{"task":"%s","nonce":"%s","job_id":"%s","cluster":"galvani","user":"%s","account":"gehler","partition":"a100-galvani","qos":"normal","script_sha256":"%s","library":"%s","mode":"%s","name":"%s","topology_seed":"%s","optimizer_seed":"%s","candidate":"%s","candidate_sha256":"%s","budget":"%s","out":"%s","time":"%s","submitted_utc":"%s"}\n' \
  "$TASK" "$NONCE" "$JOB" "$USER" "$SHA" "$LIB" "$MODE" "$NAME" "$SEED" "$OSEED" "$CAND" \
  "$( [ "$MODE" = hx4 ] && sha256sum "$R/src/$CAND" | cut -c1-64 )" "$BUDGET" "$OUT" "$TIME" "$(date -u +%FT%TZ)" \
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
