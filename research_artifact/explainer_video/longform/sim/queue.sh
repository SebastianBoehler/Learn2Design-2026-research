#!/bin/bash
cd /workspace/artifacts/video-studio/learn2design-longform/sim
while ! grep -q "rel1e-6:tuning" fam.log; do sleep 20; done
pkill -f "python fam.py"; sleep 3
.venv/bin/python cut_tuning.py > cut_tuning.log 2>&1
