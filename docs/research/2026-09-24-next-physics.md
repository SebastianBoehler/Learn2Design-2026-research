# Physics review: donor routing, search diversity and conditional controls

September 24, 2026, Berlin. Local research only: no Objective scoring, cloud
inspection, source mutation or launch. Current STATUS, submission/scoring
contracts, manifest, research guide, challenge README and full retention receipt
were read. Primary evidence below is retained source-bound NPZ arrays, not a
physical story inferred from plots. The installed physics/API inspection and
Danilishin full-text reading from September23 remain applicable; no new simulator
execution was used to manufacture diagnostics.

## Main conclusion

**Refine fixed-proposal handoff diversity first.** The fresh426 failure admitted
all sixteen refinement starts from one proposal island, whereas the425 win
retained three islands. However, the strong423 fixed win also selected16/16
from island0, as did424: concentration is not sufficient to explain failure.
Both fresh cases discarded all original screening starts. Admission breadth is
a specific inexpensive hypothesis to test, not an established causal diagnosis.

**The tested COUPLING policy was not a gentle resonance-broadening experiment.**
It projected more than83% of donor reflectivities onto nearly saturated internal
logistic coordinates, erased their original extreme-routing values, and initially
moved those coordinates by about3e-10 per optimizer wave. The resulting loss is
real evidence against that complete policy; it does not isolate or reject all
optical continuation methods. I recommend no unchanged COUPLING rerun.

## Evidence identity and limitations

Source-bound files are under
`run_data/full-retention-20260924/flight-search/arms/`:
COUPLING1/4/13/16 correspond to423/424/425/426; fixed7/10 correspond to425/426.
Reviewed `result.json`, initial/selected/handoff/proposal arrays, COUPLING
initial/final snapshots, and every COUPLING evaluation shard for these four cases.
The read-only extraction is retained in
`run_data/physics-review-20260924/summarize_coupling.py` and `summary.json`.
It streams actual stored coordinates/gradients; it never reevaluates an instance.
Raw source identity is
`e504ed0a68daee2c5b399a361634ba9785e8e724ec28bde913d9a3d4ba95b24d`.

All29 newly retained arms pass local source/clock/curve/endpoint/array checks.
Strict transition replay is platform-sensitive:11 pass locally,18 differ;
flight candidate replay passed on Galvani. These distinctions remain unchanged.
Fixed refinement coordinates were not recorded. Consequently its final loss
cannot be attributed to a particular selected start, power constraint or mode.
Incumbent curves and complete candidate gradients do not expose frequency-resolved
noise or the optical field operator. No active-constraint diagnosis is claimed.

### Fresh full-budget comparison

| Method | 425 | 426 | Mean |
|---|---:|---:|---:|
| Submission213 | .000662 | .282620 | .141641 |
| Native | .185342 | .159484 | .172413 |
| Fixed proposals | -.032796 | .404380 | .185792 |
| COUPLING | .276289 | .414730 | .345510 |
| JOINT | .354012 | .390410 | .372211 |
| DE | .428494 | .421481 | .424988 |

Submission213 wins the fresh mean; native wins426. Fixed's425 gain is genuine
and its426 harm is equally genuine. These are two topologies with one optimizer
seed each on A100, not uncertainty-resolved hidden-topology/H100 evidence.
All four cases423–426 are development data after this analysis.

### Fixed proposals: a measured loss of lineage diversity

| Raw diagnostic | 425 | 426 |
|---|---:|---:|
| Fixed proposal evaluations | 8,192 | 8,192 |
| Proposal-stage seconds | 886.32 | 904.55 |
| Feasible proposal fraction | 91.54% | 67.70% |
| Best original-screen feasible loss | 4.293562 | 2.752207 |
| Best proposal feasible loss | 3.989347 | 2.264864 |
| Original-screen entries in1024 handoff pool | 24 | 5 |
| Original-screen entries in16 starts | 0 | 0 |
| Selected starts per proposal island0/1/2/3 | 6/0/1/9 | 16/0/0/0 |

