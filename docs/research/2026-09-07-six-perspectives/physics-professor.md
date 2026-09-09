# Physics professor perspective: identify the mechanism before naming the method

Research date: September 7, 2026. Independent scientific-discovery perspective;
not an impersonation or an attribution of opinions to Mario Krenn. Canonical
checkout read only; no Objective calls, cloud inspection, launch, or submission action.

## Judgment and frozen questions

**The strongest supported object is the complete native rank-4 recipe.** The
physical cause of its advantage remains unknown. A convincing discovery would
identify a transferable relationship among optical parameters or search actions,
then predict a result of deliberately breaking that relationship.

Questions frozen after the local retrospective, before the literature search:

1. Are good donor starts useful because they preserve correlated optical settings,
   or because they merely concentrate each parameter near useful marginal values?
2. Does native selection help by copying parameters, forgetting optimizer history,
   or producing a transient change in effective step size?
3. Which apparent improvements are broad feasible sensitivity improvements, and
   which are numerical, sampling, initialization, or allocation effects?

The September 7 synthesis correctly separated width from the whole recipe. My
disagreement is with treating a more geometrically natural distance as the leading
physical hypothesis solely because its units are cleaner. A unit-dependent metric
is an assumption to expose; it may still encode a useful reflectivity prior. The
deeper unanswered question is which joint physical information donors contribute.

## Local evidence and retrospective corrections

Authority recovered in the requested order: canonical `AGENTS.md`, `STATUS.md`,
submission/scoring contracts, manifest, `PAPER.md`, catalog, and `lab/round2.json`.
Root `.journal/` and `.learnings/` were absent. Historical journal material is in
`.weco/overnight_a100/journal/`, alongside per-experiment execution journals.
The tracked full retrospective is dated August 17; its operational statements and
old lifecycle interpretation are superseded by current contracts and `STATUS.md`.

| Evidence | Supported conclusion | Unjustified extension |
|---|---|---|
| Native rank-4 beats control on completed development 377–380, per current STATUS/catalog | Whole-recipe advantage on those comparisons | Hidden top-three performance; causal attribution to donors, width, or decay |
| Raw native 377/379 rehashed and feasible minima recomputed here | 0.17578890302504138 / 0.42058379994689504; both match frozen references | Bitwise reproducibility of a new allocation |
| EXP030B raw gate: physical invariants pass, 1/3 wins, mean delta +0.1221630269 | Exact squeezer gauge recentering changes trajectories but this recipe failed | Symmetry automatically improves convergence |
| EXP032 journal: corrected-direction median cosine 0.996727 | Tested low-rank correction barely changed directions and failed its geometry gate | No low-dimensional physical structure exists |
| EXP062 static role prior failed; EXP065 actions were mixed | Endpoint prediction and downstream usefulness differ | All topology information is useless |
| EXP082 loses all three complete long comparisons | Tested curvature relay fails the long-horizon task | BFGS is unsuitable for optical physics in general |
| EXP090 adaptive replacement loses both short pairs | That timing/action rule failed | Allocation has no value inside a different population recipe |

The older report's rule to finish the Adam controller before considering donors
was an allocation choice, not a scientific prerequisite. Current recipe evidence
justifies revisiting joint donor information, without reopening each failed prior.
Likewise, a flat curve alone is insufficient evidence for reallocation: we lack
the matched continuation/replacement counterfactual. The old short-horizon journal
already documented reversals; current four-hour traces reinforce that limitation.

Raw evidence inspected:

- [Frozen native comparator identities](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/exp096/reference-comparators.json)
  identify topology 377 source `66ff6479…`, raw SHA256 `849de344…`; topology 379
  source `62cc3d0d…`, raw SHA256 `75a0c787…`. Both full hashes matched here.
- Canonical `run_data/exp092/exp092-top377r-20260906-180945-66ff6479/science/raw/rank4-result.json`:
  89,912 evaluations; canonical `run_data/exp093/exp092-night379-20260906-211353-62cc3d0d/science/raw/rank4-result.json`:
  80,368 evaluations. Only finite feasible entries completed by 14,400 seconds
  entered the recomputed minima.
- Canonical `.weco/overnight_a100/exp030b_squeezer_angle_gauge/results/seeds32_34_tail1200/gate_report.json`;
  journal `2026-08-15-exp030b-squeezer-angle-gauge-retrospective.md`.
- Historical journal `2026-08-15-exp032-lowrank-diagnostic-retrospective.md` and
  `2026-08-15-short-horizon-predictivity-audit.md`; older tracked
  `research_artifact/evidence/reports/exp049_exp053_thread_retrospective.md`.

EXP095 is incomplete in the local snapshot consulted: 381 rank-4 is complete,
its control and the 382 comparison are incomplete. EXP096/097 are queued, not
results. The parent synthesis may incorporate later local evidence explicitly.

## Four primary-source readings

### SPROUT: the missing direct-domain surrogate study

