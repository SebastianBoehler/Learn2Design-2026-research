#!/bin/bash
cd /workspace/artifacts/video-studio/learn2design-lesson/sim
PY=../../learn2design-longform/sim/.venv/bin/python
while pgrep -f "queue.sh" >/dev/null; do sleep 10; done
$PY names.py > names.log 2>&1
