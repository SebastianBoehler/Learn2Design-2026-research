# Machine learning perspective: improve proposals before learning the search

Independent literature/retrospective review, September 7, 2026. Research only;
no training, Objective calls, cloud access or campaign changes. Canonical
authority files and the completed September7 research block were read before
this analysis. Root `.journal/` and `.learnings/` directories were absent;
historical material exists under `.weco/overnight_a100/journal/`. Its August15
short-horizon audit was also read: its early ranks were imperfect predictors even
of20-minute outcomes; it had no four-hour paired evidence at that date.

## Judgment and evidence ledger

The current evidence favors a **structured proposal distribution followed by
exact optimization**, with learned proposals remaining an unvalidated extension.
The immediate bottleneck for learned control is useful, reproducible action
labels. The bottleneck for a physics surrogate is coverage outside optimized
endpoints. Neither is solved by choosing a larger neural architecture.

| Evidence | Supported conclusion | Unsupported extrapolation |
|---|---|---|
| Recomputed full native rank4/control pairs377–380, mean delta−0.5700; all four favor rank4 | Whole recipe is the strongest measured development candidate | Learning, donors, sixteen chains or any single ingredient caused the improvement; hidden top-three performance |
| Frozen EXP062 gate: two wins/five, mean−0.236713, worst+3.361586 | Its static confidence-gated role initializer failed downstream despite endpoint prediction signal | Topology-conditioned proposals are universally ineffective |
| Frozen EXP065 summary: five topology groups, two rescue wins/two archive wins/tie; worst rescue harm+2.166648 | There is action heterogeneity in this experiment | Five samples train a reliable selector; its short-horizon labels describe four-hour advantage |
| EXP080 current record: selected174/176 rescue ordering survives retained/reset state | State affects magnitude; full reset is not universally required after every parameter intervention | Native rank4's different moment/counter policy has been causally tested |
| EXP095 locally incomplete; EXP096/097 queued in the inspected authority snapshot | Breadth, decay and selection questions remain open | Queued arms are evidence for a mechanism |

Provenance: [13-row recomputation](evidence-summary.json),
[row identities](evidence-rows.jsonl). I separately opened the frozen archive
members `run_data/exp062_confident_role_prior/results/gate_report.json`
(SHA256 `67a06ad508b02fbe2a7cc5aa347e3c06da4a46b2d60580d129c5770a45628bbe`)
and `run_data/exp065_role_prior_action_labels/wave_a_summary.json`
(`028cf027029300804d2693a3c683e6fd109329aa893f6cdcb5e012f934c0f336`).
Those are retained gate/summary bytes, not a fresh replay of their simulator.
The older source snapshot does not preserve exact executed EXP056–062 source.

The September7 meta-control note correctly identifies zero empirical selector
headroom among the three full methods on377–380. The extra qualification is
that **method-selection headroom and donor-selection headroom are different**:
the former can be zero while individual donors remain complementary. Current
whole-method traces cannot estimate the latter's counterfactual payoff.

## Four substantive primary-source checks

