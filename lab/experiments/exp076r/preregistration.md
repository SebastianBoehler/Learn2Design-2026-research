# EXP-076R — infrastructure-only retry of frozen EXP-076

## Scope and authority

EXP-076R is authorized by the user after EXP-076 failed during environment setup with zero
Objective evaluations. The EXP-076 scientific executor, task IDs, authorities, optimizer code,
270-second budgets, ordering, seeds, fingerprints, Stage-A gates, and conditional Stage-B p2/p4/p8
matrix remain byte-identical and are identified by the frozen EXP-076 campaign source fingerprint.
EXP-076R changes only the controller evidence root and environment setup path.

The retry MUST use `lab/campaigns/resilient_remote_tasks.py`. Every nonzero worker result must be
fetched, exact-hashed, and durably manifested before exact-ID/name cleanup. Frozen EXP-076 bytes
and `run_data/exp076_public_naadam/` MUST NOT be modified.

## Corrective setup gate

- Retain the exact secure RunPod H100 SXM 80 GB resource, pinned container digest, CUDA >=13 gate,
  $3.29/h offer, 5,700-second provider termination deadline, $5.50 total-exposure cap, and $4 balance
  floor.
- Require zero active pods immediately before creation.
- Bootstrap a pinned `uv==0.9.5` from public PyPI and create an isolated Python 3.11 virtual
  environment at `/opt/l2d-exp076r`.
- Persist base and target interpreter identity, disk availability, public index, complete command
  stdout/stderr, pip compatible-tag diagnostics, resolver output, `pip check`, and `pip freeze`.
- Setup success requires Python 3.11 and the unchanged EXP-076 scientific source fingerprint.
- A setup or probe failure authorizes no scientific conclusion.

## Frozen decision gates

Stage A remains nine p1 tasks: submission-48, official NAAdam, and reset-NAAdam on untouched
topology/optimizer pairs (328, 76101) and (329, 76102), plus the exact repeat of (328, 76101).
Reset qualifies only when both independent deltas are negative, their mean is <= -0.10, and both
primary/repeat topology-328 deltas are negative. The selected NAAdam family advances only when both
independent deltas versus submission-48 are negative, their mean is <= -0.20, and both exact-repeat
deltas are negative.

Only after Stage A passes may the selected family run independent, non-sharing p2/p4/p8 chains on
(328, 76101) for 270 seconds each in fixed p2, p4, p8 order. Loss is descriptive; nominate the
smallest population reaching >=1.8x p1 throughput. No p16/p32, four-hour run, Codabench submission,
W&B mutation, latenttrace mutation, or automatic scientific relaunch is authorized.
