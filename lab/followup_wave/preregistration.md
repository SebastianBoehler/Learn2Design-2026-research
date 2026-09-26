# FOLLOWUP-WAVE-001: matched donors and constrained power

Preregistered September 25, 2026, before any science submission. The user
explicitly authorized three concurrent Galvani A100 lanes through September 26
morning. This is development on previously measured 423/425/426, with no
Codabench action. [STATUS](../../STATUS.md), the [competition contracts](../../docs/scoring.md),
and [research guide](../../docs/agents/research-approach.md) govern interpretation.
Frozen NEXT-WAVE-001 raw and retention receipts, the four
[mathematics](../../docs/research/2026-09-25-followup-mathematics.md),
[ML](../../docs/research/2026-09-25-followup-ml.md),
[physics](../../docs/research/2026-09-25-followup-physics.md), and
[systems](../../docs/research/2026-09-25-followup-systems.md) reviews support the choices.

## Hypotheses and falsifiers

**F: faithful donor birth in protected P.** P's late donor decisions mattered
on 423/426, but the usual logit-space Gaussian perturbation can move a retrieved
donor far from its transplant. On donor insertion ordinals 0, 2, 4, ... use
the exact transplanted donor logit; on odd ordinals retain P's usual sigma-scaled
Gaussian. Consume the same Gaussian draw on every ordinal, preserve P's
acquisition, eight-native/eight-proposal demes, slots, clocks, selection and
optimizer memory. This tests whether birth displacement limits useful
continuation, without changing the donor retrieval or main optimizer policy.
Record donor identity, original random draw, base, counterfactual perturbed
birth, actual birth, lineage, slot, age, and measured 1/32/256-update returns
from existing gradient calls. Mechanism fails if no eligible donor event or
the actual births do not match the even/odd rule. The performance hypothesis
fails on a case if F does not beat both contemporary P and the strongest
complete reference by 14,400 scored seconds. A narrow single-run win smaller
than observed P426 spread remains a replication target, not promotion.

**H: headroom-constrained source-power redistribution.** On 425, retained
feasible winners are near hard-power limits and sampled infeasible states often
exceed detector power. At 1,800/3,600/5,400/7,200 scored seconds, inspect up
to four distinct feasible native16 archives with worst grouped-power
utilization at least 0.9. Hold all non-power coordinates fixed. At each parent,
score the parent and symmetric ±0.001 normalized-unit probes in the five public
source-power coordinates through the Objective, estimate sensitivity and each
power-element Jacobian, and solve a radius-0.02 linearized feasible step.
Score a full and, if needed, half step. Insert only an actually feasible strict
sensitivity-and-loss improvement into a weak nonparent slot. Preserve each
parent. Reset Adam moments and correction age only for the child's changed
coordinates; all other coordinates retain native global age. Cap scheduled
model and trial work at 1,440 scored seconds; archive and age hooks remain
charged by the Objective clock. The 2,400-second pilot must reach
and validate a scored model in the first episode; acceptance and pilot loss are
not gates. The mechanism loses support if models rarely yield feasible actual
improvements; the endpoint hypothesis fails if H does not beat both a
contemporary N425 parent and retained/contemporary U425 frontier. No unscored
physics probe or private simulator access is permitted.

**Controls and variability.** P is F's exact policy parent on 423 and 426.
N425 is H's parent; U425, U423 and N426 are strongest retained complete
references, repeated here with the new capture schedule. An exact optimizer
seed is bookkeeping, not deterministic replay: old P426 endpoints ranged
0.154376–0.405114, and U426 also shifted on repeat. These three public cases
have been repeatedly inspected and cannot be called fresh confirmation.

## Exact assignments and resources

Each row below is one planning wave. The three **columns** are independent
serial Slurm lanes; later jobs in a column depend on validated success of that
column's previous arm. Wave rows do not impose a global barrier.

| Wave | Lane 0 | Lane 1 | Lane 2 |
|---|---|---|---|
| 0 | H425, after 2,400 s mechanics pilot | N425 contemporary | U425 contemporary |
| 1 | F423 | P423 contemporary | U423 contemporary |
| 2 | F426 | P426 contemporary | N426 contemporary |

All nine science arms score to 14,400 Objective seconds. Topology 423 uses
optimizer/proposal seeds 200105/201105 and base hash
`9424a604bbd916215b980fc5189d46ebb25834b12d9ace187f79dcf4de8bf89a`;
425 uses 200107/201107 and
`1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b`;
426 uses 200108/201108 and
`138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d`.
The source/algorithm fork hashes are frozen by `preparation.py` and retained
per allocation before any Objective call. The exact historical controls and
all six latest raw result hashes are frozen in `prior.json`.

The single mechanics pilot and each full arm request one A100, four CPUs,
32 GiB; Slurm envelopes 01:05 and 04:35 respectively. Each zero-Objective
smoke requests two CPUs, 8 GiB and five minutes. At most three campaign jobs
can run concurrently: each lane has one exact `afterok` chain. One pilot,
nine full arms and ten smokes bound the plan at roughly 43.2 GPU allocation
hours; actual accounting will use terminal `sacct`. No early score screen,
requeue or automatic replacement. A failed or invalid predecessor blocks only
its registered lane. The other two may complete. One full run cannot be
shortened to meet the target clock time.

Use only `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. The September 25 live preflight was
read through that exact identity; repeat it before submission. Existing jobs
2905013/2905014 belong to another task and are outside this campaign. The
held-submit controller must freeze nonce, script bytes, source hash and exact
job ID before release. Preserve private 0700 campaign directories, complete
raw Objective curves, source/base/fork hashes, runtime, aux frames, phase/event
receipts, file hashes and terminal accounting. Retrieve and source-validate
all raw before cleanup. No 427/428, no submission 213 change.

## Interpretation and next decision

Source-bound validators must check the complete feasible Objective curve,
assigned base/seeds/horizon, each method's mechanism, all retained arrays, and
runtime identity. Pilot activation is a mechanics gate only. Report per-case
F−P, F−strongest control, H−N, H−U absolute loss differences, times of new
feasible incumbents, repeated-control spread and any failures. Keep sampled
aux frames split by fixed cadence versus improvement-triggered frames. New
inclusive host-capture and Objective wrapper timers are diagnostic; they are
not GPU-kernel durations or independent additive components. Do not infer
counterfactual four-hour outcomes for unchosen donors or power directions.

A development win must survive a repeat or stronger matched panel before a
method is frozen for 427/428. Even that gate does not establish H100 transfer
or the official hidden ten-topology mean. A mechanism that activates but loses
its complete endpoint can still inform a future design; a short pilot cannot
reject a four-hour family.
