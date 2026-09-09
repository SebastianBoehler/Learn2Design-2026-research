# September 8 evening review and overnight decision

LATEST DECISION, September8 21:05 CEST: [Originality constraint](2026-09-08-originality-boundary.md) supersedes every native fallback, copied-candidate nomination, public-package preparation and automatic geometry384 follow-up below. These public-derived methods are research-only. Existing jobs continue; the09:00 review stays. The unsubmitted384 extension is deferred, and13:15 is no longer its automatic finish estimate. Thursday20:00 remains a delivery target, but no eligible own candidate at reference performance has yet been validated. Earlier readiness reasoning based on adopting the public recipe is superseded.

Evidence cutoff: completed EXP098/100, before the new overnight matrix.
All times below are planned CEST estimates; exact deployed identities and actual
starts belong in STATUS.md and each experiment's deployment record. This review
does not assert that a planned job is already queued or running.

The user's latest instruction advances the evening review to now, adopts the
native public recipe as the working baseline, and aims to improve on it. It
supersedes the earlier wait-until22:30 plan and the long-lane recommendation in
the [initial evening physics review](2026-09-08-evening-physics-review.md).
The subsequent explicit authorization of one full four-hour third-lane run
replaces the prepared short diagnostic with earlier fresh-group replication.
Sustained overnight work returns to two GPUs after that bounded run.
Submission48 remains unchanged.

## Decision

Test **one** geometric change to native's initial diversity screen against
fresh native controls, retaining full four-hour arms. Follow with fresh native
baselines on383/384. Use the third lane now for the same unchanged geometric
variant on383, so its first fresh development pair can be evaluated by morning.
Only if the two EXP101 pairs and the383 replication pass their gates, run the
variant on384 for the final morning replication. Otherwise retain native and
close this geometry change for the deadline.

EXP103's25-minute donor-structure study was prepared but remains unrun and is
superseded for this night. EXP104's full four-hour383 arm supplies evidence at
the actual scoring horizon and accelerates the candidate decision.
The40scienceGPUh confirmation reserve and September9 15:00 candidate freeze
remain protected. No result authorizes an untested combination of interventions.

## What we learned, including our mistakes

| Stage | Intended question | What the evidence actually supplied |
|---|---|---|
| Early optimization and archive work, EXP001–055 | Can better steps, resets or reanchoring improve Adam? | Many attractive variants failed; EXP051's archive20/60 policy earned submission48. Parameter changes, optimizer-state changes and timing must be separated |
| Static priors and conditional rescue, EXP056–067 | Can topology information choose useful starts/actions? | Endpoint prediction did not ensure downstream usefulness. EXP065 found heterogeneous actions across five groups; those were insufficient labels for a reliable controller |
| Population, state and repeat audits, EXP068–083 | Do throughput and large isolated gains reproduce? | Infrastructure failures sometimes yielded no scientific comparison. EXP075/076R reversed on repeat; matching identity does not guarantee the same trajectory |
| Curvature and branching, EXP082–091 | Can deeper refinement, width or replacement close the gap? | Curvature relay lost all three full pairs; branching was mixed; adaptive replacement lost both tested pairs. Earlier simplified populations did not reproduce the full public recipe |
| Full public reproduction, EXP092–095 | Does a strong complete public recipe beat our submission? | Native won6/6 development pairs against submission48 and4/4 against the rank14-associated reproduction |
| Mechanism tests, EXP096–098 | Does removing decay or simplifying selection improve native? | Fixed LR lost both. Current selection had a small mixed mean; its two contemporary repeats split1–1 and reversed both historical winners |
| Surrogate diagnostics, EXP099–100 | Can cheap prediction exploit physical features across topologies? | Bounded scaling fixed a major transfer pathology; physical encoding missed its preset improvement gate. No downstream optimizer benefit was tested |

The largest strategic mistake was postponing reproduction of a strong complete
public method while exploring components of our own method. The largest repeated
interpretive risk was treating an early lead, an appealing explanation or a
favorable average as enough evidence to add another variant. Today's controls
make that risk concrete. Operationally successful negative experiments still
achieved their purpose: they closed unsupported changes. They did not validate
every broader idea associated with those changes.

