#!/bin/bash
# CPU smokes for the zero-shot arms (Oct 23), one at a time. Run from fused2/.
export JAX_PLATFORMS=cpu XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONPATH=$HOME/Documents/GitHub/differometor-fast/src:.
V=../../../.venv/bin/python; D=data/zs-smoke-20261023
X="nice -n 10 $V fused_runner.py --k-steps 32 --commit-rows 4 --topology-seed 734878586 --optimizer-seed 2026102301 --budget 600"
E="--library assets/lib-empty.json"; W="--screen-scale 2 --natives 48"
# Z3 ran first, separately: $X --out $D/Z3 $E --start-sampler physics $W
# Z5 below slept mid-run (objective clock 753 s vs process wall 300 s); kept as Z5-slept/, rerun after
# adding --deflate-min-steps (default 50) under: caffeinate -i -s $X --out $D/Z5 $E --deflate
$X --out $D/Z1 $E --start-sampler structure $W > $D/Z1.log 2>&1; echo Z1 $?
$X --out $D/Z4 $E --start-sampler physics $W --dedup mlsl > $D/Z4.log 2>&1; echo Z4 $?
$X --out $D/Z5 $E --deflate > $D/Z5.log 2>&1; echo Z5 $?
$X --out $D/B $E > $D/B.log 2>&1; echo B $?
nice -n 10 $V homotopy_runner.py --topology-seed 734878586 --optimizer-seed 2026102301 --budget 600 --out $D/Z2 \
  --fraction 0.3 --margin 4 --top 32 -- --k-steps 32 --commit-rows 4 > $D/Z2.log 2>&1; echo Z2 $?
