# Recorder smoke lane — 2026-09-20

Authorized as an additional third lane solely to validate trajectory recording.
This is not a method comparison or evidence of improved optimization.

Target: `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. One GPU, four CPUs, 16 GiB, 15 minutes
maximum for the recorder job; preceding zero-Objective infrastructure gate uses
one GPU, two CPUs, 8 GiB, five minutes maximum. No automatic replacement jobs.
Existing science jobs remain independent. Preserve all outputs; no remote cleanup.

Reuse the pinned EXP123 Python environment read-only, as identified in
`lab/correlated_proposals/runtime.json`; no installs or dependency changes.
Freeze all recorder, controller and optimizer bytes in a separate source manifest.
Use the held-submit controller and immutable unique task/nonce identities.

Public reused topology seed 402; optimizer seed 130101. Native compatible rank4
with global-step correction (the existing attributed reset-age adapter).
This smoke uses eight random starts, no dataset donors or initial screening,
selection at 25% and 50%, and an elite hop at 65% of a 120-second scored budget.
These deliberate smoke settings exercise ancestry and resets quickly; they do
not reproduce a scientific campaign configuration. Pre-clock warmup remains
instance-independent. No extra landscape evaluations are added.

Before the first evaluation: persist allocation/runtime/evaluator/source hashes,
separate seeds, exact settings, cache/determinism state. After start_logging:
persist public problem specification, parameter bounds/order and base hash.
Record all accepted main-loop vectors, losses, feasibility, candidate identities,
evaluation counts and observation times; record exact archive-parent references,
donor identity where supported, and moment-reset events separately.

Success requires at least three measured populations, a selection replacement,
an elite-hop replacement and a moment reset, valid parent references, a durable
terminal stream and source/result hashes. Reconstruct loss and feasibility from
the Objective history and compare against every recorded batch. Export and load
the measured trajectory in the browser. Report recorder time and bytes without
claiming zero overhead; a four-hour storage/throughput gate is not implied.

Stop on source, runtime, identity, recorder validation or scheduler failures.
Report queueing separately from execution and validation. Never infer complete
landscape knowledge from this trace: only visited positions have measured loss.