Historical detail and source scope remain in the
[morning retrospective](2026-09-08-retrospective-and-day-plan.md).
The native baseline is our inspected **rank-4-associated public reproduction**,
not authenticated bytes of the original ranked submission. Improving on this
reproduction in development is distinct from beating an actual leaderboard rank
or proving transfer from our A100 to the official H100 environment.

## Results that determine tonight's starting point

| Completed comparison | Result | Decision |
|---|---|---|
| Native versus submission48,377–382 |6/6 wins; mean delta−1.083055; median−0.454103; all leave-one-out means negative | Native becomes the working development baseline |
| Fixed LR versus native decay,377/379 |0/2 wins; mean delta+0.024862 | Retain decay; fixed-LR intervention closed |
| Original current selection,377/379/380 |2/3 wins; mean delta−0.009449; omit380 and mean becomes+0.000485 | Required replication |
| Contemporary current selection,377 |0.161090615944 versus native0.154051960023; delta+0.007038655921 | Native wins |
| Contemporary current selection,379 |0.347523359902 versus native0.380751310950; delta−0.033227951049 | Selection wins |
| EXP098 combined |1/2 wins; mean/median−0.013094647564; worst harm+0.007038655921 | Frozen both-pairs-win gate fails; selection change closed |
| EXP100 stable scaling | Macro-MAE2.538764→0.760811;70.03% improvement;8/8 groups | Keep bounded preprocessing lesson |
| EXP100 physical encoding | Macro-MAE0.688978;9.44% versus bounded raw,3.67% versus best ridge | Preset quality/baseline thresholds fail; encoding pilot closed |

Sources: [EXP098 final paired decision](../../research_artifact/evidence/reports/exp098_terminal_paired_decision_2026-09-08.md),
[EXP100 final report](../../research_artifact/evidence/reports/exp100_scaling_physics_terminal_2026-09-08.md),
and the source-hashed comparisons in the morning retrospective.
This reflection reads their validated reports; it does not claim a new replay
of every raw historical result. Frozen raw/source evidence remains authoritative.

Both repeated selection comparisons changed winner. Native repeat spreads were
0.021737 on377 and0.039832 on379; selection spreads were0.005468 and0.083260.
These are observed spreads across two executions, not calibrated uncertainty
intervals. Causes include unresolved trajectory/runtime/instrumentation effects;
no single cause has been established. Consequently, another small historical
comparison would be weaker evidence than the fresh within-allocation controls
planned tonight. Reused topologies and checkpoints never increase the count of
independent topology groups.

## The high-dimensional landscape and meta-learning direction

The remembered term is **target hitting time**, or **first-passage time**.
Starts choose regions, gradients refine locally, and replacement reallocates a
scarce compute budget. We can jump across parameter space immediately; we pay
to discover whether the destination is useful. Euclidean shortest distance is
therefore different from minimum time to a good feasible design.

For a finite feasible incumbent q0 and terminal incumbent Q, finite expected
improvement satisfies

`E[q0-Q] = integral(-infinity, q0) P(Q <= q) dq`.

