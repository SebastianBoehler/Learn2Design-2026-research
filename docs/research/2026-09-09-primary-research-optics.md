# Fresh primary-source research: representations, surrogates and proposals

September9,2026. Independent reading within the parent task's measured research
block beginning16:01:28UTC/18:01:28CEST. This subtask's first search/read timestamp
was16:02:00UTC; source-method inspection ran through16:04:32UTC. These timestamps
describe this parallel contribution, not a claim of ten independent minutes.
Applied the primary-source research skill as the parent's delegated reader.

The new sources below change what is worth measuring, but none establishes a
deadline-ready replacement. The cheapest useful deduction is to test whether a
predictor can select useful *search proposals*, rather than merely reconstruct
saved optima or lower average prediction error. An output-space relaxation is
an interesting separate mechanism, with a substantial public-interface gap here.

## Three papers actually inspected

### PearSAN: correlation-aware latent optimization

[Bezick et al., published February18,2026](https://advanced.onlinelibrary.wiley.com/doi/10.1002/adom.202500249);
[inspected full preprint v2, §§2.2–2.6,3.1–3.2,Table1](https://arxiv.org/html/2412.19284v2).
Read16:02:22–16:02:57UTC, with detailed method/data extraction in that interval.

The method freezes a binary autoencoder trained on12,000 topology-optimized
64×64 emitter layouts. A polynomial latent surrogate learns negative Pearson
correlation with performance; an RNN sampler minimizes surrogate energy with an
annealed entropy term. Ten retraining rounds add sampled codes. During search,
performance is supplied by a pretrained VGG predictor; the100 best proposals
are subsequently checked with FDTD. Reported97.02% efficiency concerns that TPV
objective. The table's0.0033hours per100 designs is sampling/inference time,
not demonstrated all-in dataset generation, model training and exact verification.
The point of the loss is learning useful relative quality rather than enforcing
an arbitrary numerical energy scale. High correlation alone does not guarantee
correct extreme-tail ordering.

**Our inference:** this is a new, relevant reason to evaluate selection utility.
It does not repair EXP100's failed gate or make its weakly correlated optimized-
design predictor valid on random/scouted starts. We already have differentiable
exact physics and≈200-dimensional vectors, rather than a4096-pixel binary layout.
A discrete decoder and RNN are not justified without demonstrating that the donor
distribution has a useful joint structure and that its learned representation
preserves basin access. EXP056–062 specifically warn against that assumption.

### A very recent multi-family optical LLM

[Zhang et al., August26,2026 preprint, §§2.1–2.3,3](https://arxiv.org/html/2608.26417v1).
Read16:02:22–16:02:57UTC; dataset, hardware and inverse-validation details checked.

Geometry labels, parameter lists, wavelengths and responses become JSON tokens
for LoRA fine-tuning of4-bit Gemma-2-9B. The corpus has392,736 original training
examples and86,039 tests; minority duplication produces811,422 training records.
Training uses four L40S GPUs,≈44GB/GPU and137hours for the eight-family model
(≈548GPUh by multiplication), with reported≈0.2s per prediction. All eight test
families occur in training; the authors explicitly do not claim generalization
to a family absent from fine-tuning. Non-rod inverse designs are evaluated by
round-trip through their learned forward model; rods receive QNM evaluation and
selected COMSOL checks. Thus the attractive multi-family result is not wholly an
independent exact-simulator inverse-design benchmark.

**Our inference:** role-aware variable-length serialization is plausible, but
neither these labels nor the cost envelope matches ours. Tokenized numerical
prediction also does not directly furnish a smooth input Jacobian. EXP057/058
already tested richer context against simpler role priors and found no benefit;
the next representation must earn its cost on whole unseen topology groups.
A9B optical LLM is not a credible Friday08:00 path on the reserved budget.

### Optimize a physical response first, then realize it

[Muda and Teğin, April23,2026 preprint, §§2.1–2.4,3](https://arxiv.org/html/2604.21301v1).
Read16:02:22–16:02:57UTC; equations and actual evaluation setup checked.

The inexpensive stage optimizes a passive complex optical matrix with singular
values constrained to[0,1]. The expensive stage finds a freeform device matching
that matrix's transmission, while penalizing reflection and fabrication errors.
This removes classification minibatches from full-wave optimization. The study
uses Tidy3D with a2D effective-index model; MedMNIST inputs are PCA-reduced to16
dimensions and the target matrix is6×16. After20 adjoint epochs the realized
classifier reaches98.16% versus the target98.75%; comparison to150 epochs in
another study is not a controlled four-hour comparison. The inspected manuscript
does not give a complete training-plus-simulation GPU-hour budget. The cheap
matrix solves a relaxation; it is subsequently checked through realized optics.

**Our inference:** optimize in meaningful response coordinates, then pay for exact
realization, is different from choosing diverse parameter vectors. However, the
documented Learn2Design Objective does not expose its complex scattering matrix.
Recreating that path through the simulator would violate our interface boundary.
The public auxiliary outputs support a smaller response-geometry investigation,
not direct transplantation of this paper's relaxation or numerical results.

## What is fresh versus inherited

The three papers above were not found in the prior Markdown research notes during
this pass. SPROUT and Freinberger remain earlier reviewed evidence; their claims
are not counted as new research. AdjointDiffusion was opened again, including
its30,000 synthetic masks and decoder-Jacobian guidance, then identified in the
September7 electrical-engineering review and excluded from the new-paper count.
The new universal-LLM paper is a preprint, not an established unseen-topology SOTA.

Our actual label inventory has three distinct uses:

- Differometor-30k stores29,650 optimized designs,50-frequency sensitivities,
  powers and ancestry. It can support endpoint density/response modeling, but
  does not provide an unbiased initial-design distribution or unused-action tails.
  [Dataset contract](../../dataset/README.md).
- EXP099/100 used historical feasible designs, not failed/random proposals.
  EXP100's bounded scaling passed; its added physics features failed their frozen
  incremental gate. It already reported ranking and selected-decile quality;
  changing the headline metric after seeing results would not make it a pass.
  [Protocol](../../lab/surrogate_followup/preregistration.md),
  [terminal evidence](../../research_artifact/evidence/reports/exp100_scaling_physics_terminal_2026-09-08.md).
- EXP101/105 preserve full1024-candidate screens, actual losses, feasibility and
  selected16 starts. They do not label the four-hour outcome of every unselected
  candidate. Initial-point ranking therefore has a measurable cheap target and
  a separate, still-missing continuation target.
  [Retained-array contract](../../lab/public_reference/screen_audit.py).

Public `value_and_grad_aux` returns the total-loss gradient plus unpenalized
sensitivity, penalties, feasibility and powers, but not auxiliary Jacobians.
After `start_logging()`, `value_function_aux` permits a custom differentiated path
with proper logging; compilation, extra derivative work and evaluations consume
the same4h clock. Signed interior margins can use power/threshold−1; zero
violation alone is not an interior margin. A future output model must keep true
feasibility from exact evaluations authoritative.
[Current Objective API](../dfbench/Objective-API-Reference.md#aux-evaluation).

## A viable short falsification before training another generator

Proposed only; no experiment was launched by this research. The CPU gate is
credible before Friday. A newly trained generator plus broad4h confirmation is
not supported by the current evidence/timeline.

1. Freeze the existing bounded-raw EXP100 model ensemble without retraining or
   selecting a seed on exposed test outcomes. Use retained development screen
   pools383/384 as *descriptive out-of-distribution diagnostics*, excluding the
   reserved1000001–1000005 panel. Verify public role mapping, model vocabulary,
   bounds, hashes and donor/train-group exclusion before inference. Unsupported
   target schema is a failure, not a reason to silently omit coordinates.
2. On CPU, before opening screen labels for this diagnostic, freeze a scored
   screening rule: rank1024 proposals, inspect its first64. Report coverage of
   exact feasible top16, selected-best regret, feasible yield and inference time,
   against64 proposals chosen uniformly with an independently frozen RNG. Also
   report a native1024-evaluation screen, which has a larger labeling budget.
   Stop any cheap-screen claim if model64 fails to retain the exact best feasible
   proposal on either reused topology, or beats neither uniform screening result.
   This stringent gate is a proposed practical rejection rule, not a statistical
   guarantee or a replacement for EXP100's frozen decision.
3. A pass justifies a fresh two-topology measurement of model-guided64 versus
   uniform64 exact evaluations, then identical native refinement through the
   first25minutes of the **uncompressed4h schedule**. Charge inference and exact
   screening to each arm. Four25min arms cost100science minutes plus setup;
   measure target-hitting and feasibility, and persist every proposed vector.
   Success would show useful screening under equal cost, not superiority to the
   complete native recipe or4h benefit. It still needs a native full-recipe
   comparison and fresh full-horizon confirmation before submission consideration.

This diagnostic can cheaply kill an unsupported surrogate-screening assumption;
it may be less valuable tonight than the already-prepared intact-versus-scrambled
donor mechanism test. The latter first asks whether preserving joint donor
information matters at all. Neither provides authority to rerun EXP103's expired
campaign or reinterpret EXP105's failed geometry gate.
