#!/bin/bash
# GX1: insert the PE R4 lines (FILE) right after QDIR's pointer, under next.sh's queue lock, once lambda is fixed
# (protocol). Lines already launched are untouched; refuses if any FILE line is already in tasks.txt.
#   insert.sh QDIR FILE
set -euo pipefail
umask 077
QDIR=$1 FILE=$2
exec 7>"$QDIR/lock"; flock -w 120 7
P=$(cat "$QDIR/ptr"); P=${P:-0}
while read -r n _; do grep -q "^$n " "$QDIR/tasks.txt" && { echo "already queued: $n" >&2; exit 3; }; done < "$FILE"
cp "$QDIR/tasks.txt" "$QDIR/tasks.before-insert.txt"
{ head -n "$P" "$QDIR/tasks.txt"; cat "$FILE"; tail -n +"$((P + 1))" "$QDIR/tasks.txt"; } > "$QDIR/tasks.new"
mv "$QDIR/tasks.new" "$QDIR/tasks.txt"
echo "$(date -u +%FT%TZ) login inserted $(wc -l < "$FILE") lines from $(basename "$FILE") after line $P" >> "$QDIR/next.log"
