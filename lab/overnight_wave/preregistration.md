# OVERNIGHT-WAVE-001: portfolio mechanism and breadth on measured cases

September 24, 2026. User requested three concurrent Galvani lanes kept busy
through about 10:00 Berlin September 25. A last full arm may finish afterward.
This is a frozen **development** sequence on measured 426, 425 and 423; it does
not consume untouched 427/428 or replace Codabench submission 213. All nine
science arms have the full 14,400-second scored Objective horizon. Pilot losses
are mechanics checks only. Exact arm definitions and seeds are in `protocol.py`.

## Why these policies

**PORTFOLIO (P)** repeats the completed 426 policy on the exact seed, then tests
425 and 423. P acquires the native screen plus 8,192 fixed proposals, admits
eight of each into the submitted optimizer's existing unequal restart demes,
and retains the mixed correction-age clocks. Its prior 426 win over N was only
0.005108 and arose after a later public-donor restart; the repeat checks whether
that small margin survives another complete run, while 425/423 test breadth.
P is not a new protection operator: within-deme selection already existed in
submission 213.

**MEMORY (M)** keeps P's acquisition, admission and restart configuration but
uses the optimizer's existing `select_keep_moments=True`: unchanged elite slots
retain their Adam moments and correction ages at scheduled selection, while
overwritten slots reset. On the prior 426 trace, the ultimately winning slot
kept its coordinates at a selection but lost its memory; the next update norm
was about 8.8 times the counterfactual retained-memory update. Its local loss
then briefly worsened. We expect less postselection disruption and possibly a
better late feasible endpoint. The opposite is plausible: **EXP113 previously
tested this flag in submitted policy S and lost at four hours** (.411689 versus
.071998 on that different case). M is an interaction test with P, not a
generally untested or proven fix.

**NATIVE_TWIN (T)** uses only the 1,024-point native screen to admit two disjoint
eight-chain populations into P's existing mixed-clock/restart executor. It
removes P's roughly 900-second, 8,192-proposal upfront cost. We expect earlier
local progress if later donor restarts, rather than initial fixed proposals,
carry P's useful lineages. If 423/425 need U-style initial basins, T may lose
late. This is a complete-policy contrast: changing the native half can also
change which donor is chosen for the other half, so it cannot isolate the
proposal cost causally.

All three retain the supplied Objective, public role/context/donor access, real
feasibility checks and honest scored timing. Literature on multi-level global
search motivates preserving multiple searches, but its cluster guarantees do
not apply to our donor-centered, fingerprint-selected, nonmonotone Adam paths.
No hard basin deduplication is added.

## Exact schedule and evidence

| Wave | Lane 1 | Lane 2 | Lane 3 |
|---|---|---|---|
| 0 | P426 exact-seed repeat | M426 after mechanics pilot | T426 after mechanics pilot |
| 1 | P425 | M425 | T425 |
| 2 | P423 | M423 | T423 |

Each lane is serial through its own zero-evaluation smoke and validated
predecessor. M/T begin with a 2,400-scored-second mechanics pilot, preceded by
a zero-evaluation smoke; P has already passed a pilot in the frozen prior wave
and begins with a fresh zero-evaluation science smoke. Every full arm has its
own zero-evaluation smoke. Jobs use one A100, four CPUs, 32 GiB, a 04:35
allocation (pilots 01:05); smoke jobs use two CPUs, 8 GiB, five minutes. All
dependencies after a pilot or arm are `afterok`, no automatic retry/requeue.
At most three GPUs from this campaign may run at once. The complete serial
lane envelopes are 13h45 for P and 14h50 for M/T, plus smokes/queue time;
the terminal arms may finish after 10:00 Berlin. No early loss cutoff applies.

Freeze `galvani`, SSH `mlcloud-galvani`, Slurm user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal` and exact source/script/job identities.
Preflight and launch follow `docs/operations/mlcloud.md`. The two unrelated
historical pending jobs 2905013/2905014 belong to an older failed dependency
chain and are not predecessors or cancellation targets for this campaign.

Raw evidence required for each arm: full Objective curve, retained acquisition
arrays and selected starts, source/base/fork fingerprints, pre-evaluation
runtime provenance, per-deme lineage and donor events, paired sparse evaluated
X/gradient/moment/age states, decision-boundary states, actual feasible
endpoint, scored seconds, and exact file hashes. Instrumentation does no new
Objective calls. A pilot must pass its source-specific selection/state test
before that lane's full run can start. Failed validation blocks later jobs in
its own lane; it does not trigger replacement.

Report each topology's P/M/T loss and matched deltas against retained N/U;
S exists only on 425/426. Summarize equal-topology mean and worst harm on the
cases actually shared, not an imagined 10-topology official mean. P426 repeat
is repeatability evidence, not an independent topology. A material negative
mean against the strongest matched reference across these three cases would
justify freezing one candidate for a later untouched 427/428 confirmation.
No hidden-rank or H100-transfer claim follows from this schedule.
