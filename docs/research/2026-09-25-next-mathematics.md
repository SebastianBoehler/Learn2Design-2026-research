# Mathematics and experimental-design review: overnight wave

Independent review, September 25, 2026. Active review began **08:20:08 UTC**.
Completion time is recorded below. No cloud actions, instance scoring, frozen
source changes, or submission changes were performed.

## Decision and evidence scope

**Do not promote P, M, or T from this panel.** Preserve P423's discovery,
but investigate the measured clock sensitivity before attributing M425's
advantage to moment retention or treating the earlier P426 win as reproducible.

Read current STATUS, contracts, research guide, overnight preregistration,
source and prior repeat analysis. Independently reconstructed all nine
endpoints from finite, feasible Objective samples at seconds <=14400;
verified SHA-256 for **3,018 listed payload files**, base/seed matching, and
read the existing validation receipts. This is not a fresh execution of every
mechanism validator. Sources: [nine retained arms](../../run_data/overnight-wave/retained-20260924/arms),
[frozen controls](../../lab/quota_dev/controls.json),
[prior P426](../../run_data/second-wave/retained-20260924/arms/1).

| Case | P | M | T | Native N | Fixed U | Submitted S |
|---|---:|---:|---:|---:|---:|---:|
| 423 | −.253365 | −.209809 | .417290 | .356683 | −.206510 | absent |
| 425 | .313491 | .074027 | .232773 | .185342 | −.032796 | .000662 |
| 426 | .405114 | .404970 | .386294 | .159484 | .404380 | .282620 |
| Three-case mean | .155080 | .089729 | .345452 | .233836 | **.055025** | undefined |

Mean paired differences versus U are P **+.100055**, M **+.034704**,
T **+.290427**; positive means worse. Against S on only 425/426 they are
+.217661, +.097858, +.167893. Changing the comparison panel changes its
estimand: the two-case S mean cannot be compared to a three-case method mean.
N remains the strongest observed control on426; U on425. These casewise
winners are an oracle diagnostic, not an executable selector.

Current P426 .405114 versus prior .154376 gives **.250738** repeat spread,
despite identical topology/base, seeds, admission arrays and algorithm fork.
Both observations remain in the ledger. Selecting only the winning repeat
would manufacture a result; selecting only the latest would conceal variance.
The mean of two is .279745, but two same-seed, differently instrumented runs
cannot estimate a dependable performance distribution.

## First-update clock drift is measured, not conjectured

P and M use identical initial X and zero moments/ages. Their memory-selection
intervention is inactive until about7201s. Yet M425's best feasible loss
immediately before that event is **.185622**, versus P425 **.351483**.
That .165861 lead predates the intervention and cannot be its consequence.
P423 is already −.015276 while M423 is .442419 before the same intervention.

The actual reference uses clipped gradients and
`alpha(t) = .2 * (.1 + .9 * (1 - t/14400))`.
At the first update, bias-corrected fresh Adam gives
`x2 = x1 - alpha * d`, `d = clipped_g / (abs(clipped_g) + 1e-8)`.
Fit alpha from retained x1/x2 by scalar least squares; every run's maximum
coordinate reconstruction residual is approximately1.8e−15.

| Case | Fitted alpha P | Fitted alpha M | max actual x2 difference | gradient-only contribution |
|---|---:|---:|---:|---:|
| 426 | .18729911600649 | .18735852599740 | 5.9410e−5 | 2.60e−14 |
| 425 | .18758296805918 | .18761075813472 | 2.7790e−5 | 6.85e−12 |
| 423 | .18628522562981 | .18622189051807 | 6.3335e−5 | 3.71e−13 |

Decompose `xP2-xM2 = alphaP*(dM-dP) + (alphaM-alphaP)*dM`.
The full decomposition residual is below3.4e−15. Thus **the observed initial
P/M coordinate mismatch is essentially entirely the different wall-clock
learning rate**, rather than first-gradient roundoff. The largest raw first
gradient differences are only1.89e−13. This identifies an initial perturbation,
not a proof that it alone causes the final endpoint gap. Later decisions,
roundoff, hardware timing and changed states still interact.

For **prior versus repeated P426**, old telemetry saved step1 then step50,
not x2. Therefore the identical decomposition cannot be performed exactly.
Old first-state capture is1022.2032356s; its next evaluated chunk ends at
1024.7254338s. The intervening alpha read implies
`alpha_old in [.1871909321, .1872224596]`, whereas new alpha is .1872991160.
The forced alpha difference is7.666e−5–1.082e−4; the first-gradient-roundoff
coordinate contribution is at most1.66e−14. A local prediction using the
new second-state first-row gradient gives a loss difference5.59e−5–7.89e−5,
containing the observed6.68e−5. This supports clock drift strongly, but the
missing old x2 and unbounded Taylor remainder prevent quantifying an exact
unexplained loss fraction. Do not report a percentage explained for that pair.

