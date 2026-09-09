# Physics PhD perspective: what is physically equivalent, and what actually improves search?

September 7, 2026. Independent derivation and reproducibility review. Canonical
checkout was read only; no Objective calls, cloud access, installations or campaign
changes. Conclusions below distinguish raw observations, source facts and hypotheses.

## Main judgment and evidence boundary

Retain the native rank-4 recipe as the development reference while EXP095–097
resolve. The most useful new physics question concerns the optimizer's response
to a parameterization and state intervention, not another optimizer brand.
Do not mistake a physically exact symmetry or mathematically cleaner update for
an improvement in four-hour feasible loss.

Read in canonical order: AGENTS, STATUS, submission/scoring, submission manifest,
PAPER, experiment catalog, then round2 and the six September 7 companion notes.
The catalog/PAPER have different cutoffs; STATUS is current operational authority.
At its 21:06 CEST entry, 377–380 are completed development wins for rank4; 381
has only the rank4 arm validated, 382 is incomplete, and EXP096/097 are queued.
This is a local recorded snapshot, not a scheduler observation. Submission remains
48, source SHA256 `97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`.
Preserve September 9 18:00 CEST candidate freeze, 40 science GPU-hours for five
untouched confirmation pairs and 8 GPU-hours for transfer/repeat. [A]

## Retrospective corrections before opening a new literature branch

| Finding | Evidence and implication |
|---|---|
| A verified gauge already failed as an optimizer intervention | EXP030B canonicalized only squeezer angles by 180 degrees, retained matched checkpoint identities, and passed physical invariants on 32/33/34. It won 1/3, with mean candidate-minus-control `+0.1221630269`. Do not re-propose the same recentering as new physics. [B] |
| Global/local search success is a recipe result | Rank4 combines topology/donor screening, 16 slots, `(0.9,0.99)` moments, decay, selection and donor replacement. Short parallelism or random-start failures do not isolate these ingredients. [A,C] |
| A current-point moment reset is not a basin jump | It changes the future vector field but leaves the instantaneous design unchanged; a donor replacement changes the design. EXP080 found rescue ordering under both reset and retained moments on two selected development topologies. This does not make resets universally beneficial. [A] |
| Smooth geometry is not enough | EXP032's stable low-rank preconditioner had median direction cosine `0.996727` to Adam and failed its mechanism gate. A learned representation must change useful search directions, not merely have a well-conditioned internal matrix. [D] |
| A surrogate penalty can improve itself and lose the task | EXP031's fixed penalty homotopy won 1/3 and worsened mean loss by `+0.285003195`; EXP082's curvature relay later lost all three full-budget pairs. These reject those recipes; neither grants a universal prohibition on constraints or curvature. [A,D] |

The strongest disagreement with the previous block is an omission: its phase
symmetry discussion did not integrate EXP030B. A symmetry-aware **screen distance**
would be a different intervention because it changes which starts get budget;
canonicalizing a running point was already tested. That distinction must appear
in any renewed preregistration.

## Derivation audit

**Loss sign and meaning.** Installed public evaluator code computes

`L(theta) = mean_f log10(S_theta(f)/S_reference(f)) + sum_j p_j(theta)`.

At an exactly feasible point, the default penalties vanish. Zero means equal
geometric-mean sensitivity ratio to the reference; negative loss is allowed.
For a feasible difference `delta`, the ratio of geometric-mean sensitivities is
`10**delta`; it is not the ratio of arithmetic-mean sensitivities. The competition
still averages the **losses** over ten topologies. Do not replace that scoring
rule by averaging exponentiated losses or declaring zero an optimum. [E]

**Coupled constraints.** Let `r_j = P_j/Pmax_j`. The default squashed violation is
`p_j=0` for `r_j<=1`, otherwise `p_j=1-1/r_j`, so
`dp_j/dP_j=Pmax_j/P_j**2` on the violated side. This derivative becomes weak far
outside feasibility and has a kink at the threshold. A small penalty gradient is
not a feasibility certificate. The aux boolean independently checks every raw
group power against its threshold, without a learned margin or tolerance. Bounds
alone cannot enforce these powers because interference couples coordinates. [E]

**Box map.** For `x=l+r*sigmoid(z)`, write diagonal `J_i=r_i*s_i*(1-s_i)`.
Then `grad_z L=J grad_x L` and, where the objective is twice differentiable,

