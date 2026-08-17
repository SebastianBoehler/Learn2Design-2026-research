# EXP-051 preregistration snapshot

EXP-051 compares the exact Codabench submission 48 algorithm against plain
strict-clock clipped Adam 0.2 on ten fresh paired topology seeds 137 through
146. Each arm receives 1,200 scored seconds and paired arms share optimizer
seed 51101. Arm order alternates by topology.

The primary challenge-aligned decision is candidate-minus-control arithmetic
mean below zero with a one-sided paired-bootstrap 95% upper bound below zero.
Win count, median delta, worst regression, and absolute means are reported but
win count is not a veto because the challenge objective is the ten-topology
arithmetic mean.

Prefix checkpoints at 10%, 25%, 50%, 75%, and 100% are diagnostic only. They
must not stop arms. W&B publication happens only after the scored clock and raw
JSON persistence. The hard RunPod balance floor is $4. Basin hopping, dynamic
timing, third resets, generators, surrogates, donors, and portfolios are out of
scope.
