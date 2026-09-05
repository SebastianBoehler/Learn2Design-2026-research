# Four-hour parallel comparison — prospective protocol

Prepared September5 while EXP082/085 run. This specifies the next diagnostic,
not a deployed campaign. Runtime/source packaging and tests remain required.

## Question and matrix

Does parallel archive Adam benefit from the full four-hour refinement window,
relative to exact submission48, with the existing20%/60% reset schedule fixed?

Use fresh development topologies360/361, optimizer seeds86101/86102 and separate
proposal seeds86201/86202. These topology seeds do not appear as prior protocol
topology constants in the checkout. Draw a16-member population per topology using
the same proposal procedure as EXP085. Control receives member0; parallel4/8 get
the first4/8 members. Freeze GPU-derived proposal hashes before scored evaluation.

| Topology | Arm order | Scored seconds per arm |
|---|---|---:|
| 360 | control, parallel4, parallel8 | 14,400 |
| 361 | parallel8, parallel4, control | 14,400 |

This is six independent fresh-process workers,24science GPU-hours, on one GPU
after EXP082 completes. No overlapping long allocation. Final wall limit must
cover measured setup/warmup overhead from EXP085, without reserving a week.
Source/dependency/GPU compatibility and nested starts are shared gates.

## Implementation boundaries

Control is byte-identical submission48, SHA256
`97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`.
The new reusable parallel implementation must preserve EXP085's arithmetic and
own-chain feasible-archive resets, while accepting the four-hour Objective budget.
Do not modify running EXP085 or import its historical runner as a shared library.
Freeze the new implementation and demonstrate matched arithmetic/admission tests.
No corpus, cross-chain cloning, new reset timing or curvature in these arms.

Persist complete loss/feasibility/time traces and per-chain minima, plus the exact
initial/base/source/runtime fingerprints. Keep durable checkpoints during four-hour
workers, not only at exit. Resume/retry is not automatic. Expired calls cannot
alter parameters, archives or counts; incomplete batches are errors. Validate
individual rows immediately; isolate result failures while shared identity failures
stop the campaign. An incomplete matrix cannot pass as a successful comparison.

## Readout and decision

Extract best feasible loss at1h/2h/4h from each completed trace, with no extra
evaluations. Report parallel-minus-control by topology, mean/median, win count,
worst harm and evaluations/member. Report missing feasible values explicitly.
Do not treat checkpoints or optimizer chains as independent topology samples.

The short EXP085 profile determines runtime feasibility, not which arm has the
best final loss. If n4 or n8 fails runtime gates, revise this protocol before
launch rather than silently dropping its rows. Do not add n16 solely because its
eight-minute loss happens to look good. Full-runtime evidence may nominate one
candidate for untouched five-pair confirmation; two topologies cannot establish
generalization or authorize submission. Preserve40GPUh and final review time.


## Local implementation checkpoint

`lab/parallel_optimizer.py` preserves the frozen EXP085 arithmetic and adds
required durable progress callbacks every60 scored seconds. The active EXP085
source remains unchanged. Two focused checks establish identical trace/reset/
incumbent output against the frozen profile on a controlled clock, and propagate
storage failure rather than concealing it. The future worker must attach source,
base and runtime identity to each persisted checkpoint. This does not yet provide
an executable four-hour campaign or authorize launching one.


The future public-context helper `lab/parallel_context.py` has passed actual
CPU zero-evaluation preparation on topology360 (186parameters) and361
(193parameters), producing16 nested starts per topology with separate optimizer
and proposal seeds. Evidence: `run_data/round2/parallel_four_hour_zero_eval.json`.
CPU hashes are provenance, not a replacement for a fresh GPU identity probe.
All GPU preparation must run in an exiting probe child; the controller must stay
GPU-free, as now verified by EXP085R's live parent/probe gates.

`lab/analysis/parallel_depth.py` reconstructs1h/2h/4h feasible incumbents and
evaluations per chain from completed traces. Seven focused checks cover cutoff
boundaries, future/infeasible loss exclusion, missing feasible points, incomplete
workers and invalid clocks/counts. It is a numerical readout helper; the future
campaign validator must separately bind source/runtime/base identity and final
incumbents before accepting a row. No active campaign imports this helper.

