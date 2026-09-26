# Raw-data review and overnight development wave

September 24, 2026, 21:13 Berlin. This is the analysis and frozen launch record
for `OVERNIGHT-WAVE-001`, not a forecast of its results. Source
`a367bd7c5afe3e731bdbc248e6f499dbfe8ff2ce2d1cbf0db30b7380c1e2d280`,
[protocol](../../lab/overnight_wave/preregistration.md),
[preparation](../../run_data/overnight-wave/preparation.json), and
[exact jobs](../../run_data/overnight-wave/deployment.json) govern the run.
Submission 213 remains unchanged.

## Review outcome

Independent mathematics review reconciled 39 recent science/pilot endpoints
against the feasible Objective curve at their actual horizons and all 326
second-wave payload hashes. P426's .154376 advantage over native N=.159484 is
real but only .005108. It first crossed N's final loss after 13,278 scored
seconds, and the winning evaluation occurred at 14,398 seconds. Its winner
descended from a *later donor restart* in the proposal-assigned deme, then a
selection copy; the original proposal start has not been shown to cause the
gain. Protection within demes was already in submission 213. The new policy
changes acquisition and allocation to those existing deme schedules.

The matched controls make topology dependence concrete. On 423–426, U−N is
−.563193, +.035570, −.218138 and +.244896. U wins the four-case mean, yet
excluding 423 reverses that comparison. On only 425/426, submitted S has mean
.141641, N .172413 and U .185792. There is no universally strongest observed
control. Previously observed cases are development data for *our own adaptive
design decisions*, even without fitting a model. A fixed 3–10-case panel saves
control compute and is sensible for iteration; expanding it to 20–50 inspected
cases does not manufacture an untouched confirmation set. A future policy
should be frozen before 427/428 and checked there after this wave. Exact base,
seed, scored horizon and runtime must still match the retained controls.

The ML review found a direct intervention hypothesis: at P's step-5832
selection, the eventually useful slot kept its coordinates but cleared Adam
moments/age. Its next logit update norm was 8.79× a one-step retained-memory
counterfactual. In physical coordinates the reset moved reflectivity 10.0×,
tuning 14.7× and length 4.1× as far. This does **not** prove memory helps
the endpoint: EXP113 tested retention on submitted S and lost .411689 versus
.071997 on another case. The physics review found DRIVE's eight accepted
squeezing changes had median gain only 7.31e−10, and its profiled parents were
.294–5.307 worse than the incumbent. Its accepted power changes repaired
infeasibility but worsened sensitivity; no feasible-parent power change helped.
This supports waiting for a competitive-lineage, per-source power/headroom
experiment rather than spending an overnight lane on another blanket profile.

## Evidence pipeline review

The recent files are authentic but not uniform. Older N/S and U arms retain
Objective curves and acquisition arrays (roughly 12/48 MB per case), without
continuation `X`, gradients, moments or ancestry. Q retained sparse `X` and
gradients but no moments; REFINE retained acquisition and its first handoff;
P retained sparse matched state, moments and 25 lineage events; DRIVE retained
interventions rather than continuous optimizer state. The full evaluator arms
retain more (roughly 375–429 MB each). Old missing states cannot be reconstructed
from seeds or scalar losses, especially across devices. No run has a device-level
GPU trace. The new bounded telemetry records paired evaluated coordinates,
gradients, moments, ages and lineage at steps 1–2 and 50–51, etc.; event-boundary
states, final evaluated state, feasible incumbent state, logged time and SHA-256
checks. It observes existing Objective calls, adding **zero** simulator calls.
After a registered arm reaches `COMPLETED 0:0`, the local
`lab.overnight_wave.retention` command checks exact Slurm/source identity,
copies only that arm's raw directory and runs its full validator before
publishing a local retention receipt. It was added after the execution bundle
was frozen and does not change the running policy.

One missing physics field remains: existing aux values include per-group powers,
but this wave does not retain those arrays. We should add raw power values,
thresholds, signed headroom and constraint activity to the *next* frozen source,
after checking capture cost and the public contract. Scalar penalty is not
signed clearance. This omission limits interpretation of future power profiles;
it does not invalidate this wave's feasible loss comparison.

