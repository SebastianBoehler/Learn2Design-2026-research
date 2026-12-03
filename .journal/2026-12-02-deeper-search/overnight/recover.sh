#!/bin/bash
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
campaign=$(dirname "$here")

recover() {
    local alias_name=$1 account=$2 id=$3 remote=$4 target=$5
    local entry state
    local ssh_flags=(-o BatchMode=yes -o ConnectTimeout=8)
    local transport="ssh -o BatchMode=yes -o ConnectTimeout=8"
    if [[ $alias_name == cineca-leonardo ]]; then
        ssh_flags+=(-o "ControlPath=$HOME/.ssh/hx1-cm-%C")
        transport+=" -o ControlPath=$HOME/.ssh/hx1-cm-%C"
    fi
    if ! entry=$(ssh "${ssh_flags[@]}" "$alias_name" \
        "sacct -XnP -j '$id' -o JobIDRaw,Account,State,ExitCode,Elapsed" | awk -F'|' -v id="$id" -v account="$account" '$1 == id && $2 == account {print}'); then
        printf '%s %s accounting unavailable\n' "$alias_name" "$id" >&2
        return 0
    fi
    if [[ -z $entry ]]; then
        printf '%s %s has no matching accounting row\n' "$alias_name" "$id" >&2
        return 0
    fi
    printf '%s %s\n' "$alias_name" "$entry"
    state=$(printf '%s\n' "$entry" | cut -d'|' -f3)
    case "$state" in PENDING|RUNNING|COMPLETING|CONFIGURING|SUSPENDED) return 0 ;; esac
    rsync -a -e "$transport" --ignore-existing \
        --include='attempt.json' --include='submission.json' --include='identity.json' \
        --include='runtime*.json' --include='terminal.json' --include='result.json' --include='outcome.json' \
        --include='checkpoint.npz' --include='endpoint.npz' --include='default.json' --include='deterministic.json' \
        --include='logs/' --include='logs/*' --exclude='*' "$alias_name:$remote/" "$target/"
}

ferranti=/weka/gehler/gfh527/learn2design/deeper-search-20261202
galvani=/mnt/lustre/work/gehler/gfh527/deeper-search-20261202
leonardo=/leonardo_work/AIFAC_P02_1675/l2d/deeper-search-20261202
status=0
recover mlcloud-ferranti gehler 528717 "$ferranti/f4-c1" "$campaign/ferranti/f4-c1" || status=1
recover mlcloud-galvani gehler 3190769 "$galvani/f4-c2" "$campaign/galvani/f4-c2" || status=1
recover cineca-leonardo aifac_p02_1675 65979028 "$leonardo/f4-c3" "$campaign/leonardo/f4-c3" || status=1
recover mlcloud-ferranti gehler 528723 "$ferranti/replay-trace" "$here/ferranti" || status=1
recover cineca-leonardo aifac_p02_1675 65980394 "$leonardo/replay-trace" "$here/leonardo" || status=1
exit "$status"