`H_z = J H_x J + diag(r*s*(1-s)*(1-2*s)*grad_x L)`.

Thus plain gradient descent induces `delta_x ≈ -eta J**2 grad_x L`, but Adam
does not obey that update. With locally constant Jacobian/history and negligible
epsilon, its moment normalization approximately cancels one gradient scale,
leaving one factor of `J` in physical displacement. Changing `J` along a path,
global norm clipping and epsilon destroy an exact cancellation claim.
At normalized position `s=1e-6`, `J/r≈1e-6`, versus `0.25` at the midpoint.
Small logit gradients can reflect saturation **or** a legitimate constrained
boundary optimum. They establish neither stationarity nor a bad basin. Never
divide blindly by `J`, and do not cite the docs' “nonzero everywhere” wording as
a floating-point guarantee. [E,F; derivatives are this review's calculation]

**Moment age is separate from wall-clock age.** Native code zeros all moments at
default selection; donor kicks zero overwritten slots. It retains global `step`
for Adam bias correction. Compare with zeroing the same moments and resetting
their own correction age. Conditional on identical subsequent gradient inputs,
large old step and negligible epsilon, their update-magnitude ratio after `k`
new updates is

`R(k) = (1-0.9**k)/sqrt(1-0.99**k)`.

Direct scalar evaluation gives `R(1)=1`, `R(10)=2.106327`, maximum
`R(13)=2.131078`, and `R(100)=1.255900`. This verifies and sharpens the previous
block's derivation. It is a conditional algebraic ratio, not a measured ratio of
diverged trajectories or evidence that the extra displacement helps. Selection
can perturb surviving chains through this transient even when their positions
were preserved. A full “reset” label hides this mechanism. [C,F]

LR uses elapsed budget while these transients last optimizer steps. A100/H100
throughput can therefore change their duration in seconds even with identical
scheduled event fractions. Transfer must retain both clocks. [C]

## Substantive primary-paper checks

| Paper and sections actually read | Transferable mechanism and limiting assumption |
|---|---|
| [Kingma & Ba, Adam, ICLR 2015](https://arxiv.org/pdf/1412.6980), Algorithm 1, §§2–4 | Bias correction assumes moments initialized at the counter's origin. This supports the calculation above. Its original online-convex regret discussion is not a guarantee for our clipped, nonconvex, finite-horizon feasible-best search. |
| [Reddi et al., On the Convergence of Adam and Beyond, ICLR 2018](https://arxiv.org/html/1904.09237v1), §3 Theorems 1–3, §4 Algorithm 2 | Explicit convex counterexamples invalidate a blanket Adam-convergence claim. AMSGrad preserves a maximum second-moment statistic. This establishes a failure mechanism, not superiority on our fixed optical task; permanent memory could also retain an obsolete scale after donor moves. |
| [Tran & Taye, rAdam, 2025 manuscript](https://optimization-online.org/wp-content/uploads/2025/08/rAdam_ThiThoiTran.pdf), §3 Algorithm 3, §4 Tables 2–3 | Stagnation triggers an LHS position restart; the printed algorithm does not reset moments/counter at that line. Its 38 analytic problems and 100 repeats use evaluation-based targets and 1000 iterations, not our wall-clock score. LHS stratifies marginals; generic LHS does not itself maximize pairwise distance, despite the prose. State semantics and exact sampling implementation need inspection before reproducing it. It does not rescue our rejected restart recipes. |
| [Freinberger et al., Shape Optimization Using a Neural Implicit Geometry Representation, 2026 accepted manuscript](https://repositum.tuwien.at/handle/20.500.12708/230445), §§2.1.2–2.2,3.1 | A fixed decoder plus locally interpolated latent controls changes admissible geometry. Forward PDE, objective/constraint evaluation and MMA remain in the loop. Local dimension 32 is multiplied by the control lattice; this is not necessarily a 32-dimensional optimization. Primitive SDF labels are analytic; optical coupled-power labels are not. |
| [Dai et al., Neuroshaper, 2025](https://arxiv.org/html/2505.17499v1), §§2.1–2.2,4.1–4.10 | Neural/hash parameters are optimized directly using simulation and constraints; this is an overparameterized representation, not a pretrained response predictor. Coordinate maps impose specified periodicity/symmetry, while feature-size/curvature/connectivity use sampled penalties and an auxiliary PDE. Their §4.10 overhead is under 2 s beside roughly 2-min FDTD. That cost regime cannot be assumed for our much faster batched evaluator. |

Freinberger's “minimum of primitive SDFs” is exact for the union's sign and zero
surface, but not generally its interior Euclidean distance. For two unit disks
centered at `(±a,0)`, the origin has primitive minimum `a-1` but true union signed
distance `-sqrt(1-a*a)`. At `a=0.5`, these are `-0.5` and `-0.866025`.
This does not invalidate zero-surface reconstruction; it limits treating implicit
field magnitude as certified clearance. The same distinction matters if “neural
constraint margin” is proposed for optics. [Own geometric counterexample]

For a fixed optical decoder `x=D_G(z)`, gradient descent has induced local metric
`delta_x≈-eta (J_D J_D.T) grad_x L`. A narrow latent dimension can remove useful
directions; an overparameterized representation can also change the metric without
compressing the problem. Separate four products: representation `D_G`, loss
surrogate, constraint predictor, and exact Objective enforcement. Only the last
supplies the competition's feasibility flag. Optimized corpus endpoints supply
biased samples near solutions, not unbiased coverage of a constraint boundary.

## Falsifiable questions and a bounded sequence

These are research designs, not new campaign authorization. EXP096 remains first;
its four-hour endpoints test decay inside rank4. EXP097 then tests forecast versus
current archive merit. Neither isolates a state reset or donor effect.

**PHD-A: zero-evaluation transition audit, before any new state ablation.**
Question: does the implemented clear-moments/keep-counter transition produce the
derived transient, and can a fork preserve the two clocks?
Use frozen rank4 source [C], topology377/379 metadata, seeds `(92101,92201)` /
`(92103,92203)`, and deterministic synthetic arrays with RNG seed `13013`.
Compare identical post-clear `m=v=0` inputs under old counter `t0=10000` versus
local age `k=1..300`; include epsilon-dominated and changing-gradient inputs.
This needs no simulator or GPU, at most 30 minutes implementation/review and a
few CPU seconds. Record exact arrays/hash, counters, updates, LR and all event
reset fields. Promote only if ordinary synthetic arithmetic agrees within dtype
tolerances and uninterrupted versus restored state transitions match. A failure
kills fork-based causal claims until repaired. Passing establishes implementation
semantics only, with no score or physical-quality conclusion.

Cross-review found that native `_save_ckpt` is not a complete causal fork:
it omits `_chain_hist` used by extrapolation and other controller fields.
Fresh-process versus same-instance restoration can also initialize state
differently. Its `cum_time` starts after screening, excluding roughly164–184s
already charged by Objective. Audit a complete event-state representation and
the actual consumed Objective budget; matching saved X/m/v or the scalar formula
does not establish source wiring or restoration fidelity. These omissions do not
invalidate the uninterrupted four-hour reference runs. [C, lines512–539,768,1018,1440]

**PHD-B: conditional development ablation of bias-correction age.**
Question: does retaining the old correction counter after clearing moments help
the native recipe at four hours? Preserve moment values, positions, donor screen,
betas, noise, selection, kicks and wall-clock LR; change only the correction age
for each slot whenever that slot's moments are cleared. Keep global step intact
for event logic. This is different from preserving survivor moments.
Use 377/379 and the exact seeds above, comparing with EXP096's frozen native
reference identities, losses `0.1757889030` / `0.4205837999` and raw hashes [G].
Two candidate arms cost 8 science A100 GPU-hours plus setup; no new data/weights.
Historical controls make this development evidence, with separate-allocation
drift retained. Require matching base, source changes restricted to age handling,
scientific runtime/evaluator and full screen inputs/selected population; the
historical first-batch hash alone does not establish the latter. If those screen
identities cannot be recovered, use fresh matched reference arms (+8 GPU-hours)
or defer; do not silently claim a causal matched comparison.

Telemetry: exact event times/step, cleared slot IDs, correction ages, LR, update
norms at 1/10/13/50 steps after clear, feasibility, signed power margins when
already available, incumbent and final full-budget traces. No unlogged Objective
calls. Measure instrumentation cost in both arms; target <1% scored overhead.
The 1h/2h curves are descriptive, including all censoring; no early quality stop.
Predeclare development promotion only if both endpoint deltas are negative and
mean delta <=-0.02, with valid finite-feasible runs. Otherwise retain native;
an invariant failure stops immediately. These are proposed pragmatic thresholds,
not confidence bounds. Fresh confirmation and an exact repeated comparison are
still required for a generalization claim.

Do not purchase PHD-B at the expense of protected confirmation or before the
queued ablations are reconciled. A theoretical transient is weaker evidence than
their completed full-horizon endpoints. A neural representation is a later,
separately budgeted branch requiring physical labels and grouped validation.

## Reproduction pointers and qualifications

- **[A]** Canonical [STATUS](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/STATUS.md), [round2.json](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/round2.json), [scoring](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/scoring.md), [manifest](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/submissions/current/manifest.json). Earlier immutable PAPER does not override this snapshot.
- **[B]** [EXP030B raw gate](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/exp030b_squeezer_angle_gauge/results/seeds32_34_tail1200/gate_report.json), SHA256 `6081db1951b52c1757a61dae79f4ccaabcf755a41b024c856695ffe19f4e934e`; candidate rows `seed32/33/34/tail-squeezer-angle-gauge-recenter.json`. Candidate SHA256 respectively `b7b654023a00aca1bc433c2f4d84f371a59ea0941580dfaf7b0c16679e24059b`, `d0406aaedecfecb170c929fd7d210989b8f42ab730b20e106d9d173bb47629c9`, `dfaef5832bbf22bd4dc5802393b2723be18b56b22c540eec61580611f7735770`. Raw checkpoint hashes matched EXP028 `results/seeds32_34_prefix300_tail1200/seed{32,33,34}/tail-midpoint-moment-reset-adam-0.2.json`; values were independently compared. Raw physical loss delta maximum `6.661338147750939e-15`, power deltas zero; these are historical-runtime observations.
- **[C]** [rank4_compatible.py](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/exp092/reference/rank4_compatible.py:1052), moments/bias correction 1052–1061, decay 1097–1105, selection 1168–1244, baked arguments 1494. SHA256 `54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3` matched its member in topology380's frozen `source.tar.gz`, source fingerprint `62cc3d0dddd16e65966e3bc257546e6c7f95d742df0fec953acccb128e3bc437`.
- **[D]** Historical journals: [EXP031](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/journal/2026-08-15-exp031-penalty-homotopy-retrospective.md), [EXP032](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/journal/2026-08-15-exp032-lowrank-diagnostic-retrospective.md). Their summaries are scoped retrospective context; this review did not revalidate all constituent raw rows. No top-level `.journal` or `.learnings` existed during inspection.
- **[E]** Installed public [base_problem.py](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/dfbench/problems/base_problem.py:154), penalty 26–32, feasibility 183–200, loss 240–245; SHA256 `e7768eb3afd061b2684dbdb761e4211c9a9709852a54b45fff17d21a851ee95d`. [uifo_problem.py](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/dfbench/problems/uifo/uifo_problem.py:377), bounds/ties 377–405 and evaluator 435–494; SHA256 `a6e3e95275987799761831a64a2c7b0aa793656d741df4d5d5e78b64c13f7d08`. Local source inspection is not an assertion of active-allocation binary equality.
- **[F]** [Objective map contract](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/dfbench/Objective-API-Reference.md:56); [previous meta-state derivation](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/research/2026-09-07-meta-control.md). Scalar calculations here used Python `math`, with no Objective evaluation.
- **[G]** [EXP096 comparator manifest](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/exp096/reference-comparators.json): native377 raw `849de3448e71f3b4ba00e598c62369f0d221bec2ebbb17617550551ddac30bbe`, source `66ff64798cde7684125b0c526aa29c8e3c0399ec608cf02f7ba642ca0faf0f90`; native379 raw `75a0c7874f5d483ee0184c6e6eb1c6ce249b0ea4fb423c2aade288a7c85ceb08`, source `62cc3d0dddd16e65966e3bc257546e6c7f95d742df0fec953acccb128e3bc437`. Parent review independently revalidated the complete raw rows against own-source validators.
