#!/bin/bash
# GM1: after local sampling of all ten fresh-3 targets, sync starts and submit the remaining grouped sweep jobs.
cd /Users/sebastianboehler/Documents/GitHub/Learn2Design-2026
until [ -s .journal/day-review-20261011/fused2/data/gm1-20261129/starts-xf3/summary.json ]; do sleep 60; done
while pgrep -f "galvani.py submit xf3" >/dev/null; do sleep 60; done
.venv/bin/python lab/gm1/galvani.py sync .journal/day-review-20261011/fused2/data/gm1-20261129/starts-xf3 xf3
.venv/bin/python lab/gm1/galvani.py submit xf3 lib,gm,gmsnap,gmw2 --grouped
