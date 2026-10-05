# Round 3 review: numerical optimization and trajectory continuity

**Scope revision, September 29:** the user subsequently approved Galvani A100,
three lanes. The [current campaign plan](2026-09-29-round3-decision-and-schedule.md)
supersedes this review's H100 proposal and authorization state. This dated review
retains its original evidence; A100 confirmation leaves H100 transfer unverified.

September 29, 2026. Independent numerical/physics review; local evidence only.
The clock read 12:27 Berlin during this review. No cloud action or upload.

## Recommendation and decision-changing check

Freeze the exact measured R policy as the provisional Round 3 candidate. Its
upside is credible but narrow: R beats S in the G1/G2 mean by .021746, with
one loss and one larger win. Keep N in the final matched comparison. Do not
introduce another optimizer, power operator, coordinate change or trajectory
controller into this checkpoint merely because the cleaned harness permits it.

My preferred next experiment is **S/N/R on two outcome-blind H100 contexts**:
six complete 14,400-second runs, 24 scored GPU-hours, at most three concurrent
GPUs. Use one optimizer seed shared across methods on each context; freeze the
two explicit topology/optimizer seed pairs in the main campaign plan before
scoring, with no power-count or donor-overlap filtering. Allow 4h30 per full
allocation: 27 allocation GPU-hours plus separately bounded mechanics. This is
a proposal, with neither capacity nor spending authorized by this review.

The decision-changing observation is the full paired mean of R versus N and S
on the **same new H100 cases**, plus successful execution of the exact packages.
Choose between the changed methods using complete means; report every per-case
delta and how the choice changes when either case is omitted. A tie can retain
the provisional R choice. No early stopping based on relative prefix losses.
If both changed methods lose to S, report that fact and make any Round 3
information-value choice explicit; novelty does not imply expected superiority.

R/S on three fresh contexts uses the same six runs and gives one more independent
topology for R confirmation. I prefer S/N/R here because the actual decision
still includes N: its G3 result is relevant, and there is no measured R/G3 cell.
Two fresh cases will not establish broad superiority, repeatability or top-five
rank. Repeat seeds and broader coverage belong in the final-deadline program.

## What the executed methods actually do