Each probability is the chance of hitting a feasible target before the deadline.
This links hitting times to final quality without substituting one easy threshold
for the official four-hour score. Our derivation and its qualifications are in
[target-to-value](2026-09-07-target-value.md); related assessment/control concepts
are [COCO](https://arxiv.org/abs/1605.03560) and
[extreme bandits](https://proceedings.mlr.press/v51/nishihara16.html).

The eventual learned target is **terminal improvement from an action, given the
search state and time left**. Predicting current loss is a different problem.
It requires complete population, moments, archives, histories, RNG and schedule
state plus matched alternative-action outcomes. Ordinary native traces contain
only the chosen continuation, and native checkpoints omit required continuation
history. More expressive models cannot manufacture missing counterfactuals.

Physics can help through coherent donor relationships, suitable coordinates,
and exact constraints. None requires generating new topologies. A conventional
PDE PINN is not yet a defined shortcut: SPROUT's directly relevant optical study
instead uses supervised sensitivity/power models, verified proposals and active
retraining. Its finite-difference CPU baseline and label budget differ from our
GPU autodiff task. [SPROUT](https://arxiv.org/html/2511.19364v1).
The six analytical personas generated hypotheses and exposed assumptions;
their agreement is not independent experimental evidence.

## EXP101: one initial-diversity geometry change

The source-backed issue is precise. Native receives unbounded logits C, but
its diversity metric divides differences by physical parameter ranges:

`distance squared = sum_j ((z1_j-z2_j)/(upper_j-lower_j))^2`.

This assigns coordinate weights according to the physical unit convention.
It is not ordinary normalization of bounded physical parameters. The proposed
change uses `M_sel=C[cand]`: unweighted distances in the same logit coordinates.
Donors,1024 screen inputs,64-candidate shortlist,16 selected positions, merit,
optimizer, decay, selection times, kicks and reset semantics remain the same.
Bounded-sigmoid distance, changed donor ranking and moment retention are separate
interventions and are excluded. Cleaner units might remove a useful implicit
reflectivity prior; only the comparison establishes practical benefit.
[Source audit](2026-09-07-sota-optimization.md),
[EE interpretation](2026-09-07-six-perspectives/electrical-engineering.md).

Use377 with geometric variant then native;379 with native then variant. Each
arm receives14400 scored seconds, in isolated processes sharing its pair's
allocation/runtime. Preserve topology/optimizer/proposal identities; save full
screen input hashes, merits, selected indices/vectors and actual charged costs.
The screen inputs should match; selected starts intentionally may differ.
First-batch equality alone would not establish complete screen identity.
If the selected sets do not change, do not claim a changed starting portfolio.

**Frozen decision rule to bind in preregistration:** all four rows valid, both
variant-minus-native deltas strictly negative, mean delta at most−0.02, and
identity/clock/mechanism checks pass. The0.02 threshold is a practical materiality
requirement, not statistical confidence. Early1h/2h curves are descriptive.
No early quality stopping, omitted harm, averaged-away reversal or weaker
post-outcome gate is allowed. A failed gate retains native and closes this
geometry intervention; it does not trigger another nearby variant.

## EXP102/104 and the morning gate

EXP102 schedules native four-hour baselines on383/384, subject to metadata/base,
prior-use, donor-corpus and confirmation-reservation exclusion checks before
scoring. They are new development groups only once those checks pass. They
remain useful baseline evidence even if EXP101 fails; neither is one of the
five reserved confirmation groups.

EXP104 runs that exact unchanged geometry variant on383 immediately, for14400
scored seconds on the temporary third lane. It is matched later with EXP102's
native383 result. This uses the additional lane to obtain a full-horizon fresh
development comparison by morning.383 was selected through metadata exclusion,
not observed quality; it is not a sealed untouched confirmation group.

The morning continuation gate requires EXP101's two wins and mean≤−0.02,
a valid383 variant-minus-native delta<0, and compatible source/runtime/base/
seed identities with equality of the complete candidate screen inputs.
Selected subsets may differ by design. Record separate-allocation differences;
do not claim same-allocation controls for383/384 unless deployment proves it.
Failure or unresolved incompatibility retains native and stops geometry work.

If those first three pairs pass, run only the unchanged variant384 for four
additional scored hours against the scheduled native384 baseline. Final
nomination requires both fresh383/384 deltas<0 and their mean≤−0.02, with all
scientific validity gates passing. Report all four geometry pairs individually,
their combined mean/median/worst harm and leave-one-topology-out means; retain
development reuse and allocation caveats. This is prospective development
replication, not the independent final confirmation panel. Do not revise the
variant after replication and call it the tested candidate. Decide before the
September9 15:00 freeze; no failed gate triggers another geometry variant.

EXP103 remains a useful possible later mechanism study, not a hidden queued
successor. No short donor study was launched and no result is claimed for it.

## Planned timeline and budget

| CEST window | Lane1 | Lane2 | Temporary lane3 / review |
|---|---|---|---|
|Sep8 about20:30–Sep9 about04:45|EXP101377: variant4h, then native4h|EXP101379: native4h, then variant4h|EXP104: geometry variant3834h, expected about00:45; then third lane ends |
|Sep9 about04:45–09:00|EXP102383: native4h|EXP102384: native4h|Validate EXP101 gate; third lane remains off |
|Sep9 about09:00|Native383 completes its pair with EXP104|Fresh native384 result and overnight review|Report three full paired results and apply the frozen continuation decision |
|Sep9 about09:00–13:15, only if EXP101 and383 pass|One main lane runs unchanged geometry variant3844h|No additional variant scheduled here|Validate both fresh pairs and decide before18:00 |

These are estimates assuming prompt setup and queue admission, not promises.
The experiment controller must bind exact caps, identities and dependencies.
EXP101 costs16scienceGPUh; EXP1028scienceGPUh; EXP1044scienceGPUh:28scienceGPUh
through morning. The conditional384 variant adds4scienceGPUh, for32 total if
qualified. EXP104's allocation caps are5minutes smoke plus4h30 science/setup,
at most4h35 total for its four scored hours. The third lane ends when it finishes
and has no successor. These are additional development allocations, not spending
from the40scienceGPUh confirmation reserve or measured consumption claims.

The latest user authorization permits this full four-hour third run beyond the
earlier around-midnight target; it does not create a sustained third lane.
Queue delays move estimates, and deadline conflicts shrink optional development
before touching confirmation.
Full horizons are preserved. Candidate freeze remains September9 15:00CEST;
review-ready packaging September10 20:00; verified competition deadline
September13 13:59CEST. Final confirmation compares one frozen candidate with
the appropriate strongest comparator and cannot become another tuning set.

## Live deployment update

Verified September8 about20:30CEST: three science allocations RUNNING, with both
native successors dependency-queued. EXP101 source8f417da8 and EXP102/104 source
95cf98b5 have separate immutable archives; the algorithm fork itself is unchanged.

| Lane | Current exact science | Next exact science | Expected result window |
|---|---|---|---|
|1|EXP101377,2860586,started20:21:59|EXP102native383,2860595, afterownsmoke2860594 after2860586|Pair04:35–04:50; native38308:45–09:05 |
|2|EXP101379,2860590,started20:22:50|EXP102native384,2860597, afterownsmoke2860596 after2860590|Pair04:35–04:50; native38408:45–09:05 |
|3|EXP104geometry383,2860593,started20:28:23|None|Standalone00:35–00:50; comparison around09:00 |
|4|Not submitted: user chose three under current high load|None|Conditional morning384 run only |

The user confirmed the intended four concurrent lanes, then two overnight.
However, the low-load condition was not met: aggregate usableGPU allocation was
182/185, with3free marked planned. The user explicitly chose **keep three under this load**. No fourth lane will
be queued tonight. The unchanged384variant remains a conditional morning run
after the frozen overnight gates, bringing total science to32GPUh only if
qualified; scheduled overnight science is28GPUh. EXP103 remains prepared/unrun. Actual allocations are
recorded separately from terminaldebited consumption in lab/round2_usage.json.

Startup audit at20:33:55 passes allthree own-source/runtime/base/zero-evaluation
gates.377/379 are scoring with full1024candidate screens retained;383 is warming
up after its valid entryprobe. See run_data/exp101/start-validation-20260908-203355-preflight.json.
Any qualified morning384 run needs a newly dated launcher: the current
fresh_geometry21:00September8 start guard must not be reused or bypassed.
Preserve the exact algorithm fork when freezing that future execution adapter.

Travel constraint update: the user leaves FridaySeptember11 morning. The [travel deadline plan](2026-09-08-travel-deadline-plan.md) advances candidate freeze to Wednesday15:00 and review-ready delivery to Thursday20:00; it supersedes the former Saturday packaging target.
