#!/bin/bash
cd /workspace/artifacts/video-studio/learn2design-lesson/sim
PY=../../learn2design-longform/sim/.venv/bin/python
while pgrep -f "probe_t.py" >/dev/null; do sleep 5; done
$PY grid.py > grid.log 2>&1
$PY line.py > line.log 2>&1
