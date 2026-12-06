#!/bin/bash
# Agent toolkit controller for the extra clusters (Leonardo, Ferranti; docs/operations/mlcloud.md contract, same steps
# as lab/agentkit/galvani/submit.sh): lock, nonce reservation, no-clobber ledger, hash-checked script bytes on stdin,
# held submit with explicit account/partition/QOS, scontrol verification, release of that job only. The cluster's
# literal values come from cluster.env next to this script (versioned in lab/agentkit/<cluster>/).
#   submit.sh TASK NAME KIND METHOD TOPO OSEED BUDGET OUT TIME [FLAGS...]  -> prints "JOB METHOD_SHA256"
set -euo pipefail
umask 077
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=/dev/null
. "$HERE/cluster.env"
: "${CLUSTER:?}" "${ACCOUNT:?}" "${PARTITION:?}" "${QOS:?}" "${R:?}" "${CTL:?}"
[ "$CLUSTER" != leonardo ] || [ "$ACCOUNT" = aifac_p02_1675 ] || { echo "Leonardo account must be aifac_p02_1675" >&2; exit 2; }
[ "$ACCOUNT" != aifac_p02_1636 ] || { echo "account aifac_p02_1636 is forbidden" >&2; exit 2; }
mkdir -p -m 700 "$CTL/ledger" "$CTL/reserve" "$R/slurm"
TASK=$1 NAME=$2 KIND=$3 METHOD=$4 TOPO=$5 OSEED=$6 BUD=$7 OUT=$8 TIME=$9; shift 9; FLAGS="$*"
[[ "$TASK" =~ ^[A-Za-z0-9._-]+$ && "$NAME" =~ ^[A-Za-z0-9._-]+$ && "$KIND" =~ ^(search|runner)$ ]] || { echo "bad task/name/kind" >&2; exit 2; }
# FLAGS: plain tokens only; the one path allowed is a donor library outside the engine tree (LIB6, Dec 6 2026)
[[ "$METHOD" =~ ^methods/[A-Za-z0-9._/-]+\.py$ && ( "$FLAGS" =~ ^[A-Za-z0-9._=,\ -]*$ ||
   "$FLAGS" =~ ^--library\ \.\./libs/[A-Za-z0-9_-]+\.json$ ) ]] || { echo "bad method/flags" >&2; exit 2; }
[[ "$TOPO" =~ ^[0-9]+$ && "$OSEED" =~ ^[0-9]+$ && "$BUD" =~ ^[0-9]+$ && "$TIME" =~ ^[0-9:]+$ ]] || { echo "bad numbers" >&2; exit 2; }
[[ "$OUT" == "$R/runs/"* && -f "$R/$METHOD" ]] || { echo "path outside campaign or method missing" >&2; exit 2; }
exec 8>"$CTL/lock-$TASK"; flock -n 8 || { echo "locked $TASK" >&2; exit 3; }
for f in "$CTL/ledger/$TASK.json" "$CTL/reserve/$TASK" "$OUT/$NAME/result.json"; do
  [ -e "$f" ] && { echo "exists: $f" >&2; exit 4; }
done
[ "$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,"",$2); print $2}')" = "$CLUSTER" ] || { echo "not $CLUSTER" >&2; exit 5; }
NONCE=lab-$(head -c 6 /dev/urandom | od -An -tx1 | tr -d ' \n')
( set -o noclobber; echo "$NONCE $(date -u +%FT%TZ)" > "$CTL/reserve/$TASK" ); chmod 600 "$CTL/reserve/$TASK"
squeue -u "$USER" -h -o "%k" | grep -qx -- "$NONCE" && { echo "nonce in queue" >&2; exit 6; }
SCRIPT=$(cat "$R/src/lab/job.sbatch"); SHA=$(printf '%s\n' "$SCRIPT" | sha256sum | cut -c1-64)
MSHA=$(sha256sum "$R/$METHOD" | cut -c1-64)
OUTJ=$(printf '%s\n' "$SCRIPT" | sbatch --hold --parsable --account="$ACCOUNT" --partition="$PARTITION" --qos="$QOS" \
  --comment="$NONCE" --job-name="l2d-lab-$NAME" --time="$TIME" \
  --export=ALL,LAB_NAME="$NAME",LAB_KIND="$KIND",LAB_METHOD="$METHOD",LAB_T="$TOPO",LAB_O="$OSEED",LAB_BUD="$BUD",LAB_OUT="$OUT",LAB_FLAGS="$FLAGS")
JOB=${OUTJ%%;*}
[[ "$JOB" =~ ^[0-9]+$ ]] || { echo "bad sbatch reply $OUTJ" >&2; exit 7; }
( set -o noclobber; printf '{"task":"%s","nonce":"%s","job_id":"%s","cluster":"%s","user":"%s","account":"%s","partition":"%s","qos":"%s","script_sha256":"%s","name":"%s","kind":"%s","method":"%s","method_sha256":"%s","topology_seed":"%s","optimizer_seed":"%s","budget":"%s","flags":"%s","out":"%s","time":"%s","submitted_utc":"%s"}\n' \
  "$TASK" "$NONCE" "$JOB" "$CLUSTER" "$USER" "$ACCOUNT" "$PARTITION" "$QOS" "$SHA" "$NAME" "$KIND" "$METHOD" "$MSHA" "$TOPO" "$OSEED" "$BUD" "$FLAGS" "$OUT" "$TIME" "$(date -u +%FT%TZ)" \
  > "$CTL/ledger/$TASK.json" ); chmod 600 "$CTL/ledger/$TASK.json"
grep -q "\"job_id\":\"$JOB\"" "$CTL/ledger/$TASK.json" || { echo "ledger readback failed" >&2; exit 8; }
J=$(scontrol show job "$JOB")
ok=1
for kv in "Account=$ACCOUNT" "Partition=$PARTITION" "QOS=$QOS" "Comment=$NONCE" "JobState=PENDING"; do
  grep -qi -- "$kv" <<<"$J" || ok=0
done
grep -q "UserId=$USER(" <<<"$J" || ok=0
if [ $ok = 1 ]; then
  scontrol release "$JOB"
  echo "$JOB $MSHA"
else
  scancel "$JOB"; echo "verification failed; held job $JOB cancelled" >&2; exit 9
fi
