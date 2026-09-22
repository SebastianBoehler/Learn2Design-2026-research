# MATURATION-SEARCH-004

The user approved one fourth redesigned approach on two reused-control cases,
423 and424, each for14400 scored seconds, after two current lanes finish.
These are two additional concurrent runs, not a third serial pair and not an
authorization to add other experiments. Target finish approximately08:30-08:45
Shanghai September23; queue/setup delays may shift this. Never shorten a scored
comparison to hit08:00. No heartbeat, automatic retry, expansion, cleanup or
competition-submission change. Authorization is per schedule, not a standing cap.

## Question and prior evidence

The deferred candidate from the independent ML review is delayed-admission
memetic population search: preserve competing continuations while offspring
receive a substantial maturation period before selection. This differs from
RELAX's saved-parent comparison and BASIN's immediate scout replacement.
It is a whole-policy development comparison, not a causal ablation of delay.

Complete earlier curves are reconstructed and non-evaluation artifacts are
hash-verified. QN lost both423/424; BASIN's small mixed result missed its mean
gate. Fixed423 lost early and won substantially late; fixed424 lost at4h.
These observations motivate protecting some slow trajectories, but do not prove
that the rejected trajectories would recover. Full earlier raw-array retention
and replay remain separate from the user-authorized design review.

Source review: `docs/research/2026-09-22-ml-second-review.md`.
The general refinement-before-selection idea overlaps
[Wales and Doye's basin hopping](https://arxiv.org/abs/cond-mat/9803344).
[Population Based Training](https://arxiv.org/abs/1711.09846) provides a related
population/state-allocation precedent, but its neural-training results do not
establish benefits here. MATURE neither learns action values nor implements
textbook PBT or a convergent equilibrium sampler.

## Exact schedule and controls

SSH mlcloud-galvani; cluster galvani; user gfh527; account gehler;
partition a100-galvani; QOS normal. Two science allocations, each1A100,4CPU,
32G,04:35 scheduler walltime. Two zero-Objective smokes, each1GPU,2CPU,8G,00:05.
Scientific budget8GPU-hours; maximum allocated9h20GPU including overhead/probes.
This is accounting of the authorized schedule, not a new cumulative budget.

Arm0=MATURE423 waits through its own smoke for successful RELAX424 job2906320.
Arm1=MATURE424 waits through its own smoke for successful EXCHANGE423 job2906325.
Both exact predecessors belong to source
40f8e534af9596685ea46ce07f4a246806d1c3d11fceca3cb40809a54d37d808.
Verify immutable predecessor identities and script hashes before dispatch.
No dependency between the two new science arms. A failed predecessor suppresses
that lane; do not reassign or resubmit. Existing three-lane schedules stay frozen.
The cluster scheduler owns continuations, independently of the laptop.

Reuse the complete native1024-point screen and16 selected starts, native source
bc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab,
native jobs2903320/2903323. Topology and optimizer seeds are separate:
optimizer199682+topology, proposal200682+topology. `prior.json` and
`strong-reference.json` bind native and complete fixed+Adam comparators.
Do not evaluate historical best parameter vectors as new starting points.

Use only the supplied public Objective. No prelogging instance evaluations or
private simulator access. Runtime gates bind evaluator/packages/A100 class;
record actual node/GPU/time differences. Initialization losses/merits alone allow
absolute1e-12,relative0 with matching nonfinite categories and complete rankings.
Parameter bytes, fingerprints, feasibility, selected starts and source/base/seeds
stay exact. Own-run endpoint reconstruction stays exact.

## MATURE policy

All16 starts receive full gradient waves of4 useful points per call throughout
the run. Local search uses native-style noisy Adam: betas(.9,.99), norm-one
gradient clipping, epsilon1e-8, LR.2 to.02 linearly over the global14400seconds,
noise.05 to.005 reaching the floor at4320seconds. NumPy arithmetic/RNG and
population policy differ from native; do not claim byte-identical local dynamics.
Nonfinite gradient/update states fail explicitly.

Each lineage retains its best evaluated feasible point and the matching
pre-update moments/age. Infeasible states are ordered by finite penalty only,
with feasibility always dominating and deterministic ties. Retain the globally
best legally logged feasible result independently of population deletion.

1. Start all16 trajectories independently. Slots0-7 remain protected anchors.
   At the first completed wave at least3600seconds after local-search start,
   select the best four archives from slots8-15, stable slot tie-break. Restore
   their evaluated points with matching optimizer states into slots8-11.
2. Create four fresh trial lineages in12-15, paired with incumbents8-11.
   The first two are mutations of two distinct incumbent lineages: a Gaussian
   logit direction normalized to exactly.4 RMS over all coordinates. This is a
   bounded displacement, not projection to physical feasibility. The other two
   use unused finite-merit screen points, ranked stably, excluding coordinate
   duplicates of all16 initial starts and previously admitted screen proposals.
   New trials reset their moments/age. Keep proposal provenance and parent IDs.
3. Reset BOTH sides' post-fork competition archives. Only actual subsequent
   evaluations count toward that comparison; an incumbent's earlier best does
   not count. Both sides keep running. At birth a seeded lottery selects two
   trial indices for protection through the full remaining horizon.
4. Selection occurs at the first complete wave after BOTH local-start+7200sec
   and actual-birth+3600sec. Thus no child is rejected before a full hour of
   maturation. Protected trial/parent pairs remain untouched. In each other
   pair, retain the better post-fork archive, restore its exact corresponding
   state into the incumbent slot, and create one new trial of that pair's
   original mutation/screen type. Ties retain the incumbent. If neither side
   found feasibility, compare finite penalties. Never duplicate a winner into
   both slots or attach unrelated optimizer memory to restored parameters.
5. No further admissions. All remaining lineages continue through the four-hour
   scored cutoff. If the budget ends before a scheduled event, report it absent;
   do not claim maturation activation. No extra evaluations outside the clock.

The opportunity cost is displacing four initial trajectories and protecting
two potentially poor children. Fixed timing, mutation scale, lottery fraction
and archive ordering are prospective choices, not established optima.

## Validation and decision

Before freeze, focused tests cover full-state migration, pre-update archives,
post-fork score reset, maturation timing including delayed waves, seeded lottery,
unique proposals, protected anchors, finite handling and partial-budget replay.
Run the required Slurm/controller tests and source-bound native-control checks.
Retain every evaluation/gradient, full curve, RNG provenance, proposal/state/
lineage events, runtime probes, controllers and exact file hashes. Replay actual
recorded update times and transitions, including inactive or truncated events.

Report all20/30/50/60/120/180/240minute cutoff effects, time to native targets,
full endpoints, event times, protected/pair winners, useful-gradient throughput
and actual overhead. Early curves describe speed, not the four-hour decision.
Compare each case and equal-case mean to native AND fixed+Adam; strongest
same-case outcomes are descriptive context. Native development screening gate:
mean candidate-minus-native<=-.01 and worst harm<=+.02. Passing it alone is not
superiority to fixed+Adam. No automatic promotion or broader launch. A promising
full policy warrants a later matched-proposal delayed-versus-immediate admission
ablation and untouched topology panel; neither is authorized by this schedule.

These two reused cases cannot establish hidden rankings or train a general
action-value controller. Lottery continuation exposes more of selected children,
but does not supply every unchosen counterfactual outcome. Failed initialization,
incomplete four-hour scoring or replay mismatch is reported separately from a
scientific loss. Account exact terminalGPU use once under the existing usage lock.