**Freinberger et al., 2026**, accepted 28-page manuscript, §§2.1.2–2.2,
§3.1.1 and Tables1–2: fixed decoder, locally interpolated latent codes, analytical
primitive SDF labels, differentiable meshing, exact CFD/adjoint objective and
constraints, then MMA. Training uses100 scenes with1.1million SDF samples each;
one million minibatch updates take about4h25min–4h27min per decoder on an RTX4090.
The32-dimensional local code gives864 optimization variables in the cube example;
it is not a32-dimensional global search. Transfer rests on reusable local surface
patches and cheap analytical labels. Our optical constraint margins lack that
analytical-label advantage; their dependencies extend through entire resonant
networks. This is a representation paper, not a feasibility predictor or learned
physical objective. [Repository manuscript](https://repositum.tuwien.at/handle/20.500.12708/230445).

**SPROUT, Ruiz-Gonzalez et al., 2025**, §§2.3–3.3 and AppendicesA–E:
patch/transformer models predict log sensitivities and optical powers; simulator
checks feed active retraining. Per fixed layout:1million initial training
designs plus100,000 test designs; five design rounds yield6.6million simulator
checks total. Table4 totals roughly6–12hours training per size/seed across listed
generations, separately from inverse-design GPU work. The baseline uses256 CPU
finite-difference Adam trajectories; our GPU autodiff removes that principal
bottleneck. Fixed detector/orientations, laser-only sources, no Faraday isolators
and infinite mirror/beamsplitter masses further restrict physical transfer.
Separate layout/size models and a flattened output head do not demonstrate
cross-topology generalization. The promising mechanism is repeated verification
of optimizer-selected surrogate errors; the paper does not establish a cheap
universal optical model. [Full manuscript](https://arxiv.org/html/2511.19364v1).

**DeepLS, Chabra et al., CVPR2020**, §§4–5/Table1: shared local decoder weights
are combined with many separately fitted codes. Its table reports about50,000
decoder parameters but312,000 representation parameters, versus DeepSDF's larger
decoder and much smaller global code. Boundary consistency is an explicit
problem; overlapping training support is their chosen compromise. Locality can
trade code count for simpler reusable primitives; it is not free dimensionality
reduction. For us, a shared component-role decoder would still need global
optical context to propose coherent coupled designs.
[Methods and experiments](https://arxiv.org/html/2003.10983).

**COMs, Trabucco et al., ICML2021**, §§3.1–4 and AppendixA: surrogate optimization
can systematically seek prediction errors. Conservative training samples points
by ascending the model itself; its later trust-region procedure tries to keep
search within the region regularized during training. The formal conservatism
claim relies on Lipschitz/NTK assumptions and is an expectation statement, not a
pointwise safety certificate. Thus conservative scoring is a possible proposal
filter, never permission to declare an optical design feasible. Excessive
conservatism can also trap proposals in the existing donor distribution.
[Primary paper](https://proceedings.mlr.press/v139/trabucco21a/trabucco21a.pdf).

## Which learned object would solve which problem?

| Object | Learned mapping | Required supervision | Physical authority |
|---|---|---|---|
| Proposal decoder | topology/roles and latent code → bounded parameters | Valid role-aligned designs or controlled design tasks | Bounds only when enforced analytically; coupled powers still evaluated |
| Objective surrogate | topology, parameters → loss/spectrum | Current-evaluator values across encountered proposals | No certification; actual Objective determines scored loss |
| Margin predictor | topology, parameters → named signed constraint margins | Both sides of each relevant boundary, including selected proposals | Can prioritize evaluations; never replaces `is_feasible` |
| Action-value predictor | full pre-action state, action, remaining time → terminal improvement | Matched continuation/action tails, with complete fork state | Archive of actual feasible evaluations determines final score |
| Learned update | gradients/history/roles → parameter update | Representative optimization episodes and matched downstream evaluation | Same exact enforcement and clock as Adam |

Our own local derivation: for parameters `x=D(z,c)` and topology context `c`,
an infinitesimal latent gradient step induces
`delta_x ≈ -eta J_D J_D^T grad_x L`. A decoder therefore acts as a
state-dependent preconditioner and, when rank-deficient, restricts reachable
directions. Good reconstruction error neither establishes useful singular values
of `J_D` nor preserves narrow good basins. If a learned decoder is used only for
starts and exact Adam then works in the original coordinates, this tangent-space
restriction does not persist during refinement. That is the smaller first test.

This also clarifies why a generic learned optimizer is not an immediate answer.
Existing Celo2 findings already refute the claim that all meta-training is costly,
but cheap training on neural-weight tasks is not optical transfer. Optical roles,
periodic angles, saturation and power penalties differ from trainable matrices.
Packing16 independent chains into a matrix does not make a matrix optimizer's
inductive bias appropriate. Preserve chain independence unless coupling is the
explicit intervention. Adam, annealing, PSO and BO remain families, not causal
explanations; shared starts, physical acceptance and equal clocks decide here.

## The corpus has a useful prior and a substantial selection bias

A new read-only [corpus audit](corpus-groups.json), produced by
[this script](audit_corpus_groups.py), binds the exact native dataset hash
`149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7`:

- 29,650 rows,12,437 distinct topology strings; four strings contribute7,805
rows,26.32% of all designs. Size3 contributes28,863 rows; size4 only787.
- 2,171 recorded parent links all resolve inside the corpus. Unioning same
topology and parent links still yields12,437 groups. That is a grouping count,
not proof of12,437 independent draws or complete ancestry.
- Saved losses/spectra use50 frequencies. Current scoring labels and physical
acceptance must be recomputed under the actual evaluator if needed.

Random row splits would reward remembering heavily repeated topology families.
Keep topology/base identity, every recorded parent family, and all optimization
seeds in one split; also audit source/run ancestry and size-stratified transfer.
Fit preprocessing only on training groups. Equal row weighting would let a few
topologies dominate, so compare equal-group weighting explicitly in later work.

Optimized endpoints have been selected for success. Dense sampling near them
does not by itself locate a constraint boundary, reveal infeasible directions,
or estimate general feasibility prevalence. A useful margin dataset must retain
proposal-generation probabilities/strata, power-channel identity, finite-value
flags and the full exact acceptance result. Failed candidates are informative
training data and must remain represented. Predicting only the worst margin
can conceal a switch in the active constraint.

## Costs and genuinely new hypotheses

With approximately90,000 native evaluations in four hours and16 chains,
there are roughly5,600 population updates, ignoring screening distinctions.
An additional10ms/update would cost56seconds;100ms costs560seconds,3.9% of the
budget. These are arithmetic scenarios, not measured model latencies. At one
decision per30seconds,50ms inference instead costs24seconds. Compilation,
features and device transfers must be added. Cheap intermittent decisions can
be affordable; their opportunity cost and label validity still matter.

**H1: historical donor quality can mis-rank transferability.** Native
`nearest_donors` ranks by topology distance plus
`0.5 * max(saved_loss,-1)`, then uses the best endpoint per donor topology.
Initialization ultimately truncates to16 donors before jitter-screening.
An excellent heavily optimized donor can displace a structurally closer one.
This is not evidence of harm: its quality prior may be precisely what helps.
Before fitting a donor network, isolate whether that quality term helps transfer.

**H2: predict proposal rejection rather than the entire spectrum.** A model
may be useful if it reduces expensive obviously poor screening evaluations while
preserving the candidates that exact refinement needs. Lower average regression
error is insufficient; measure retained-feasible recall and downstream opportunity
loss. Do not train a rejection rule from successful endpoints alone.

**H3: local optical motif priors need global consistency.** Shared role decoders
could amortize recurrent component patterns, but independent local plausibility
does not imply a compatible resonant network. Start with role-conditioned donor
residuals, compare against nearest-donor and simple linear residual baselines,
and optimize exact original coordinates afterwards. A full latent manifold is
justified only if this simpler proposal route fails for an identified reason.

## Two bounded experiment proposals, neither authorized by this note

**ML-A — optional development donor-ranking ablation, behind EXP096/097.**
Question: does saved donor quality improve initialization inside native rank4?
Change only initialization's ranking coefficient0.5→0; keep kick ranking0.5,
all defaults,16 chains,screen1024,diversity,schedule and state semantics intact.
Zero-evaluation preregistration first records donor-ID overlap; if the selected
16 donors are unchanged, stop without a GPU comparison.

Use development377 `(optimizer92101, proposal92201)` and379 `(92103,92203)`.
Frozen native references are exactly the two rows in
`run_data/exp096/reference-comparators.json`, raw hashes849de344… and75a0c787…;
full paths/source/base fingerprints are retained there. Require matching task,
evaluator/scientific runtime, bounds and source diff. Initial vectors/hashes
are intentionally different; save all donor mappings and screen vectors.
Historical allocations remain a confound, so this is development evidence only.

Cost: two14400s arms =8scienceGPUh; reserve≤2GPUh for setup/validation,
one A10040 per arm, maximum two existing authorized lanes. Four-hour best
feasible delta is primary;1h/2h are descriptive and cannot stop for futility.
Record donor score/distance/fill/source IDs, selected-screen origins, first
feasible time, exact incumbent times, evaluations/sec and all source hashes.
Advance only if both terminal deltas are negative and mean≤−0.02; otherwise
retain native ranking. Any new no-feasible result kills this variant.
This advances a candidate to confirmation; it does not promote a submission.

**ML-B — later margin-label pilot, outside Round2 reserves.** Question: can
a small topology-aware predictor preserve feasible candidate recall under the
actual proposal distribution, beyond a linear baseline? Freeze32 corpus topology
groups,16 per size, chosen by sorted SHA256(`margin-pilot-v1|topology`), excluding
all Round2 development/confirmation identities and their recorded families.
Allocate first12 per size to train and last4 to held-out test; no row reshuffling.
Remove all32 pilot topology/parent families from the proposal donor index first;
use that same filtered library for both splits, preventing exact-target donors
from making held-out proposal transfer artificially easy.
For each group, proposal seed100203 plus its sorted index generates256 designs:
64 uniform bounded,64 native donor/jitter,128 signed donor perturbations
(8donors×4directions×2signs×2 logit radii0.05/0.2). This is8,192 exact labels.

Persist grouped margins with component/side identity and exact feasibility,
including nonfinite failures; retain invalidity flags separately from finite-only
margin regression. Freeze a ridge baseline and a small
two-layer64-unit MLP on the same public role/topology features, training seeds
100201/100202. Architecture/preprocessing must be fully specified before labels
are inspected. No online optimizer is altered at this pilot stage.
Cap label generation at4GPUh inclusive of per-topology compilation, and training
at2GPUh; these are proposed caps, not measured forecasts. Pilot scalar label
throughput first; report incompleteness if caps prevent the frozen matrix.

Early signal: both sides of named limits represented and held-out margin errors
improve over ridge. Advance only if the MLP retains≥99% of exactly feasible
held-out candidates while rejecting≥20% of all candidates, with≥95% recall
in every held-out topology, with filtering cost less than half the directly
measured screening work saved. A topology with insufficient feasible examples
cannot pass a recall gate; report the result as inconclusive, not perfect recall.
Report group-level uncertainty and small-sample limits; these gates only justify
an online test. Kill filtering if recall fails, the model adds no value over ridge,
or failed/nonfinite records are not handled explicitly. No four-hour performance
conclusion is possible here. Subsequent promotion would require a new matched
five-topology four-hour-per-arm trial (40scienceGPUh) against native rank4,
holding pool generation fixed and charging all model/verification work.

## Cross-review: disagreements that change the plan

The physics-professor P2 donor-scrambling intervention preserves coordinate
marginals but destroys joint structure. A loss could show broken coupled power
feasibility rather than loss of an especially good optimized basin. Report both
initial feasibility and accepted loss. Because later native donor kicks remain,
a null four-hour effect can mean subsequent repair erased an initial advantage;
it does not reject all uses of joint donor information. Its mechanistic question
is stronger than treating geometric consistency as performance evidence.

The root Freinberger note correctly separates neural representation from a
physical margin model. Its analytical110million SDF labels are unlike110million
paid optical labels, and its fitted latent codes are not zero-shot optimized
designs. Good reconstruction and a passing margin classifier cannot settle
four-hour search benefit; exact downstream comparison remains essential.

The root evidence audit reports163–183seconds initial native screening. Even
20% proportional pruning would save only33–37seconds, before fixed costs.
My initial proposed filtering-overhead gate of1% of four hours would allow
144seconds and was therefore economically unsound. The stricter measured-savings
gate above corrects it. ML-B is a later data/transfer pilot with limited immediate
upside; it would need substantial screening reduction or better proposals to
justify its development cost. This critique does not apply to proposal quality
improvements whose value comes from a better basin rather than time saved.

## Deadline decision

Keep September9 18:00 CEST candidate freeze, protected40GPUh untouched
confirmation, conditional8GPUh transfer/repeat and packaging windows unchanged.
Do not insert ML-A merely to occupy a lane; it competes with more central
state/geometry questions after EXP096/097. ML-B and learned representations
belong after this cycle. The strongest immediate ML contribution is better
training-data design and a testable proposal mechanism, not a trained policy
claimed from sparse retrospective traces.