Source checked: the archived native asset in
`run_data/deadline-panel/proposed-20260928-1000/source.zip` is byte-identical to
`run_data/exp092/reference/rank4_compatible.py`, SHA-256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`.
The actual forks are in [variants.py](../../lab/probe_allocation/variants.py),
[mixed.py](../../lab/reset_age/mixed.py), and
[patch.py](../../lab/reset_age/patch.py).

- N is a complete donor recipe: 1,024 scored candidates, diversity-based 16-start
  admission, Adam in logit coordinates, donor kicks, two eight-slot groups,
  selection at .5/.8 budget progress and learning-rate decay .2 to .02.
- S changes the Adam bias-correction clock for alternating slots. N retains
  global age after clears; S mixes global age and age since moment clear. Both
  clear all moments at population selection under the baked configuration.
- R first selects 64 screened candidates by merit and gives each 24 gradient
  evaluations. C/U give all 64 12, then selected 32 another24, with ranked/random
  survivors respectively. All spend 1,536 refinement evaluations.
- C/U retain all 64 best visited points, including eliminated starts. R/C/U then
  pass these incumbents through the existing 16-start diversity admission and
  start the main optimizer with fresh moments. C/U preserve current state and
  moments *within their refinement rung*, not across main-loop admission.

Thus R versus C/U is an allocation/depth comparison. It is not an experiment
in preserving complete trajectories, and C/U do not erase logged feasible
incumbents when they stop refining a start. R refinement cost was 186.27 seconds
on G1 and 169.92 on G2; equal evaluation count is not exact equal wall time.

## The raw curves make full-horizon testing essential

Re-minimized timely feasible rows from retained `arm-{0..11}/run/trace.json`.
These values are observations, not interpolation or extrapolation:

| Case / method | 2h | 3h | 4h |
|---|---:|---:|---:|
| G1 S | .190469 | .175842 | .163749 |
| G1 N | .209619 | .195650 | .184018 |
| G1 R | .238847 | .208692 | .192693 |
| G2 S | .161384 | .155051 | .153853 |
| G2 N | .383662 | .307239 | .278134 |
| G2 R | .409333 | .244354 | .081416 |
| G3 S | .413554 | .411766 | .411347 |
| G3 N | .249537 | .081993 | .005269 |

R's sole winning case is still far behind S at three hours. It first beats S's
eventual endpoint at 11,869.96 seconds, about 3h18m; R improves by .162938 during
the final hour. N/G3 improves by .076724 during that hour. These are direct
counterexamples to selecting the better four-hour method from these prefixes.
They do not show that retaining any particular discarded chain would have won.

The R/G2 phase log contains donor kicks and both selections. The eventual gain
cannot be attributed solely to uniform refinement, its initial point quality,
one donor event, or the .8 selection. Equal seeds do not preserve identical
continuations because the learning-rate schedule reads elapsed wall time.
The current record lacks counterfactual full states for discarded trajectories.

Primary endpoint/identity map:
[final-summary.json](../../run_data/deadline-panel/proposed-20260928-1000/derived/final-summary.json).
For R/G2, raw is
[trace.json](../../run_data/deadline-panel/proposed-20260928-1000/retained/arm-9/run/trace.json)
and [mechanism.json](../../run_data/deadline-panel/proposed-20260928-1000/retained/arm-9/run/mechanism.json).

## Physical and numerical constraints

The useful distinction is box membership versus physical feasibility. A sigmoid
keeps parameters inside coordinate bounds; it does not enforce optical power or
other physical constraints. Score only Objective-admitted feasible points. A
penalty can guide infeasible search, but a low penalized surrogate is not itself
a feasible endpoint.

The native tight inverse mapping explicitly preserves boundary values to finer
precision for sensitive lengths. The observed high sigmoid saturation is not a
proof that this mapping causes poor search: useful physical optima may be on a
boundary, and winning runs can have more saturation. Float32, a new mapping or
larger batches are legal design possibilities whose numerical and memory
behavior must be measured. They are not safe speed substitutions without a
feasibility/gradient/endpoint check on the target runtime. See the measured
[night profile](2026-09-28-night-mechanism-profile.md).

Current [official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md)
and [Objective API](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/Objective-API-Reference.md)
were opened September 29. Public context and supplied warmups are available
before logging; result-producing work and custom evaluation compilation are
charged after logging. The supplied Objective remains the simulator boundary.
Method precision, population, coordinate map and allocation are not universally
fixed by the inherited implementation. Qualification must respect the H100 and
whole-container limits as well as the scored horizon.

## A distinct hypothesis for the final deadline

**Untested hypothesis:** discarding a temporarily poor trajectory loses future
improvement more often than a state-preserving allocation policy can justify.
The evidence motivates testing this, not assuming its truth. Its opportunity
cost is reduced refinement elsewhere; preserving arrays does not preserve the
time their future continuation needs.

Do not relabel unchanged-survivor moment retention as a new method. EXP113
already tested that intervention for four hours and lost .411689 versus .071997;
the later M policy activated correct retention but had mixed policy outcomes.
See [EXP113 closure](../../research_artifact/evidence/reports/exp114_terminal_closure_2026-09-11.md)
and [M's measured state transitions](2026-09-25-next-ml.md).

A useful next causal experiment forks a complete native state immediately before
one registered replacement event and compares the existing replacement with
continued refinement of the displaced trajectories, using the same remaining
charged budget. Record X, moments, correction ages, global step, incumbent
coordinates/merits, RNG, donor counters, pending selections and history used by
ranking. Include the common prefix in all reported four-hour outcomes; never
grant each tail a fresh four hours or restart the learning-rate progress clock.

Start with this intervention diagnostic before building a learned router or
dormant trajectory bank. If continuation wins sufficiently often to justify a
whole-policy design, compare a fixed budgeted bank scheduler with the unchanged
policy on fresh complete runs. No off-policy outcome labels can be recovered
for unchosen actions from current donor/trajectory logs alone.

When preserving a refinement trajectory, pair the optimizer state with the
*current* coordinate at the same instant. A best-so-far coordinate may be old;
combining it with the latest moments invents a different state. To restart from
an incumbent, explicitly reset or save its contemporaneous state and test that
policy. Keep this work after Round3 package freeze: the current two-case R win
supports qualification of R, not adding an unmeasured controller to it.

## What cleanup changes

The small [runner](../../lab/experiment.py), [public context](../../lab/experiment_context.py)
and [scorer](../../lab/experiment_scoring.py) admit a complete alternative method
without inheriting fixed power counts,16 chains, Adam, logit coordinates or
historical campaign gates. This is expressive freedom, not performance evidence.
The runner is not a kill-safe remote worker or durable scheduler, and it does
not automatically retain the complete states needed for the fork experiment.
Round3 should exploit the ability to test the exact candidate cleanly; the final
campaign can exploit the broader design space with measured causal questions.

## Independent draft package audit

Checked all members and ZIP hashes against the new package manifests; the exact
forks and frozen scientific dependencies agree. Direct subclass entry, isolated
imports, x64 setup and recorded-failure surfacing pass ten focused tests.
R ZIP is `8969ec0bd2930097defef2e8e623b69aac1dc7e51bc785f5bda9509f28dc65c0`.
Receipts live in `run_data/round3-preparation-20260929/`.

An actual zero-evaluation donor-index load from an isolated R extraction found
12,437 donor topologies: 11,678 size3 and759 size4. All11,678 size3 donors have
canonical keys. The759 missing cached mappings are size4, excluded by the
size-string match for this3×3 task; universal donor-cache coverage is not claimed.
The first all-size assertion failed and the size census resolved that mismatch.

No blocking draft-package defect remained in this audit. Removing campaign file
observers preserves optimizer source, not historic wall-clock trajectories.
The inherited inner optimizer overwrites the Objective's display name, so use
explicit method/fork/ZIP identities. Imports used local NumPy2.5.2 rather than
declared2.4.6; actual dependency installation and H100 qualification remain
required. No cloud or official-container execution occurred during this review.