Instrumentation is consequently part of this timed algorithm's effective
input: serialization changes future alpha even before it changes how many
updates fit. Identical seeds are not identical treatment trajectories.

## Donor identity does not specify an experiment

P423 and M423's winning descendants trace to donor723. T423 also sampled723,
but that lineage never supplied a global incumbent. Their births differ:

| Method | Birth seconds | Slot | Bias-correction clock | Initial loss |
|---|---:|---:|---|---:|
| P423 | 5306.3 | 5 | global | 10.5867 |
| M423 | 8123.6 | 6 | reset age | 10.7833 |
| T423 | 4608.3 | 12 | reset age | 10.3780 |

All three births were physically feasible. P/M initial logit vectors differ
by maximum2.5475 and Euclidean norm12.9681; P/T by3.1877 and14.1289.
The source adds .7-standard-deviation Gaussian perturbations after transplant;
subsequent random-stream consumption and assignment also differ. T's lower
birth loss is followed by approximately4.486 best loss after512 updates,
versus P's .123 and M's .797. Neither donor identity nor initial loss predicts
the observed continuation. No birth-gradient explosion was established.

P425's winner descends from8629; M425/T425 from8219. P426's winner descends
from an initial proposal, M426 from an initial native point, and T426 from8110.
The old P426 winning donor7016 was not selected in the repeat. This is evidence
for path-dependent discovery and allocation, not evidence of a universally
superior proposal, donor, optimizer clock or physical mechanism.

## Statistical and contract interpretation

The independent sampling unit for topology generalization is a topology,
not an Objective evaluation, lineage, hourly checkpoint or GPU batch.
These three repeatedly inspected cases form a development panel. Reusing them
for debugging is efficient; calling them an untouched confirmation set is not.
Millions of evaluations do not turn three cases into a large sample.

Separate three estimands: performance conditional on these bases and seeds;
variation over optimizer seeds on a fixed topology; performance over new
topologies. The present panel directly describes the first only, with runtime
variation demonstrably unresolved. M/P paired seeds improve bookkeeping but
do not guarantee positive correlation or exact coupling after adaptive events.
A simple three-pair sign test could not yield a one-sided p below1/8 even if
all cases favored a method; here treatment was selected adaptively anyway.
No bootstrap of hourly samples repairs these limitations.

The contract measures arithmetic mean of best feasible logged loss on ten
new hidden topologies after a full14400s budget, on the official H100.
These A100 results are development evidence. Maintain endpoint mean as primary;
use worst harm, feasible discovery time and curves as diagnostics. A large
negative feasible loss can legitimately dominate the arithmetic mean; replacing
it with ranks or a median silently changes the competition objective.

Public context, bounds and permitted donor initialization may be used before
logging. Instance evaluations and custom raw-callable compilation must follow
start_logging and remain charged. All proposed methods below preserve the
Objective archive and full clock; no private simulator access is needed.

## Primary literature read and precise relevance

