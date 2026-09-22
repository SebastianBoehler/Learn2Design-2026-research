# Round 3 strategy reset — September 21, 2026

User priority: strongest Round 3 approach, including several days of data/model
work. This is a research design, not a frozen campaign or GPU authorization.
No new runs submitted. Live Galvani queue for gfh527 was empty around 10:00
Shanghai; the last overnight arm completed at 08:21:22. Scientific evidence
closure for that lane is still incomplete after bounded SSH transfer failures.

## Decision

Expand the architecture search while retaining controlled evaluation. The unit
of a hypothesis may be a complete search policy, not one scalar hyperparameter.
A coherent alternative can first be compared as a whole; subsequent ablations
identify its useful parts. Prefer isolated changes when answering a component
question, and small factorial designs when interactions are the question.

Our current donor-initialized population of Adam searches, with scheduled
selection, donor kicks and mixed correction clocks, is a strong reference.
Recent refinement, screening and restart variants mostly explore this family.
Repeated failures justify widening the hypothesis space; they do not prove an
upper bound for that family or establish that a neural method will outperform it.

A nonnegative ceiling is already contradicted on some cases: EXP112's preserved
candidate achieved -0.240072 on topology 394 and a two-case mean of -0.030679.
Those cases differ from the official Round 2 panel. Our official mean 0.178576
versus the winner's -0.210761 establishes performance headroom, not its cause.
The winner's private implementation is unknown. Our last hour still improved
mean loss by 0.053088, so universal early stagnation is not established either.

## Model the task from the outcome backward

For a new public-context topology, choose a sequence of proposals, exact
simulator evaluations, local updates and reallocations to minimize the best
feasible loss observed before four hours. Optimize its mean over unseen
topologies, not initial loss, surrogate fit, feasibility rate or average-chain
loss in isolation. A rare excellent feasible candidate can determine the score.

Offline learning can amortize work across permitted training topologies. Online
adaptation uses only the supplied Objective and its documented interface.
Topology context can condition a policy; changing the supplied optical graph is
not an available action. Keep target-dependent evaluations inside the logging
clock and include online model loading/adaptation/inference in the runtime audit.
Disclose offline data acquisition/training separately from online contest cost.

## Bottlenecks to distinguish before choosing a winner

1. Proposal support: useful regions may be poorly represented by donor mapping
   and local perturbations. Measure outcomes after matched local refinement,
   including the probability of improving the incumbent and discovery diversity.
2. Search allocation: fixed populations and clocks may repeatedly explore similar
   regions or abandon late-improving ones. Test continuation versus replacement
   from matched checkpoints; ordinary recorded trajectories are not causal labels.
3. Local geometry: coordinate scaling, saturating maps or optimizer geometry may
   slow movement within promising regions. Measure displacement, gradients,
   bound proximity and exact improvement per second before naming a cause.
4. Transfer: gains may overfit reused cases or depend on runtime. Audit topology
   splits, baseline repeats and A100/H100 transfer. This competes with the above
   explanations and cannot be presumed negligible.

## Three architecture hypotheses

| Family | Concrete change | First discriminating comparison | Decision evidence |
|---|---|---|---|
| Learned structured proposals | Condition a distribution of candidate parameters or donor residuals on public component roles, connectivity and available context; refine with exact gradients | Learned proposals versus mapped donors and a nonlearned structured proposal baseline, using the same local solver and total wall clock | Better downstream best-feasible distribution on topology-held-out cases, then complete four-hour gains |
| Population basin search | Persistent archive of distinct promising regions; repeated propose/refine/archive cycles across the run instead of one extra timed replacement | Full alternative policy versus native; retain simple nonlearned selection before fitting an allocator | More valuable discoveries and better full endpoints, after paying proposal and duplicate-screen costs |
| Different local geometry | Public-context component scaling or a bounded quasi-Newton/trust-region local solver | Same checkpoint/start pool, Adam versus alternative; then test interaction with the winning proposal family | Better improvement per second without losing feasibility or consuming the global-search budget |

Provisional priority: learned structured proposals with exact local refinement,
with the nonlearned population alternative as a serious competing architecture.
The local-geometry branch earns priority if telemetry shows that bottleneck.
These are hypotheses, not three ready campaigns or a prediction of top-five rank.
Physical-response similarity is only a basin proxy; it does not identify exact
basins or guarantee useful diversity.