Exact-control interface reviewed September5: its source hash still matches the
submitted hash above. `MyAlgorithm.optimize` accepts `init_params` and
`random_seed`, calls its own `prepare`, warms the scalar evaluator and starts
logging itself. The future worker must pass population member0 explicitly and
must not start logging before invoking this method. Capture accepted evaluations
through the Objective boundary without changing the submitted optimizer bytes;
verify that instrumentation preserves evaluation results and admission counts.
Installed dfbench source was located with an ignore-aware search on September5.
`OptimizationAlgorithm.prepare` sets space mode, algorithm label, Objective seed,
Python/NumPy RNG seeds and returns a JAX key; it does not start logging or evaluate.
Pass the frozen optimizer seed explicitly to avoid its system-random default.
The separately seeded, already generated proposal member remains the explicit
initial parameter. The deployed evaluator fingerprint must still match preflight.

`lab/scalar_trace.py` now captures accepted scalar evaluations and60-second
progress callbacks around the exact optimizer's Objective method. It returns the
original result unchanged, makes no extra evaluations, excludes unlogged expired
calls and restores the method even on storage failure. Two focused boundary
checks pass (nine with the depth readout suite). Actual evaluator/control replay
and instrumentation overhead still need verification before campaign freeze.

The exact hash-verified submitted optimizer has now run with and without scalar
capture on a deterministic quadratic clock using actual JAX/Optax. All12
parameter updates match exactly, including the20/60 reset boundaries; capture
adds no evaluations and writes two progress callbacks. Evidence:
`run_data/round2/exact_control_trace_replay.json`. This verifies adapter arithmetic
and call semantics, not physical-evaluator behavior or GPU instrumentation cost.

`lab/parallel_control.py` now executes a supplied, hash-verified control artifact
and returns the same trace/count/incumbent schema as the parallel helper. It reads
and executes the same buffered bytes, supplies the frozen start/seed and captures
progress without rewriting the optimizer. Its deterministic quadratic-clock replay
matches all12 events from the earlier exact-control replay. Evidence:
`run_data/round2/parallel_control_adapter_replay.json`. No active campaign imports
this adapter. Physical-evaluator and GPU overhead verification remain outstanding.

`lab/parallel_worker.py` now supplies the future probe/worker CLI for the fixed
360/361 control/n4/n8 matrix. It binds source/runtime/public-context identity,
checks parent GPU isolation, persists progress and failures, and reconstructs
1h/2h/4h readouts before accepting a worker. Eleven focused worker/readout/capture
checks pass. This adds an executable worker, not a deployed campaign: the
GPU-free sequential runner, pinned bootstrap and Slurm package remain to prepare.
No four-hour allocation has been submitted.

`lab/parallel_run.py` now sequences the six fixed workers in fresh processes,
uses an exiting probe, reconstructs each row and preserves independent failures.
Its parent import path is verified JAX-free. The existing11 worker/readout/capture
checks still pass; runner failure-isolation tests and the pinned bootstrap/Slurm
package remain outstanding. No allocation is authorized or submitted by this CLI.

Three runner failure-scope checks now pass: an identity-bound worker failure
continues the other five rows but fails the overall matrix; shared identity drift
or missing worker output stops immediately. Each case leaves a durable failed
summary. The existing allocation remains unchanged.

The future GPU probe now binds each arm's exact initial parameter bytes, including
nested4/8 populations. Worker and independent runner checks reject a different
start; the control row must also carry the submitted artifact hash. Six focused
worker/runner checks pass, including explicit initial-state corruption rejection.

Pinned bootstrap is prepared in `lab/parallel_bootstrap.py`. A dependency-free
`lab/parallel_identity.py` binds bootstrap, runner, worker, analysis and this
protocol before execution. Bootstrap/runner imports remain JAX-free; six focused
runner/worker checks pass after the extraction. Slurm packaging and allocation
preflight remain outstanding; no new GPU job has been submitted.