1. Patterson, Neumann, White and White, **Empirical Design in Reinforcement
   Learning**, JMLR25(2024), [complete paper](https://www.jmlr.org/papers/volume25/23-0183/23-0183.pdf).
   Read variance/interval distinctions, selection bias, paired comparisons and
   separate environment/algorithm seeds. These experimental-design distinctions
   transfer to our topology/optimizer hierarchy; the paper does not establish
   optimizer performance or a minimum universally sufficient run count here.
2. Kingma and Ba, **Adam**, [author full text](https://arxiv.org/pdf/1412.6980).
   Read Algorithm1 and initialization bias correction. Its first-step algebra
   supports the decomposition above. No claim of general nonconvex convergence
   or correctness of every historical regret argument is required.
3. Salmon, Moraes, Dror and Shaw, **Parallel Random Numbers: As Easy as1,2,3**,
   SC2011, [author full text](https://www.thesalmons.org/john/random123/papers/random123sc11.pdf).
   Counter-based keyed streams can attach a perturbation to an event identity
   without relying on preceding random calls. They do not make floating-point
   GPU evaluations or wall-clock branch decisions deterministic.
4. Sun and Nocedal, **A Trust Region Method for the Optimization of Noisy
   Functions**, [author full text](https://arxiv.org/pdf/2201.00973).
   Read algorithm and bounded-error/smoothness assumptions. Our tiny observed
   first-gradient discrepancies do not establish uniform error bounds, and
   constraint penalties may violate smoothness. This paper therefore does not
   license a convergence claim or an automatic trust-region recommendation.
5. Dewancker et al., **A Strategy for Ranking Optimization Methods using
   Multiple Criteria**, [complete proceedings paper](https://proceedings.mlr.press/v64/dewancker_strategy_2016.pdf).
   Read endpoint/curve criteria and repeated-run setup. Different criteria can
   rank methods differently; its ranking procedure must not replace our
   specified arithmetic-mean endpoint score.

## One primary candidate: update-index cooling

**Hypothesis.** Removing continuously varying wall time from local step size
reduces sensitivity to initialization/telemetry delay without eliminating
useful global exploration. Better endpoints remain an unproven second claim.

**Executable complete policy.** Keep P acquisition,16 slots, donor source,
protection, within-deme selection, moments, correction clocks, and all existing
wall-time restart/selection decisions. Change only the learning-rate multiplier:
for completed local gradient wave k starting at0, use
`alpha(k)=.2*(.1+.9*max(0,1-k/7000))`.
The7000-wave scale is an explicit development choice near observed throughput,
not a theorem or a hidden evaluation-budget increase. At/after7000 updates
continue at.02 until14400s; if fewer fit, still stop at14400s. All screening,
bookkeeping and calls remain charged; cost is the same16-chain batch layout,
with negligible scalar arithmetic overhead and no extra Objective calls.

**Expected signatures.** Matched initial gradients imply the same first-step
alpha independent of capture timing. Before adaptive events, displacement
mismatch should track gradient numerical error rather than a1e−5 alpha term.
Record alpha itself, objective time, wave, donor keys and clocks to verify this.
A fake-clock unit test can validate invariance without expensive simulation.
Wall-time restart boundaries can still diverge: no bitwise endpoint promise.

**Falsifiers/gates.** Reject the mechanism implementation if host timing still
changes alpha at equal k. A validated mechanistic pass does not promote it.
Require full-budget paired improvement over its P control without losing to U
on the shared-case mean; include S on a subsequent confirmation panel. Worse
feasibility or broad endpoint harm kills this specific schedule, not every
update-based schedule. H100 throughput may require separately preregistered
scaling; do not silently tune7000 from held-out results.

**Secondary idea, lower priority: faithful donor tickets.** Preserve P's full
policy but replace every other donor perturbation amplitude .7 by0, selected
by per-deme injection ordinal, still consuming the original Gaussian draw.
Each injection uses the usual retrieved donor and slot/clock; no extra probe
or scoring call. This purchases exact-transplant attempts while retaining
escape attempts, at the cost of fewer perturbed attempts. Log fidelity choice,
donor identity, birth coordinates and1/32/256-update progress. The hypothesis
is that some transferred basins are destroyed by .7 perturbations; it fails
if faithful starts rarely survive or their endpoint gains do not compensate
lost exploration. Because donor selection adapts, donor-level comparisons
remain descriptive. This is not evidence that donor723 should be hard-coded.

## Three-lane spending recommendation

First spend zero GPU time on the clock algebra, source audit and fake-clock
regression. Future experiments should use equal capture schedules, immutable
source/runtime identities, a recorded alpha, and separate topology/optimizer
seeds. Event-keyed random inputs are useful future instrumentation, but changing
both RNG semantics and cooling in the same comparison confounds attribution.

For a **six-arm development campaign**, two simultaneous three-lane waves:
run P, update-index P, and U on425; repeat that identical trio on426.
Randomly permute lane allocation between waves. Budget two full14400s waves
plus measured setup/cooldown, approximately8h scored wall time, typically
longer operationally. Existing S comparisons remain explicitly historical;
this campaign does not establish submission superiority or fresh generalization.
Read both complete waves before changing the candidate. Do not spend the third
lane on a second speculative candidate when U is the stronger relevant control.

If this passes, use423 to test preservation of the new discovery, then freeze
one candidate and compare candidate/U/S on untouched427 and428, if the current
ledger still confirms those cases are reserved. Two new cases are a narrow
confirmation panel, not a confident estimate over the ten hidden cases. Any
subsequent tuning on them converts them to development cases. Do not launch
these suggestions without the user's campaign authorization.

Review completed **08:33:19 UTC**; elapsed active research/review
**13.2 minutes**. Independent analysis preceded reading
the new physics report; its donor interpretation was consistent with these raw findings.
