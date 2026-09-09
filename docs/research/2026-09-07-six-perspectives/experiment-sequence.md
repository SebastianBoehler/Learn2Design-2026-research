# A small sequence that protects the submission decision

Research design, September7. These identifiers are review labels, not new EXP
registrations or scheduler jobs. Existing EXP095–097 remain frozen. Nothing in
this note changes their queues, current submission, protected confirmation allocation
or operational authorization. Costs below are science GPUh; setup allowances are
planning estimates, not measurements or guarantees of queue availability.

## Decision order

1. Reconcile the already running/queued breadth, LR and selection comparisons.
2. Choose the candidate from those results, or complete **at most one** optional
   development change only if its run and the final-candidate repeat below can
   both finish and be reviewed before September9 18:00.
3. Use the protected transfer/repeat pair to check that final candidate.
4. Freeze one complete candidate and comparator, then run the reserved untouched
   confirmation. Defer learned representations and additional state variants.

Default route: **R0 → R1 → R3**. If the optional change is justified, use
**R0 → R2 → R1 → R3**. R2 cannot change the candidate after R1 consumes the sole
8h transfer/repeat reserve; do not purchase a second repeat from confirmation.

Theory does not require explaining every successful ingredient before adopting
a complete empirical recipe. A failed optional screen retains the reference;
it does not trigger another nearby variant automatically. Different persona
gates are alternatives; select and freeze one gate before seeing its outcomes.

## R0 — complete local checks and interpret the queued evidence

**Question:** Is the apparent recipe/ablation result supported by the intended
raw source, clock and comparator, and did the changed mechanism actually act?

The completed [13-arm audit](evidence-ledger.md) is the starting artifact.
When local EXP095/096/097 endpoints arrive, validate each against its own frozen
source archive. Recompute all finite feasible entries completed by14,400s.
Current queued matrix:

| Contrast | Topology / optimizer / proposal triples | Scored cost already planned | Main interpretation |
|---|---|---:|---|
| EXP095 native/control | (381,92105,92205);(382,92106,92206) | 16h total, partly completed in snapshot | Additional development breadth, not final confirmation |
| EXP096 fixedLR/native decay | (377,92101,92201);(379,92103,92203) | 8h new arms; stored references | Total fixed-versus-decay implementation effect within native recipe |
| EXP097 current/extrapolated archive merit | Above377/379 and(380,92104,92204) | 12h new arms; stored references | Total selection-policy effect, including changed history collection |

**Identity:** Use the exact source/raw/base/first-batch fields in
`run_data/exp096/reference-comparators.json` and EXP097's corresponding manifest;
all were independently checked in this review. Preserve scientific-runtime and
allocation differences. A first-batch hash is not an entire native screen hash.
Do not retroactively impose unavailable telemetry as if the original gate had it.

**Early signal:**1h/2h checkpoints are descriptive while the original4h clock
continues. For EXP097, differences before the first selection cannot be caused
directly by different survivor choices: examine history cost, event timing and
numerical drift. This is a useful diagnostic interval, not a requirement of
bitwise equal trajectories. For fixedLR, schedule differences begin immediately.

**Telemetry:** full traces, own-source validation, snapshot serialization time,
accepted counts, first-batch hashes, actual rounded phase logs and their limits;
report per-topology endpoint delta, signs, mean, median and worst harm.

**Gate:** obey each existing preregistration. Invalid rows or mismatched identities
deny a paired claim; no completed endpoint means no result. Mixed results do not
justify fitting a controller to two or three topology labels. A favorable change
only becomes a development candidate. Do not combine fixedLR and current-merit
winners as though their effects were additive. Local analysis uses no GPU; allow
roughly30–60 minutes per completed matrix for validation and review.

## R1 — transfer or contemporaneous repeat using the reserved8h

**Question:** Does the intended candidate's advantage survive an independent
execution, or official-class hardware when access and runtime are already ready?