The invoked review-agent pass found and fixed a dependent-smoke controller
timeout before launch: later smokes can wait hours, so all 22 controllers now
have an 86,400-second lifetime. The simplify-and-harden pass kept this as a
small local wrapper and exact validator, with no historical source rewrite.
All 1,411 repository tests, artifact validation and doctor passed; the frozen
bundle passed 133 focused/controller tests. Independent read-only review found
no remaining launch defect. Live science behavior remains to be observed.

The prompt/scaffold audit found the current `STATUS.md` → contracts →
`research-approach.md` → exact raw receipt reading order sound. Dated persona
prompts and handoffs contain historical action suggestions and must not become
standing authority. The reviewer brief should require, for each claim, an exact
raw artifact and horizon, a competing explanation, a prediction in future raw
data, a feasible full-budget comparator and a paper's actual accessed version.
The four independent reviews followed this pattern. The one concrete guide
change is explicit: repeatedly inspecting a topology adapts *our research
choices*, even when no algorithm weights are trained on it.

## Registered questions and raw signatures

All three policies use the same measured 426 first, then 425, then 423, with
one full 14,400-scored-second arm per policy per case. Same-seed P426 is a
repeat, not another topology. M/T have 2,400-second mechanics pilots; pilot
losses never count as four-hour evidence. Each lane is serial and each arm has
its own zero-evaluation smoke. Slurm `afterok` blocks a later arm if validation
of its predecessor fails. At most three campaign GPUs run concurrently. The
last full arm may finish after 10:00 Berlin September 25 because a full
four-hour horizon is kept intact.

| Policy | What changes | Positive signature | Falsifying or cautionary signature |
|---|---|---|---|
| P: PORTFOLIO | Repeats the prior 8-native/8-proposal admission, protected mixed clocks and public-donor restarts. | P426 repeat near or below .154376; lower feasible endpoints than the strongest matched control on 425/423; useful later lineages across cases. | Repeat loses the .005108 margin or P harms other cases; winning paths depend on rare late donor luck. |
| M: MEMORY | P with unchanged selected survivors retaining Adam moments/ages; replaced slots reset. | Paired selection states show retained history, smaller immediate physical jumps, later feasible curve beating P, not just a better first step. | Retention stalls exploration or repeats EXP113's full-horizon loss; early smoothness fails to improve endpoints. |
| T: NATIVE_TWIN | Uses only the 1,024 native screen to seed two disjoint eight-chain demes; drops P's 8,192 fixed proposals and ~900s acquisition. | Earlier continuation progress and competitive late donor lineages on several cases, implying P's proposal spend is unnecessary in this complete policy. | P's proposal-assigned half wins on multiple cases, or native-only starts lose late breadth. Donor choices also change, so this is not an isolated cost ablation. |

Report full feasible incumbent curves, each case's loss, paired absolute deltas
to N/U and S where it exists, the equal-case mean and worst harm. Because losses
can cross zero, percentage improvement is misleading. A useful result is a
material mean gain without a large case regression; it would justify freezing
one policy for untouched 427/428 and eventual H100 confirmation. There is no
defensible hidden-ten-topology mean or ranking claim from these known cases.

## Literature and contract

The original [Rinnooy Kan–Timmer 1987 Part II](https://doi.org/10.1007/BF02592071)
full text was obtained via the user's IU access and retained privately under
ignored `run_data/literature/`. Its convergence setting does not justify hard
fingerprint basin deduplication for our high-dimensional, nonmonotone Adam
paths. [Cawley–Talbot](https://jmlr.org/papers/volume11/cawley10a/cawley10a.pdf)
and [adaptive-data-analysis work](https://arxiv.org/pdf/1506.02629) support
treating repeatedly inspected cases as development data.
[COCO](https://numbbo.github.io/coco-doc/perf-assessment/) distinguishes final
fixed-budget quality from time-to-target; our scored contract selects feasible
fixed-budget quality. [Kimble et al.](https://arxiv.org/pdf/gr-qc/0008026)
and [Buonanno–Chen](https://arxiv.org/pdf/gr-qc/0208048) motivate conditional
power/phase studies, but do not prescribe a universal update for arbitrary
challenge topologies. These papers inspired testable mechanisms; none
guarantees an endpoint gain here.

The local and official challenge contracts agree on the critical scope: supplied
Objective, four hours of scored time after logging, feasible best loss, arithmetic
mean over ten hidden new topologies, and H100 official evaluation. Public
context, donor data and Objective-provided warmups can inform legal setup;
instance scoring or custom raw-callable compilation must remain inside the
scored clock. These A100 development arms make no Codabench submission change.
