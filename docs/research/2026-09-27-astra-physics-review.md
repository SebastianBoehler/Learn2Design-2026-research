# Physics review after the fresh S/H/U/F panel

September 27, 2026. Independent GPT-6 Astra review of source and retained raw.
No cloud inspection, simulator evaluation, optimizer launch or submission action.
Current STATUS, contracts, manifest, research guide and catalog entry point were
read first. Frozen raw and source identities outrank the interpretations below.

## Raw corrections to the preceding explanation

**S and H started from identical selected arrays on all four cases.** Compared
`run_data/fresh-panel/failed-raw-20260926/arms/{0,2,4,6}/selected-starts.npz`
with H's `power-starts.npz` at
`run_data/fresh-panel-h/retained-20260926/arms/{1,5,7}/` and
`run_data/fresh-panel-h/retained-20260927/arms/3/`:
`np.array_equal` is true for every pair and maximum absolute difference is zero.
Both methods use original rank4 source SHA-256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`.
H's `native16` label still includes that source's donor initialization.

The [pre-F/U retrospective](2026-09-27-pre-fu-retrospective.md) statements that
S/H donor starts or initialization differ are contradicted by these arrays.
Their actual differences include S's mixed reset-age clocks versus H's native
clocks and power-child coordinate ages, power interventions and replacements,
and the resulting timing and trajectories. Whole-policy confounding remains.

**The lane-3 breakthrough was not directly removed by H.** In S arm 6,
`curve.json` first passes .4/.3/.2 at 4291.9/4721.8/5711.1 scored seconds.
The corresponding `aux-00077.npz`, `aux-00098.npz` and `aux-00119.npz` locate
all three crossings in slot 11, an uncorrected/global-clock S slot. H arm 7's
`result.json` records no power insertion into slot 11, and its native kicks
do not touch that slot before the approximately two-hour selection. Neither
"H killed the winning slot" nor "reset-age correction directly caused the
breakthrough" is established. Clock-dependent learning rates, indirect search
effects and floating-point trajectory sensitivity remain competing explanations.

**Regular aux capture samples one half of the population.** The frozen capture
runs every 100th eight-row gradient call, while each complete wave contains two
calls. Regular frames therefore select slots 8--15, apart from the special first
frame. Improvement frames have their own outcome-selection bias. This is visible
in `lab/fresh_panel_fu/aux_capture.py` and retained record call numbers. Neither
subset estimates whole-population feasibility; use complete curve flags for that.

**Aux minima require the scoring cutoff.** S arm 2 contains auxiliary loss
.105652 at approximately 14400.793 seconds, whereas its accepted four-hour
curve/result endpoint is .107397. An unrestricted minimum over aux arrays is
not the score. Use the original curve timestamps and frozen endpoint definition.
These are capture/interpretation limits, not a reason to alter historical bytes.

## Physical quantities and measured limits

The inspected `dfbench` implementation combines quantum, amplitude and frequency
noise, then computes mean log10 candidate/reference sensitivity plus summed
power penalties. Physical feasibility independently requires every group power
to satisfy its threshold. Coordinate boxes and sigmoid mapping do not enforce
that condition. Negative loss is legitimate and is not an event-rate estimate.

For power ratio `r > 1`, the default penalty is `1 - 1/r`; its derivative weakens
at large violations and it has a threshold kink. `aux['violations']` contains
penalty contributions, not signed physical clearance. Use powers and thresholds.
Small logit gradients need not mean physical stationarity near sigmoid bounds;
conversely, saturated coordinates can be legitimate optima. Fresh winners contain
many saturated variables, but their counts alone do not diagnose failed search.

At the valid S incumbents, maximum power/threshold by group is:

| Lane | Hard | Soft | Detector | Retained aux frame |
|---:|---:|---:|---:|---|
| 0 | .998874 | .072920 | .972279 | S arm 0, `aux-00294.npz` |
| 1 | .990231 | .979973 | .716861 | S arm 2, `aux-00404.npz` |
| 2 | .999691 | .336562 | .848051 | S arm 4, `aux-00273.npz` |
| 3 | .999792 | .995675 | .870178 | S arm 6, `aux-00254.npz` |

All paths are under `run_data/fresh-panel/failed-raw-20260926/arms/`.
The tight margins motivate constrained local motion. They do not establish KKT
activity, prove that increasing source power helps, or reveal frequency-resolved
noise and optical field operators. The retained aux does not contain those data.

## Why H was promising, and what its results establish

H425 finished -.010639 versus contemporary N425 .183048 and U425 .391519,
with 7/16 accepted local power moves. Their immediate gains sum to .010799;
the much larger endpoint difference is not explained by this sum. Older U425
was stronger at -.032796. Exact newer records are
`run_data/followup-wave/retained-20260925/arms/{0,1,2}/result.json`.

Fresh H accepted 8/11/9 of 16 model stages on lanes 0/2/3, spending only
51.85/54.96/56.95 seconds on the power episodes. H5 and H7 gained approximately
.0268/.0245 immediately from accepted stages, but final H-minus-S effects were
-.3396/+.2416. H7's full-curve feasible fraction was 81.5%, versus S's 77.4%.
Its harm is not explained by simply being feasible less often.

H changes only source-power coordinates, using finite differences of .001 in
normalized physical power and a .02 trust radius. It cannot directly change
routing, phase or squeezing. Accepted stages prove a feasible immediate local
improvement. The large final differences require downstream trajectory effects;
the present lineage evidence does not isolate their cause.

Sources: `lab/followup_wave/power_operator.py`, `power_profiles.py`, and the
three validated fresh H `result.json` files listed above. H3's near-complete
curve remains provisional because final serialization failed; it does not make
a validated four-case H gate. See [H results](2026-09-27-fresh-panel-h-results.md).

## What U and F add

U/F spend approximately 16--20 minutes before main refinement, versus about
two minutes for S. Their 8192 proposals change admission and subsequent paths
at a real cost. U also uses native correction ages, so U-versus-S is not a
proposal-only contrast. F uses mixed ages but changes acquisition, admission,
protected populations and donor births.

At four hours, lane 3 is S .169773, U .413184, F .392108. On lane 1, F leads
at hours two and three but misses S's late gain. Every F donor birth has a
feasible observed return in its recorded window; final incumbents on lanes 1/3
descend from perturbed births. Both still lose S. Exact copying has no isolated
demonstrated benefit here. Full records are
`run_data/fresh-panel-fu/retained-20260927/arms/{0..7}/`; see
[complete paired results](2026-09-27-fresh-panel-fu-results.md).

Older results warn against confident physical stories from single runs: U423
was -.206510 historically and .414957 in the later follow-up; P426 spans
.154376--.405114, and N426 .159484--.278762 in retained runs. These are recorded
policy/runtime outcomes, not a controlled estimate of one physical cause.
The [September 25 overnight results](2026-09-25-overnight-wave-results.md) and
[September 26 first read](2026-09-26-followup-first-read.md) bind their raw paths.

## Sunday choice and distinct conditional hypothesis

My near-term preference is one frozen **S-based power-intervention policy** on
all four retained S cases, with no default S reruns. Preserve S's initializer,
admission, demes and mixed-age semantics. Test H's inexpensive power operator at
existing replacement opportunities, retaining the parent and admitting a child
into a slot already selected for replacement. State reset must follow explicit
destination-slot semantics; importing H's coordinate ages into mixed S without
a tested definition would add an uncontrolled intervention.

A roughly 100-second probe cap is an engineering proposal motivated by measured
52--57-second H costs, not an optimized setting. Freeze the actual method before
scoring. Extra work still changes S's continuous clock-based learning rate;
preserving component definitions does not preserve identical trajectories.
The primary endpoint is full-14400-second equal-case mean versus retained S.
Report all paired effects, worst harm and child descendants. An early loss
screen cannot settle this horizon, and a tiny adaptive-panel gain is not a
submission claim. Candidate replication or frozen confirmation follows promise.

A distinct hypothesis is a **coupled constraint-tangent local branch**: from a
feasible archived S state near a power limit, obtain derivatives of sensitivity
and a small active set of powers through public aux, then construct a trust-region
direction respecting the linearized constraints. It would allow coupled optical
coordinate motion, unlike source-only H; it would model optical constraints,
unlike box-only SPG. Actual trials must still pass real feasibility and original
loss evaluation. Preserve the parent and charge every probe, derivative and fit.

This is **conditional, not Sunday-ready**: no measured full-Jacobian cost or
validated derivative implementation currently supports committing full arms.
A small fixed-shape active set with VJPs is a plausible legal implementation
after logging; it needs a derivative/cost smoke, including compilation, before
a launch decision. No full Jacobian or assumed cheap autodiff should enter the
schedule merely because the API exposes aux. The earlier related proposal in
[September 23 physics review](2026-09-23-flight-physics.md) is not execution proof.

Its falsifiable hypothesis is that penalty-based motion wastes useful progress
crossing power boundaries, while source-only H lacks useful coupled directions.
The alternative is that basin discovery dominates and derivatives buy nothing.
Measure actual/predicted margins, acceptance, physical displacement, derivative
time and descendant archive gains. Poor model calibration or excessive cost
stops implementation advancement; full-budget paired loss decides performance.

## Official contract check

The official [benchmark overview](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench_overview.md)
and [submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md)
were reopened on September 27. The competition uses size 3; the public corpus's
4x4 entries do not impose a size-4 competition requirement. Public-context
initialization, pretrained assets, public setters and Objective warmups are
allowed before logging. Instance scoring, raw-callable getters and custom
evaluation compilation belong after logging. Manual results must preserve real
feasible evaluations within the clock. Private simulator access and topology
mutation remain prohibited. Historical choices limiting us to Adam, donor jitter
or no context-dependent initialization are not competition requirements.

Read-only local source inspection used
`.venv/lib/python3.12/site-packages/dfbench/problems/{base_problem.py,uifo/uifo_problem.py}`;
submission implementations must use only the supplied public Objective surface.
The evidence remains public A100 development data, not hidden Round 3 or measured
H100 transfer. No run or submission is authorized by this review itself.