**Exact matched design:** reuse development topology377, optimizer92101,
proposal92201. Reconstruct and freeze its known base and native screen generation.
If candidate is modified native, compare that single frozen variant with original
native. If candidate is unchanged native, compare native with exact submission48.
Run both anew in isolated child processes on the same allocation/runtime. Order:
submission48 → native for adoption, or modified native → original native for
an added-value comparison, reversing the corresponding historical sequence.
Original native source SHA is
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`;
submission48 source SHA is
`97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`.
Freeze the chosen variant bytes after R0 and, if used, R2; no novel combined recipe.

**Horizon/cost:**2×14,400s =8 science GPUh, estimated0.5–1 GPUh setup allowance
from overhead reserve. A100 repeat is the specified option unless an H100
campaign's access, authorization and compatibility have been established. Do not
inspect or provision another hardware lane merely on this document's suggestion.

**Early/full:** first-batch/gradient or throughput inconsistencies diagnose
execution;1h/2h score differences do not determine the four-hour winner.
**Telemetry:** equal-evaluation and equal-time traces, full screen/selected hashes,
scientific runtime, complete incumbent, exact event identities if added to both
arms, and all instrumentation overhead. Keep all historical and repeat results.

**Gate:** all identity/clock checks pass and full delta remains negative to
retain confidence in the development decision. A sign reversal or material
execution mismatch makes the decision uncertain; do not average it away or
silently change the topology. One repeat is not another topology and one H100
pair is not proof of general transfer. Failure does not release40h confirmation
for tuning. Reserve enough time for this pair and its review before committing
to R2; omit R2 if both cannot fit before freeze. Never compress the horizon.

## R2 — optional one-change development slot, not a menu to execute

Choose only after R0 and local mechanics review, before R1. Default is **no new change**.
Use this slot only if R0 retains original native. If R0 selects a modified recipe,
proceed to its repeat; a new variant against the weaker original would not settle
which modification to adopt, and combining them would change the question.
Two viable questions remain, with an explicit disagreement among reviewers:

- Preserve survivor moments at selection (`select_keep_moments=True`): tests
  whether clearing untouched survivors helps. This does not change correction
  ages for overwritten positions. See [P1](physics-professor.md).
- Remove physical-range weights from initial logit diversity: tests whether the
  implicit property prior helps. Change only the selection metric, retaining
  logit coordinates. See [EE1](electrical-engineering.md).

The correction-age experiment in [PHD-B](physics-phd.md) addresses the same reset
transient through a different intervention. **Do not run it as a third member**
of this slot. The systems noise-elision proposal first needs a measurable timing
benefit; avoid spending a full score comparison to remove a negligible cost.

**Comparator/seeds:** exact original native on377/379 with triples from R0.
Two variant4h arms cost8 science GPUh if historical compatibility is adequate,
plus estimated0.5–1 GPUh setup. Missing entire-screen identity prevents strong
matched-screen claims. When needed, two contemporary native references add8h;
defer rather than borrow protected hours. Selection-metric changes intentionally
alter chosen starts but should preserve all preselection input candidates.
These optional8h are additional development work, not the reserved8h for R1.
Require reconciled development slack for R2, then the full R1 and review; keep
40h confirmation and12h overhead/contingency protected. Setup allowances share
that overhead reserve and are not extra allocations or claims of unused balance.

**Mechanism telemetry:** moment case needs cleared-slot mask, global step,
per-slot reset age and update norms around both selections; geometry case needs
all1,024 screen inputs/hash, shortlist merits, selected indices/hash and typed
dispersion. Both need stable event/lineage IDs, accepted feasible minima, actual
clock and measured overhead. Existing histories cannot manufacture those fields.

**Early/full:** first selection occurs around2h; a1h state-ablation loss cannot
measure survivor resets. Geometry has an immediate screen effect, but only4h
answers downstream value. Same four-hour schedules; no early quality stop.

**One proposed common development gate:** all valid, both paired deltas<0,
mean delta≤−0.02, measured extra scored overhead<1%. These are intentionally
prospective engineering thresholds, not significance or universal loss scales.
Otherwise retain native and close this slot. Passing permits nomination for
untouched confirmation, not submission promotion. A missing event means the
mechanism was not tested, even if the score improved.

## R3 — the protected confirmation, not another development set

**Question:** Does one frozen candidate improve the strongest relevant eligible
alternative on new topology groups at the official horizon?

**Candidate/comparator rule:** an altered native recipe must face unaltered
native; unchanged native faces submitted48 to test adoption. Do not compare
identical artifacts or substitute the weaker control to make a modification win.
Freeze both source, requirements, assets and exact runtime contracts at
September9 18:00 CEST. Public-method attribution and evaluator lifecycle checks
must be complete before calling an artifact eligible.

**Proposed deterministic seed rule; no panel was verified here:** retain any
already-reserved authoritative confirmation panel unchanged. If none exists,
freeze the complete retained identity/reservation union, then scan topology seeds
from10001 upward. Take the first five metadata-defined topology/base groups absent
from prior use, corpus overlap, other reservations and the groups already selected.
First scan optimizer seeds from99301 upward, then proposal seeds from99401 upward;
take the first five unused/unreserved IDs in each respective namespace, and assign
by panel index. The proposal scan also skips the five newly chosen optimizer IDs.
Record every skipped ID/group and its documentary reason. Unresolved identity or
compatibility checks block the panel; they do not justify trying easier seeds.
No selection by loss, dimensions or expected difficulty. Freeze the resulting
five triples, base/group hashes, method order and exclusion record before scoring.
Use candidate-first on panel indices1/3/5 and comparator-first on2/4. Every group
and all replicates stay together. This is a proposal, not an existing reservation.
Do not inspect or tune on confirmation outputs before candidate freeze.

**Cost/horizon:**5×2×4h=40 science GPUh, protected; estimated4h setup/validation
allowance from overhead. At two GPUs, science alone requires at least20 elapsed
hours; queue and setup require additional slack. Aim for the existing Sep9–11
window and preserve Sep12 noon packaging. No shorter schedules to fit a queue.

**Telemetry/gate:** all rows valid; paired mean and median negative; at least3/5
wins; no per-topology harm above+0.75; every pair and leave-one-topology-out mean
reported. A leave-one-out sign reversal makes the result inconclusive. These
are the existing practical rules, not a five-sample proof of hidden top-three
performance. Early curves are descriptive. Failure retains a stronger validated
artifact; it does not authorize retuning against these five topologies.

## Longer-term research, outside these protected allocations

The six reviews contain complete conditional experiment sketches. They are
alternatives for a later research cycle, not an additional queue behind R2:

| Question | Exact detailed specification | Science cost and decisive boundary |
|---|---|---|
| Do joint donor relationships add information beyond marginals? | Professor P2: independently permute each coordinate across initial16 donors;377/379;seeds as R0 plus permutation97011 | 8h with qualified historical references,16h contemporaneously;+setup. A harmful scramble supports joint information, not a uniquely identified physical mechanism; intact kick donors can repair initial damage |
| Does local correction age explain native reset behavior? | PhD PHD-A/B: deterministic local transition audit, then per-slot correction age only | CPU mechanics first;8h variant or16h with fresh controls;+setup. Same global event step and wall clock; no combined LR/state change |
| Can cheap learned margins repay omitted screen evaluations? | ML-B in [ML review](machine-learning.md), following its grouped data audit | Fixed diagnostic label/training cap before any online score test; measure saved work directly; calibration alone cannot prove4h gain |
| Does sparse active-power information improve refinement? | EE2:3h common prefixes and1h native/projected tails on377/379 | 10h science+0.5–1h setup. Raw public power derivative cost counts;≤5% tail overhead and adequate eligible events required |

The [Freinberger review](neural-geometry-transfer.md) explains why a learned
representation, objective surrogate, power predictor and exact enforcement have
different data and test requirements. Millions of primitive SDF labels do not
make optical constraint-boundary labels free. Existing endpoints support local
metadata/proposal analysis now; they do not supply missing action counterfactuals.
