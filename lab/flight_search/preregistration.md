# FLIGHT-SEARCH-001: three complete search policies and reserved controls

Frozen design September23,2026. User requested a durable flight schedule, selected
three concurrent lanes and permitted the last full arm to finish after Thursday
September24 10:00Europe/Berlin (08:00UTC/16:00Shanghai). User requested the final
explanation after scheduling. This schedule has18science arms, each14,400scored
seconds, plus three600second mechanics pilots. No automatic retry, repair,
expansion, performance-based rescheduling, cleanup, heartbeat or submission change.

## Decision and evidence

Same packet for all four independent Astra-high personas:
`docs/research/evidence/2026-09-23-complete-incumbent-curves.json`; reviews and
synthesis under `docs/research/2026-09-23-flight-*.md`. All eight overnight policies
lost to native on423/424. SPG had low trial acceptance; RELAX/MATURE424 led early
and lost late; fixed423 crossed native at74.827minutes and won strongly. Whole
policies and numerical trajectories differ; these observations diagnose neither
an Adam ceiling nor a unique physical limitation.

Select three distinct hypotheses with affordable existing public-API paths:
DE: population differences supply useful correlated proposals;
COUPLING: restricting extreme reflectivities temporarily changes basin access;
JOINT: preserve donor endpoint modes and joint role structure, with long protected
refinement. New auxiliary-Jacobian and second-order methods remain eligible but
lack a derivative/memory/runtime gate; this schedule does not rush those paths.

These are new configurations in our work, not claims to invent differential
evolution, continuation, empirical priors or Adam. Any win is a policy effect;
causal component ablations are explicitly later work, never automatic successors.

## Exact schedule

Clustergalvani, SSHmlcloud-galvani, usergfh527, accountgehler,
partitiona100-galvani, QOSnormal. OneA100,4CPU,32G each science/pilot allocation.
Science04:35 allocation; pilot00:25; each own zero-evaluation smoke00:05,1GPU,2CPU,8G.
Maximum allocation85.5GPU-hours, nominal scored72.5GPU-hours; per-schedule authority,
not a standing cumulative limit. These include21smokes,3pilots and18science jobs.

| Stage | Lane1 | Lane2 | Lane3 |
|---|---|---|---|
| Mechanics | DE423600s | COUPLING423600s | JOINT423600s |
| 0 | DE423 | COUPLING423 | JOINT423 |
| 1 | DE424 | COUPLING424 | JOINT424 |
| 2 | Native425 | Fixed425 | Submitted-mixed425 |
| 3 | Native426 | Fixed426 | Submitted-mixed426 |
| 4 | DE425 | COUPLING425 | JOINT425 |
| 5 | DE426 | COUPLING426 | JOINT426 |

Each cell follows its own smoke byafterok; each successor smoke follows the prior
same-lane science job. Each first science follows its corresponding validated
mechanics pilot. No dependency crosses lanes, so at most3GPUs run at once.
All jobs are submitted before disconnect. Slurm owns continuation; a mechanics or
scientific validation failure blocks that lane without retry. A weak early loss
never fails mechanics. Other lanes retain their fixed order. No job starts scoring
at/after08:00UTCSeptember24; a started arm keeps its full scored clock.

Indices0–17 are stage-major, lane-minor. Topology and optimizer seeds are separate:
optimizer_seed199682+topology; proposal_seed200682+topology. Existing423/424 native
and fixed results are historical controls; new425/426 have matched N/U/S controls.
S uses the exact mixed-correction submission213 algorithm source and verified
submitted ZIP assets, with research instrumentation, not a portal replacement.
No H100 transfer or leaderboard prediction is implied.

At4h40 including smoke, six stages plus pilot/smoke reserve28h30 per lane before
queue delays. With launch near09:45Shanghai, planned upper-allocation completion
is14:15Thursday. Actual starts and ends come from Slurm, not this estimate.
Queue delay can push the last arm past arrival; scoring starts after the deadline
fail closed. No arm is shortened. This is18precommitted comparisons, not adaptive
selection from early curves.

## Scientific controls and data split

423/424 are reused development anchors. Reserve425/426 before observing any score;
local historical JSON audit freezes prior hashes/topology strings. On allocated
nodes check exact base/topology collision and donor absence before scoring; record
separate base/population/fork fingerprints. Check all four target topology strings
for exact donor exclusion. Known graph-equivalence/lineage closure is not certified:
report exact-topology-disjoint results, never graph-disjoint confirmation. The
shared public dataset is an allowed learned asset; no hidden competition knowledge.
No tuning or retraining after seeing425/426 outcomes is included in this schedule.