Membership was checked by exact coordinate bytes, not nearest-neighbor guesses.
I also checked retained fixed423/424 proposals: both select16/16 from island0.
The large423 win is direct counterevidence to any claim that island concentration
alone causes poor performance. Conditional loss of a useful alternative remains
possible, but only matched continuations can establish it.
Each island samples fixed Gaussian perturbations around its own original donor
center, with logit sigma .4. The raw proposal screen improves the instantaneous
best on both cases; that improvement does not predict the final ordering.

**Physical interpretation:** neighboring perturbations of one donor retain much
of its optical routing and resonance family. Selecting all chains around one
center may miss a different useful arrangement of coupling, phase and noise
quadrature. **Competing explanations:** island0 might genuinely have the best
continuations, and the observed harm might instead arise from the displaced
15-minute refinement budget, optimizer memory/numerics or low-probability
trajectory events. Without continued alternatives we cannot distinguish them.

### COUPLING: a concrete coordinate bottleneck

| Raw diagnostic | 423 | 424 | 425 | 426 |
|---|---:|---:|---:|---:|
| Reflectivity coordinates | 55 | 50 | 52 | 54 |
| Initial donor coordinates clipped | 83.18% | 87.75% | 83.05% | 84.38% |
| Median first-wave movement, clipped | 3.71e-10 | 3.36e-10 | 3.08e-10 | 2.92e-10 |
| Median first-wave movement, unclipped | .02089 | .01912 | .02225 | .02181 |
| Best evaluated design: R<.001 or R>.999 | 24/55 | 20/50 | 26/52 | 24/54 |

Movements and thresholds use normalized physical reflectivity, not internal
logits. The initial mapping used `R=.1+.8 sigmoid(y)` and inverse clipping at
relative interior1e-8. Most donor R values outside[.1,.9] therefore became
`|y|≈18.42`. The median derivative `d(native_logit)/dy` was8.89e-8 in every case.
Small derivatives alone would be inconclusive because Adam rescales gradients;
the measured physical displacement confirms the immediate mobility restriction.
It does not establish that those coordinates stayed frozen throughout two hours.

The best feasible *candidate-stage* losses within each successive hour were:
423:2.339566/1.375526/.191182/.162523;
424:1.822578/1.222978/.228876/.183139;
425:2.120321/.899835/.360198/.276289;
426:2.086732/1.395211/.426899/.414730.
These exclude initial-screen incumbents and must not be mislabeled full-run
best-so-far curves. The sharp third-hour improvements follow removal of the
reflectivity restriction at7200seconds, but shared timing is not causal proof.

Extreme reflectivity can route light or decouple an unwanted path as well as
raise cavity finesse. Pushing every value toward the middle can therefore
increase leakage, redistribute powers and disrupt destructive interference.
A general UIFO graph cannot be reduced to a single high-finesse cavity argument.
Final extremes do not prove literal component removal; fixed optical losses and
all simulator components remain present. This changes my September23 emphasis:
physical routing preservation deserves higher priority than universal smoothing.

## Proposal1: fixed proposals with a stratified continuation portfolio

**Complete four-hour policy, STRATA.** Preserve the exact original1024 screen,
four fixed centers,8192 Gaussian proposals and source/native main optimizer.
Choose16 unique refinement starts as follows: four selected by the original
native screen selection from the original1024; two from each proposal island
using the existing feasibility/merit ordering and within-island diversity rule;
then four globally best remaining proposals under the same selection rule.
Deduplicate by exact coordinates. All four islands have8192/4 actual proposals;
if a lineage has no finite candidate, record its empty status and use a unique
finite original-screen candidate explicitly as the registered admission rule.
No preclock scoring, extra proposal rounds, early culling or new restarts.
Run the selected16 through the remaining budget until14400scored seconds.
Store lineage tags, all admitted starts, evaluated coordinates, gradients and
matching optimizer state so the final winning lineage becomes observable.

**Mechanism/cost.** This modifies admission, not proposal acquisition. Additional
cost is small sorting/bookkeeping with the same8192 calls. It spends some local
refinement capacity on starts with worse raw loss to protect other optical basins.
It is not guaranteed to preserve native performance: four native starts with
less refinement time are not the full native policy.

