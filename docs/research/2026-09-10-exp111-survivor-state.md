# EXP111 prospective alternative: preserve unchanged survivor state

September10 11:48 update: [Submission-first decision](2026-09-10-submission-first.md)
supersedes earlier successor and delivery priorities below. Approximate native rank4
performance plus a large improvement over submission48 is required; strict
rank4 superiority is a stretch goal. Old-submission improvement alone is insufficient.
Running experiment gates and honest source attribution remain unchanged.

Prepared September10 10:47CEST before either EXP109 first full endpoint. This
conditional plan is not implemented, frozen or launched. It falls under the
user's September10 two-lane follow-up authorization through Friday07:00.

## Why this question, and what it is not

The native source copies X into Xnp, overwrites only `replaced`, and keeps the
coordinates of every other slot unchanged during selection. Nevertheless, its
baked `select_keep_moments=False` branch clears m/v for every slot. The existing
True branch retains m/v for unchanged slots and clears only replaced slots.
Direct source: run_data/exp092/reference/rank4_compatible.py, selection block
around1180–1245. This question was already specified September7, before the
EXP107 or EXP109 outcomes, in the research synthesis and physics-professor review.
It is not a mixture-fraction adjustment selected from today's partial curves.

Preserving local optimizer history at an unchanged position could improve late
refinement. Clearing it could instead provide useful exploration. EXP080 showed
state affects trajectories in a different short replay, not a reliable benefit
for preservation; its results do not establish this candidate's advantage.
Do not train a selector or claim identical counterfactual trajectories from it.

This is an ablation of an existing attributed public option. It is not by itself
an original new optimizer. A scientific win and a defensible submission
contribution remain separate decisions; report attribution honestly.

## Admission and exact prospective intervention

Prefer EXP110 unchanged-mixture replication if EXP109 qualifies. Admit EXP111
only if all EXP109 endpoints/lifecycles validate but its full development gate
fails. Invalid EXP109 evidence does not automatically qualify this alternative.
Do not launch EXP110 and111 together or consume a third GPU.

Candidate: native rank4 with only `select_keep_moments=True`. Native global
bias-correction step, betas, LR decay, selection times/ranking,16slots, donor
screen/kicks, kick moment resets and RNG remain unchanged. No reset-age mixture.
"Survivor" means every unreplaced slot, including freshness-protected slots,
not merely the best-ranked elite. Selection may replace zero slots; preserve
that event as a selection observation without fabricating a nonempty clear mask.

| Topology | Order | Optimizer seed | Proposal seed |
|---|---|---:|---:|
|391|candidate then native|93701|93801|
|392|native then candidate|93702|93802|

Each full14400second arm starts fresh. Use one allocation/environment per pair,
separate processes, identical full1024candidate pools and16selected starts.
Generate zero-evaluation base metadata and exact prior-use/donor audit before
source freeze; no replacement seeds on overlap. Reserved1000001–1000005 and
EXP110's389/390 are not used here.

## Required mechanism and decision checks

Test actual native selection control flow: unreplaced coordinates and m/v remain
unchanged in candidate; replaced slots clear both moments; native clears all;
global correction step is unchanged in both. Cover all/partial/empty replacement,
freshness-protected slots, both selection times, and overlap with a subsequent
kick in the same loop. Preserve native kick masks and nonfinite rescue behavior.

Symmetrically observe selection/replaced masks and before/after moment summaries
or exact diagnostic hashes in both arms. Keep evidence distinct from observed
correction ages: a selection event is not necessarily an all-slot reset.
Do not weaken EXP109's validator to accept this new policy. Use a separate
candidate-specific validator and source fork. Verify numeric/finite updates,
clock/count, source/runtime/base/separate seeds and<=1% measured added overhead.

Advance only with all four valid full4h endpoints, both candidate-minus-native
deltas<0 and their mean<=-0.02. No efficacy decision before4h; first selection
occurs2h and second3h12. After a failed gate, close this option without survivor
fractions, moment-component sweeps, retuning or selectively reusing good seeds.
A pass is n=2 development and does not establish H100 transfer or leaderboard rank.

## Resource and time envelope

Two one-A100/4CPU/32GB science allocations capped8h45, each with an own5min smoke:
16scienceGPUh,17.666666667allocationGPUh ceiling. Expected launch17:15–17:45,
complete pairs Friday01:30–02:15. Latest first scoringThursday21:30, latest second
Friday02:00, absolute cutoffFriday07:00. Admit only complete horizons including
setup and validation allowance, after EXP109 exact lanes/reservations close.

Exact scope: mlcloud-galvani, galvani/gfh527/gehler/a100-galvani/normal. Future
unique roots exp111-survivor-state391-* and exp111-survivor-state392-* must be
registered under /mnt/lustre/work/gehler/gfh527/learn2design before dispatch.
Use the held-submit controller, immutable identity/source archives, own probes,
shared usage lock and terminal-only exact cleanup. Preserve failed roots and
nonce tombstones. No retry, third GPU or Codabench mutation.

## Remaining preparation

Build and test only in a separate prepared source tree; keep running EXP109 and
prepared EXP110 scientific files unchanged. Freeze protocol/module/metadata/audit
identities after admission. No EXP111 source or deployment exists yet. Do not
launch from this document alone. Sources supporting this question:

- docs/research/2026-09-07-research-synthesis.md, final experiment choices.
- docs/research/2026-09-07-six-perspectives/physics-professor.md, P1.
- research_artifact/evidence/reports/exp080_state_retention_interaction_2026-09-03.md.