One optimizer seed per topology limits uncertainty. Two reserved cases are a
breadth check, not statistically adequate hidden-task generalization. No repeats
are included; a small gain requires a newly authorized repeat campaign. Report
per-case deltas, equal-case mean and worst harm versus each N/U/S, separately for
reused and reserved cases. No pooled selected-case mean or oracle portfolio score.
A promising follow-up requires mean improvement at least.01 againstNandS and
worst harm at most.02 on the reserved pair, plus explicit comparison toU; a large
single-case gain cannot erase harm. This is prioritization, never promotion.

## DE

16parents from exact native1024screen. Separate RNG controls distinct-index
DE/rand/1 population differences, alternatingF=.3/.8, binomial crossover.5 with
one forced coordinate, displacement RMS cap1. Child has128noisy Adam updates and
an evaluated matching state before feasibility-first parent competition. Among
infeasible states use finite returned penalty, not nonexistent max-power residual.
Archive includes matching x,m,v,coordinate ages before each update. Until10800s
create generations; after that admit best observed current child and continue
all16selected states for the remaining full clock. Partial final waves retain all
real logged outcomes. No child is scored from a prediction.

Updates use norm-one clipped gradients, betas(.9,.99),epsilon1e-8, LR.2→.02 over
14400s and logit noise.05→.005 over first30%, then.005. This NumPy update policy is
native-like, not bitwise original native. Measure winning lineages, generation
cost, diversity, and late continuation. Later ablation rotates matched-norm
difference directions while preserving proposals, local work and competition.

## COUPLING

16native-screen starts. Only public reflectivity roles receive narrower normalized
interval[a,1-a]. a=.10 until1800s, declines linearly to0at7200s at300s boundaries.
Internal logistic chart maps to actual native logits; analytic chain rule converts
returned gradients. Widening preserves physical points and resets only affected
reflectivity moments/ages. Other roles remain unchanged. Initial clipping to the
narrow interior is recorded. No replacement, kick or selection; same noisy Adam
scales asDE. Full original interval from7200s onward, original physical objective
and feasibility throughout. No topology, frequency or penalty changes.

Record mappings, accepted physical point continuity, gradient/step distributions
and incumbents. Full-budget failure can mean lost useful extreme initial regions,
not absence of narrow resonances. Later controls isolate selective resets and
initial clipping from interval continuation. Exact periodic wrapping is not used.

## JOINT

Size3empirical joint donor prior, not a new neural model. Canonical role assets
are checked against rawfloat64dataset rows; no topology-only multirow cache.
Group weight independent of number of endpoints; retain up to4diverse real designs
from each group's better half,64nearest same-size groups. Probability proportional
toexp(-Hamming/2); endpoint uniform within group. Matched public roles transfer
jointly; unmatched roles sampled uniformly as an explicit proposal component.
512jitter.15,256jitter.4,256uniform proposals; declaredunitclip1e-6 for logit mapping.
1024public exact evaluations afterlogging, then8best feasible-first plus8diverse
starts amongbest128. All16persist through14400s with quiet Adam betas(.9,.999),
eps1e-8 andLR.2→.02. Every source row/group and proposal RNG draw is retained.

No eligiblegroup, schema/role mismatch or unresolved declared lineage is a failure,
not a fallback. Target context/models/proposals may be prepared beforelogging;
custom evaluation compilation or target scoring may not. Later factorial contrast
separates joint prior from persistentquietrefinement, then coordinate scrambling
tests dependence structure at matched marginals and cost.

## Validation and retention

Focused algorithm, mapping, replay, source identity, deadline/dependency and
required Slurm controller tests must pass on unchanged bytes before freeze.
Each pilot keeps Objective max_time14400 and policy thresholds; a wrapper ends
new requests at600seconds. Validate finite gradients, real feasible logging,
public mapping and on-device compilation/memory. Synthetic tests exercise late
policy transitions without calling a physical simulator. Pilots establish mechanics,
not four-hour rank. No performance threshold triggers the next arm.

Runtime probes persist before first evaluation; bind actualA100class, dependency
and evaluator identities, x64settings, allocation and source/script hashes. Per-arm
rawcurves, parameter/gradient shards and mechanism state retained remotely. Source-
specific replay reconstructs optimizer state and all logged search coverage before
allocation success. Controller rows remain independent immutable lifecycle evidence.
No bulk raw arrays downloaded during travel; no remote cleanup. Later local full
retention and usage accounting require explicit remaining work, once perjob under
usage.lock. Full sources and exact schedule/job receipts remain reviewable locally.