**Decisive experiment.** Compare STRATA with exact fixed/U, submission213 and
native at four hours on423–426 with two independent optimizer seeds each.
Retain per-lineage continuation curves; each seed's source/runtime/base must match.
If promising, isolate the two changes: island quotas without original-screen
slots versus original-screen slots without island quotas. The important signature
is a winning or competitive protected lineage that raw pooling would have removed,
not merely a higher diversity score. If all protected lineages lose and the
endpoint gain disappears on repeats, the hypothesized lost-basin mechanism is
unsupported. Keep the two ablations out of the discovery mean.

**Decision gate (proposed).** Advance only for full-budget mean improvement of
at least .01 against submission213, worst topology-mean harm at most .03, and
no loss of feasible-run coverage. Report U and native deltas separately. Then
freeze the policy before a minimum six untouched topology groups, with two seeds
per group; disclose exact/lineage exclusion versus uncertified graph equivalence.
These numbers are prospective engineering gates, not statistical significance.
A two-case win or any short prefix is insufficient for replacement.

## Proposal2: conditional power and squeezing refinement

**New mechanism.** Coherent routing may already be adequate, while source drive
and injected-noise quadrature are poorly matched. Source power alters both signal
strength and optomechanical back-action; squeezing rotates/shapes noise covariance.
This is a genuine physical block decomposition. Raw current data do not identify
it as the limiting mechanism, so it is a distinct hypothesis rather than an
explanation of every failed run.

**Complete four-hour policy, DRIVE.** Begin with STRATA's16 starts. Keep eight
chains on exactly the common local optimizer. On the other eight, at scored
900/1800/3600/7200seconds, perform conditional profiling in round-robin pairs,
retaining each current point as a candidate. First evaluate common source-power
multipliers{.5,.75,1,1.25,1.5}, rejecting proposed multipliers outside any documented
bound; scale physical powers, not arbitrary logits. Only optimizable laser-power
roles are affected, never fixed local oscillators or independent laser phases.
Next, sweep one actual squeezer at a time over12 angles on a legal180-degree
interval and three dB levels{0,5,10} intersected with its bounds; include current
values and endpoints. Rotate the selected squeezer across scheduled episodes.
Choose only actually evaluated feasible improvements, otherwise retain the parent.
Reset optimizer moments/ages only for changed coordinates on acceptance. Stop
starting profiles once their cumulative charged time reaches10% of the four-hour
budget or after7200seconds; continue all chains to14400seconds.

**Costs and legality.** Approximately5+36 value evaluations per chain/episode,
plus current/endpoints; actual role counts determine the total. Public aux provides
real feasibility, sensitivity loss and grouped powers. It provides no noise
spectrum or transfer matrix. The source-power scan makes no monotonicity claim:
fixed carrier sources and interference can invalidate simple common-scale laws.
Squeezer-only probes should leave carrier powers invariant within measured
numerical error; this is a useful mechanics check, not a free simulator shortcut.

**Ablation/gate.** Compare to the same STRATA implementation with profile budget
spent on ordinary refinement. If positive, split power-only, squeezing-only and
joint profiles at equal time to determine interaction. A useful signature is
repeatable feasible scalar improvement after profiling that survives equal-time
continuation; a large immediate gain followed by worse four-hour endpoints is
not success. Apply the same full-budget gate and held-out procedure as STRATA.
No learned allocator yet: first obtain paired action/continuation labels, split
by topology, and only then learn episode value rather than instantaneous gain.

## Proposal3: a clean test of compression, not another clipped COUPLING run

**Exact correction hypothesis.** Replace the initial projection with smooth
affine compression `R' = a+(1-2a)R_donor`, represented initially by the original
finite donor logit y. This preserves donor ordering and relative internal logits;
it does not project83–88% of coordinates onto the same two artificial values.
Use a=.10 until1800seconds and open it at the identical300second boundaries to
zero at7200seconds, preserving physical points and resetting only reflectivity
moments/ages at widening. All other behavior and sixteen starts match COUPLING;
retain real feasible results and continue to14400seconds. No new scoring stages.

**Necessary caution.** Affine compression avoids the additional projection
saturation, but donor logits themselves can already be extreme. It also still
changes routing and spends half the budget in restricted bounds. It is not a
promised cure for gradient conditioning. Quantify initial/mid-run physical
movement, clipping eliminated and subsequent endpoint quality.

