# September9 retrospective and daytime follow-up

## Decision

The user authorized two full four-hour runs per lane and accepted results after
17:00. EXP105 uses two concurrent allocations, each running a shared-runtime
native-versus-unchanged-geometry pair. Four scored arms total16GPUh. No new
optimizer parameters or policy are introduced. Each allocation has9h walltime
including setup, with its own5min infrastructure smoke. Queue/setup time is
additional to the eight scored hours. Exact IDs/times appear below after launch.

## What the evidence supports

Our archive20/60 policy improved on basic Adam in EXP051. The stronger public
portfolio then beat our submitted method on all six377–382 development cases.
That large gain belongs to the attributed public recipe. Our contribution must
be measured incrementally against that recipe, not merely against basic Adam.

Fixed learning rate lost both comparisons (EXP096); retain decay. Current-state
survivor selection looked useful initially, then reversed under contemporary
repeats (EXP098); do not promote it. Curvature relay and wider/adaptive restarts
also failed their respective gates. These failures argue against assuming that
more starts, more clever selection or more gradients automatically improve the
terminal score. Earlier successful reset work does not establish a universal
reset rule for this different portfolio.

The surrogate work established the value of bounded numerical scaling. Its
physics features did not meet the frozen improvement gates or demonstrate an
optimization benefit. Training speed does not establish downstream utility.

Geometry improved all three observed endpoints. The clean377/379 pairs improved
by2.96%/3.14%; mean loss delta-0.00920849 missed the preset-0.02 practical gate.
The separate383 comparison improved6.91%, but its NumPy installation identity
differed. These are promising data, not proof of leaderboard rank or a final
candidate. EXP101 remains a failed advancement gate.

The larger early geometry advantage narrowed by4h, while both methods continued
improving. This motivates studying how initial coverage interacts with later
refinement. It does not prove a plateau, identify the causal bottleneck or
justify another reset. The general concept is target hitting time/first-passage
time: how quickly a search reaches useful feasible loss levels. Terminal4h loss
remains primary. Full-state counterfactual data would be needed to learn when
to continue or restart; our existing trace snapshots do not supply those labels.

## Why these four arms

383 geometry then native: repeat the promising effect with one shared runtime.
384 native then geometry: add the missing geometry case with a contemporary
control. Opposite orders balance method position across the two topologies.
The exact original geometry change is retained; no post-hoc tuning. Reusing383
makes it a replication/development test, not untouched confirmation.

Advance to candidate review only if both deltas are negative and their mean is
at most-0.02, after all raw/runtime/screen gates pass. Same practical threshold
as EXP101; no significance claim at n=2. Otherwise close this breadth claim.
Early1h/2h signals and historical comparisons are descriptive only. Never pool
away EXP101's failure or change thresholds to rescue a result.

## Delivery implications (updated after the user's travel clarification)

Today's candidate review target remains18:00. Thursday20:00 becomes an interim
checkpoint. The final evidence and package target is FridaySeptember11 08:00,
for the user's08:00–09:00 Vienna layover review/submission. Aim to finish final
science by07:00, leaving at least an hour for validation and packaging. This adds
roughly12hours of headroom and permits Thursday-night work on two lanes.

The protected confirmation needs five4h+4h pairs:24scored elapsed hours on two
lanes plus setup/queue. Use the additional night for completion or a small number
of justified follow-ups, chosen after prior results. Exact overnight arms are not
yet queued. Preserve40scienceGPUh and12GPUh contingency. Do not tune on reserved
confirmation instances or promote a last-minute unvalidated modification. Build
the best eligible validated artifact at Thursday's checkpoint if available;
Friday remains the final review target, not a guarantee of better rank.

Evidence: research_artifact/evidence/reports/exp102_morning_review_2026-09-09.md,
research_artifact/catalog/experiments.json, and the immutable raw/capture paths
linked there. Exact scientific preregistration:
lab/public_reference/fresh_pairs_preregistration.md.

## Submitted schedule (CEST; setup-dependent estimates)

Source cdbf7a33e6e7d2606640732a10ffdf5c684f9097dc424e2c4fe86040699e5027.
Lane1:383 smoke2861447, science2861448; allocation started09:17:12.
Lane2:384 smoke2861449, science2861450; allocation started09:18:26.
Both infrastructure smokes succeeded; own archive/fingerprint/Slurm submission
validation is retained in run_data/exp105/submission-validation.json. At09:58,
both allocations actively score and scientific runtime/base/zero-evaluation
gates pass: run_data/exp105/start-validation-20260909-0958.json.
Estimated first arms13:30–13:45; complete pairs17:30–17:45; review around18:00.
The9h Slurm allocation limits are ceilings, not predicted scientific finish times.
Exact identities/source/script/archive hashes are in run_data/exp105/latest-*.json.
138 focused scientific/Slurm tests passed before dispatch; each deployment's
zero-evaluation runtime/entry gates must additionally pass on the actual GPU.