## What meta-learning should learn

Separate three questions rather than train one opaque optimizer immediately:

- Which starting distribution yields good final designs after a given refinement
  budget? Preserve multimodality; a single mean of incompatible optima can be poor.
- Which solver/configuration works for a task or region? A simple contextual
  selector must beat a well-tuned unconditional policy on held-out topologies.
- Is another budget tranche better spent continuing, perturbing or restarting?
  Labels need matched alternatives and several horizons, not current loss alone.

The 29,650 corpus entries are optimized endpoints, not 29,650 independent
training tasks or action comparisons. Group splits by topology and parent/run
lineage; exclude validation/test topologies from retrieval and learned preparation.
Audit whether parameter roles, graph context, masks and any claimed periodicity
can be recovered from documented public metadata. Do not assume fixed array
positions mean the same thing across topologies. Older role/graph initializer
failures require a new representation or learning target, not a renamed model.

Use verified existing trajectories where they contain the needed states and
outcomes. The recorder smoke establishes instrumentation on one short case;
it does not establish a complete four-hour training dataset. Retaining missing
raw evidence and inventorying usable traces precedes a data-collection campaign.

GLENS motivates learning neighborhoods from intermediate solver iterates rather
than only final optima. Its diffusion architecture is optional here; proximity
to a stationary point is not our utility. A simpler conditional proposal model
must be a baseline before attributing benefit to diffusion.
Source: https://arxiv.org/html/2606.00366v1

SPROUT is relevant to the physical domain, but its million-label acquisitions and
CPU finite-difference comparator differ from our exact batched JAX baseline.
Use a surrogate only if its complete acquisition and online correction costs
buy better search; published speedups do not establish that locally.
Source: https://arxiv.org/html/2511.19364v1

## Hyperparameters remain part of the redesign

Do not equate small deltas with having tuned the current architecture well.
EXP096 tested fixed 0.2 against native linear 0.2-to-0.02 decay and favored decay;
it did not optimize the learning-rate surface or establish universal settings.

First audit historical coverage. A future compact design should span LR scale
and decay ratio; population size versus refinement depth; and proposal radius
versus restart/exploration allocation. Cross only factors whose interaction is
the hypothesis. For example compare both LR scales at both population sizes,
rather than infer the joint result from two isolated changes. Time-normalized
performance, not iteration count, decides. Numeric ranges require a preflight
and a separately budgeted design; this note does not authorize a full grid.

## Evaluation sequence

1. Close evidence gaps; inventory completed, failed, unrun and actually informative
   families. Audit dataset/split/trace sufficiency and reproduce public-interface
   behavior of the preserved submission and native reference.
2. Design complete alternative policies and the simplest adequate controls.
   Freeze separate training, development and untouched confirmation topology groups.
3. Run bounded mechanism/data pilots with prospective costs and clear rejection
   conditions. Prediction fit or short-horizon success alone cannot admit a model.
4. Compare a small number of complete policies at four hours on a broader matched
   development panel; use balanced repeats where noise can change the decision.
5. Ablate a promising architecture and test justified interactions, then evaluate
   the frozen selected policy on untouched topology groups and official hardware.
   Report mean paired effect, per-case spread, worst harm and uncertainty.

Use short runs to reject broken, inactive or grossly harmful ideas. Our overnight
pilot-to-endpoint reversal reinforces that close early losses cannot reliably
rank late performance. The 0.01 threshold was a practical decision threshold,
not a significance test; do not rewrite its failed historical verdict.

## Local evidence

- docs/research/2026-09-20-round2-results-review.md
- research_artifact/evidence/reports/exp112_terminal_closure_2026-09-11.md
- research_artifact/evidence/reports/exp096_terminal379_paired_decision_2026-09-08.md
- research_artifact/catalog/experiments.json (EXP056–062, 099/100, 118–123)
- run_data/stalled-chains/terminal-20260921/local-verification.json
- run_data/stalled-chains-overnight/terminal-20260921/local-verification.json
- docs/research/2026-09-21-learning-data-readiness.md (dataset metadata audit)
- dataset/README.md and lab/telemetry/smoke_protocol.md