**Causal design.** The first contrast is affine versus projected initialization
under identical continuation. A second unrestricted policy with the same timed
reflectivity-memory resets separates continuation from reset age. Require full
four-hour results on the already-failed425/426 as well as423/424; do not select
only423 because it previously improved. Use the shared gates before untouched
cases. This is lower priority than STRATA: it diagnoses a now-observed defect in
the original research premise, while its fresh endpoint upside remains unknown.

## Primary papers and what remains unresolved

The [Danilishin–Khalili2012 full text](https://link.springer.com/article/10.12942/lrr-2012-5)
was read in the prior pass at sections3.2.3,6.1.2,6.3.1–2,6.3.4 and the
power/rigidity/bandwidth equations. It supports the physical coupling arguments,
not an optimizer performance prediction. Licensed text remains ignored locally.
Two precise primary-paper requests were sent to the coordinator:

- Buonanno & Chen, *Scaling law in signal recycled laser-interferometer
  gravitational-wave detectors*, PRD67,062002,
  [DOI10.1103/PhysRevD.67.062002](https://doi.org/10.1103/PhysRevD.67.062002).
  Read assumptions behind effective bandwidth/detuning/power coordinates; decide
  whether any topology-local transfer is justified without assuming a whole UIFO
  is a Fabry–Pérot–Michelson interferometer.
- Kimble et al., *Conversion of conventional gravitational-wave interferometers
  into quantum nondemolition interferometers by modifying their input and/or
  output optics*, PRD65,022002,
  [DOI10.1103/PhysRevD.65.022002](https://doi.org/10.1103/PhysRevD.65.022002).
  Read squeezed-input/output angle and loss assumptions; determine which physical
  block interactions DRIVE should test with exact scalar feedback.

At initial drafting, these two full texts had not been read; the addendum below
resolves that gap. They refine
physical block choices, but neither is necessary to act on the observed island
collapse and coordinate projection. Current evidence favors a controlled breadth
experiment, not a claim that detector physics or Adam has reached its ceiling.

## Addendum: both requested primary full texts accessed

September24 follow-up. Open arXiv PDFs were accessible without authentication:
[Buonanno–Chen gr-qc/0208048v1](https://arxiv.org/pdf/gr-qc/0208048),23pages;
[Kimble et al. gr-qc/0008026v2](https://arxiv.org/pdf/gr-qc/0008026),33pages.
These are manuscript versions, not verified publisher versions. Read substantive
full-text sections: Buonanno–Chen II.A–C (equations5,11–14), V's approximation
comparison and VI; Kimble IV.B–C (equations46–58), V's filtering construction,
and VI's loss analysis (equations114–123). Appendices were not exhaustively read.

**Buonanno–Chen.** Their symmetric signal-recycled interferometer admits joint
changes of reflectivity, detuning and transmission that preserve its effective
complex resonance and circulating power. Thus large component-coordinate motion
can preserve response: Euclidean donor distance need not measure physical
novelty. The reduction assumes a short recycling cavity, symmetric arms,
neglected optical loss and specified mechanical approximations. Narrowband
examples expose errors in leading-order formulas (sectionV, figures10–11).
**UIFO inference:** test coordinated local reflectivity/tuning/power proposals,
not independent universal “finesse” changes. No theorem licenses reducing every
UIFO to three parameters. Its scalar/aux interface does not reveal resonance
poles, and preserving sensitivity would not certify grouped-power feasibility.
Any motif-based proposal needs exact timed Objective verification.
[Primary source](https://arxiv.org/pdf/gr-qc/0208048).

**Kimble et al.** Equation46 couples squeezing strength and angle to
frequency-dependent optomechanical coupling; equation47's optimum is a varying
angle, not a universally optimal constant. Fixed-angle squeezing can improve one
band while harming others (equation52). Equations117–120 show loss-dependent
terms that grow with power after ideal back-action cancellation is spoiled;
not every power-growing term is radiation pressure. **UIFO inference:** DRIVE
should compare joint versus separate power/angle/dB profiles against the actual
broadband score; “maximum power and10dB” is not justified. Their frequency-dependent
readout requires filter optics, not merely another scalar angle. We cannot add
those components to a supplied topology or assume arbitrary homodyne control.
These mechanisms motivate the experiment; they neither diagnose our retained
runs' noise source nor establish a four-hour optimizer gain.
[Primary source](https://arxiv.org/pdf/gr-qc/0008026).