Ruiz-Gonzalez et al., *Neural surrogates for designing gravitational wave
detectors*, November 2025, v1 remains the latest listed arXiv version. Read
[Sections 2.1–2.4, 3.1–3.3 and Table 2](https://arxiv.org/html/2511.19364v1).
It models UIFO sensitivity curves and component powers, then verifies optimized
proposals and retrains on them. This directly addresses optimization exploiting
surrogate error. Inputs are role-aligned graph patches; outputs separate quality
from power constraints.

The scale matters: 1M random training designs initially, another 1M per round,
10% additional test samples, 200K trajectories of 16,384 steps, and 6.6M simulator
calls across the initial set and five rounds. Inverse design uses eleven MI300A
GPU nodes; verification uses 256 CPU cores. Its baseline is CPU Finesse with
finite-difference gradients, whereas our evaluator already supplies GPU autodiff.
The reported hours are therefore not a single-H100 four-hour comparator.

Transferable inference: model separate physical outputs and correct proposals in
the regions optimization visits. Neither its speedup nor millions of synthetic
labels establish that our 29,650 optimized corpus rows suffice for power-boundary
prediction across unseen topologies. This is stronger domain motivation than a
generic neural optimizer paper, but it is a longer-term research path.

### Neuroshaper: a neural representation need not be pretrained

Dai et al., *Shaping freeform nanophotonic devices with geometric neural
parameterization*, 2025. Read [Sections 2.1–2.2 and Methods 4.1–4.7](https://arxiv.org/html/2505.17499v1).
The neural field itself is the geometry parameterization, optimized with physics
gradients; it does not require a large training corpus. A shape initializer may
instead fit an existing signed-distance field for 300 steps. Explicit coordinate
maps impose selected symmetries, while feature-size and connectivity conditions
use penalties and auxiliary computations. Method 4.7 evaluates feature penalties
with twelve samples at each of 65,536 boundary points.

Our inference: separate representation expressivity from data learning and from
constraint certification. A differentiable field can change optimization geometry
without learning any optical prior. Here topology is fixed and the design is a
physical parameter vector; adding a dense field may only add redundant variables
and overhead. Power feasibility is not guaranteed by smooth or manufacturable
geometry. This also prevents conflating Neuroshaper with the pretrained-decoder
proposal in the Freinberger paper under review by the parent.

### Theseus: discovery by controlled simplification

Krenn et al., PRX 11, 031044 (2021). Read [Results, graph-based inverse design,
Eqs. 1–3, and Fig. 2](https://arxiv.org/html/2005.06443v3).
Its graph representation makes interference amplitudes explicit. Optimization
plus edge removal produces a small explanatory structure, whose characteristic
consequences can be checked and generalized. The representation and deliberate
simplification are central; the BFGS name is not a general recipe guarantee.

Transferable scientific practice: remove one informational relationship and
predict the consequence. Removing challenge topology elements is outside our
task. Scrambling joint donor settings while preserving their marginals is an
admissible algorithmic analogue. It tests whether correlated optical information
matters without claiming that an explanatory graph has already been recovered.

### Urania: re-audit the physical evidence, not only the optimizer paragraph

Krenn, Drori and Adhikari, PRX 15, 021012 (2025). Read [Section II E, Section IV
B–D, and Appendix A2/A4/A6](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.15.021012).
Beyond the known pool/BFGS/replacement architecture, Section IV compares optical
response and noise with optomechanical effects removed. These controlled physical
changes support the explanation of signal amplification and squeezing more
directly than an improving scalar curve. Appendix A2 reports narrow-resonance
artifacts with too few frequency samples. Appendix A6 separately investigates
thermal-noise and cavity-stability tradeoffs.

Our inference: a loss jump is not proof of discovering a new physical mechanism.
Current rank-4 logs cannot identify the winning design's spectrum, power pattern,
or ancestry. The challenge evaluator remains the score authority; changing its
physics or frequencies is not a submission tactic. For later scientific analysis,
retain exact winning vectors and documented auxiliary outputs before claiming a
new optical principle. Current scalar traces support optimization findings only.

## A new derived mechanism: the implicit pulse after native moment resets

Direct source: canonical `run_data/exp092/reference/rank4_compatible.py`,
Adam lines 1058–1061 and selection lines 1229–1242. Native selection clears all
moments by default, including survivors, and retains the global step counter.
Donor kicks clear replaced positions' moments separately. At late global step,
bias corrections are effectively one. For a constant nonzero clipped coordinate
gradient, negligible epsilon, and locally fixed LR, the kth post-reset update is

`delta z_k ≈ -eta * (1-beta1^k)/sqrt(1-beta2^k) * sign(g)`.

With native betas (0.9, 0.99), the multiplier is 1 on the first step, 2.106 at
step 10, and peaks at **2.131078 at step 13**. A full counter-and-moment reset
would produce multiplier one under these assumptions. This is an exact
constant-gradient calculation, not a measured property of real trajectories.
At the earlier illustrative 0.37 updates/s per position, the peak arrives in
about 35 seconds; that conversion is not a universal throughput estimate.

Consequently “retain or reset state” also changes transient effective step size.
A future beta2=0.999 transplant would change this pulse dramatically (peak about
6.57 under the same approximation). LR, beta2 and reset semantics can interact;
adding favorable one-at-a-time deltas is unjustified. An epsilon-dominated or
oscillating coordinate need not follow this calculation.

## Two experiment specifications, not launch requests

### P1 — do survivor moment resets contribute after positions are preserved?

- **Question:** Does suppressing native selection's survivor-state reset improve
  terminal feasible loss? Intervention: only `select_keep_moments=True`; copied
  positions still clear m/v, global step remains unchanged. Keep native betas,
  LR decay, sixteen positions, selection rule/times, donor screen and kicks.
  Here survivors means every unreplaced slot, including freshness-protected weak
  slots; it does not mean only the highest-ranked elites.
- **Matched comparator:** exact native references on development 377/379;
  optimizer/proposal seeds 92101/92201 and 92103/92203. Use the comparator JSON
  above; hard-match topology, base, assets, first evaluated screen, evaluator and
  scientific runtime compatibility. Record separate allocation/instrumentation.
  This is a policy ablation, not an exact identical-trajectory causal fork.
- **Cost/horizon:** two new 14,400-second arms = 8 science GPUh, plus estimated
  0.3–1 GPUh setup/validation allowance, to be measured before authorization.
  The option adds no evaluations; host moment transfers at two selection events
  and telemetry have unmeasured wall-clock cost. Require measured overhead <1%.
- **Early/full distinction:** selection first occurs at 2h; inspect the following
  1/5/15 minutes for update pulse, feasible fraction and new incumbents. A 1h
  endpoint cannot test this question. Only full 4h loss decides recipe benefit.
- **Telemetry:** slot/current/archive IDs; actual replaced mask; m/v and update
  norms around both events; reset counter policy; clipped-gradient norm and
  alignment; exact event times; feasible best-so-far; throughput. Without matched
  tails, event-local associations do not isolate a causal pulse effect.
- **Proposed development gate:** consider further confirmation only with both
  deltas <0, mean delta <=-0.02, no invalid result, overhead <1%. Otherwise retain
  native. These are prospective practical thresholds, not confidence bounds;
  two reused topologies cannot justify promotion. Do not run before EXP096/097
  resolve or if it displaces freeze, transfer or confirmation.

### P2 — is joint donor information better than its marginal distributions?

- **Question:** Do correlations across the initial sixteen donor vectors carry
  useful information? Build native bounded starts D once, then independently
  permute its sixteen rows in every target coordinate using a separate fixed
  permutation seed 97011. Each coordinate's empirical marginal remains exactly
  unchanged. Leave the native jitter RNG, screen size/rule, kick donors and all
  downstream settings untouched. This changes only the initial donor matrix.
  This marginal invariant applies to D, not necessarily the evaluated pool:
  `_screen_once` samples donor rows with replacement, with unequal finite
  multiplicities, then adds noise. Record both donor and screen marginals.
  Permuting the entire already-jittered pool would be a different intervention.
- **Matched comparator:** native 377/379 with the same seeds as P1. Freeze original
  and scrambled D, target role ordering, source and screen-pool hashes. First
  evaluation is intentionally different; never require its equality. Historical
  first-batch hashes do not certify the full donor/screen matrix. Prefer a newly
  paired native arm when complete historical input identity cannot be established.
- **Cost/horizon:** 8 science GPUh with qualified historical references; 16 GPUh
  for fresh matched controls. Add estimated 0.3–1 GPUh setup allowance. CPU
  permutation is O(16d), 2,992 scalar entries at d=187; its actual preparation
  time must be recorded. Same number of Objective evaluations in the screen;
  later trajectories and event counts can differ.
- **Early/full distinction:** initial feasible fraction and screen-merit changes
  reveal immediate joint-structure effects. Whole-recipe best feasible loss at
  four hours tests whether subsequent refinement/kicks repair that disturbance.
- **Telemetry:** source donor IDs, parameter-key coverage, D and screen hashes,
  start-selection indices, initial feasibility/merit, descendants and replacement
  events, final incumbent. Do not label coordinate distance as basin identity.
- **Hypothesis gate:** if scrambling is worse on both full endpoints with mean
  harm >=0.02, retain the joint-prior hypothesis for a topology-disjoint follow-up;
  mixed or smaller effects kill a claimed robust benefit from this diagnostic.
  A worse scrambled arm is not a submission candidate. The useful next research
  question would be preserving physical parameter blocks, not training an opaque
  decoder immediately. This is lower priority than the current submission cycle.

## Recommendation and boundaries

Finish existing breadth/LR/selection experiments; retain the complete recipe if
none of those controlled changes earns a defensible improvement. Protect the
September 9 18:00 CEST candidate freeze, 40 GPUh untouched confirmation and
8 GPUh transfer/repeat reserve from `lab/round2.json`. No scientific necessity
requires spending them to explain every rank-4 ingredient first.

For longer-term work, the most credible new direction is a topology-conditioned
joint proposal with separately measured power predictions and exact acceptance.
Optimized endpoints are selected data, not unbiased boundary samples. BO,
annealing, particle swarms and latent search earn a place only through the same
matched feasible four-hour comparator and explicit overhead accounting; names,
simulation-count savings and physical plausibility are insufficient.
