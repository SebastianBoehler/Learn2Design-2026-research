# Co-Scientist-inspired experiment tournament

Date: 2026-09-03  
Status: planning note only; no experiment preregistered or authorized

## Bottom line

Co-Scientist is useful here as a **research-allocation architecture**, not as
evidence that an LLM can identify a better Learn2Design optimizer. Its strongest
transferable ideas are: generate from deliberately different mechanisms, cluster
near-duplicates, make critics consult external evidence, compare candidates
pairwise, preserve parents when creating variants, and feed recurring failures
back into the next round. The Nature paper provides component ablations for this
workflow, but not optimizer-domain validation.

Applied to the current campaign, the workflow selects three research directions:

1. a guarded archive-to-curvature relay;
2. a restart-CMA basin-discovery phase followed by the exact Adam control; and
3. a topology-disjoint corpus retriever used to create a diverse shortlist, not
   one static replacement initialization.

Before any performance comparison, an equal-evaluation repeat and trace contract
is a rank-0 prerequisite. EXP-075 and EXP-076R show that same-state variability
can reverse candidate ordering. No additional reset-timing, homogeneous
parallel-8, or NAAdam-plus-reset variant is eligible for this tournament.

The shared checkout also contains a concurrent, untracked
[`EXP-078` draft](../../../lab/experiments/exp078/preregistration.md). It proposes
a 15-point current/archive/rescue simplex diagnostic on the five old EXP-065
topologies. This note neither modifies nor treats it as a tournament entrant.
EXP-078 may generate local geometry evidence relevant to E2, but it is not M0's
equal-evaluation variability audit and does not test any of the ranked E1, B1, or
T1 interventions.

## What the primary sources do and do not support

The peer-reviewed system has a Supervisor and six specialized workers:
Generation, Reflection, Ranking, Proximity, Evolution, and Meta-review. They use
an asynchronous task queue and persistent context. Ranking uses pairwise debate
and Elo; Proximity clusters related ideas; Evolution creates new variants rather
than overwriting parents; and Meta-review propagates recurring critique to later
rounds ([Nature paper](https://doi.org/10.1038/s41586-026-10644-y),
[Supplementary Information](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-026-10644-y/MediaObjects/41586_2026_10644_MOESM1_ESM.pdf)).

The component ablations justify several process choices, with limits:

- external search materially reduced false novelty judgments on already
  published ideas, so our critic should consult the frozen experiment catalog,
  raw-evidence pointers, and source contracts rather than judge novelty from a
  proposal's wording;
- diverse generation strategies contributed across different benchmarks, so
  each candidate cluster below gets a quota;
- debate reduced positional bias relative to simple comparison;
- Evolution and Meta-review improved some proxy metrics, but several reported
  effects are small and all remain within the paper's task distribution;
- Proximity was validated through semantic similarity and quality-score
  differences; this is not direct proof that clustering improves scientific
  diversity or downstream outcomes.

The evidence boundary matters. The scaling result is improvement in the system's
own Elo proxy, not direct experimental utility. The 15-goal automated comparison
also used the tournament metric; blinded expert evaluation covered 11 mostly
biomedical goals and was explicitly subjective. All three laboratory validations
used expert selection. The authors call for broader-domain evaluation and more
objective metrics, and the full source code is not public; only pseudocode and
prompts are released. Therefore this note does not claim to reproduce
Co-Scientist or inherit its reported gains.

The [DeepMind blog](https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/)
describes exploration of thousands of directions, says most compute is used for
verification, and calls the system reliable. Those are unquantified company
claims and are not premises of the ranking below. Nor do biomedical case studies
show that this workflow discovers better high-dimensional optimizers.

## Campaign-grounded research goal

**Goal:** lower the arithmetic mean of best feasible loss across ten unseen
topologies under the four-hour scored clock, while controlling topology-specific
harm and preserving one finite feasible archive.

**Current control:** submission 48, clipped Adam at learning rate 0.2 with
archive reanchor and full moment reset at 20% and 60%. It scored `0.885837`, rank
31/43 ([current status](../../../STATUS.md),
[artifact identity](../../../submissions/current/manifest.json)).

**Evidence constraints:** topology is the generalization unit; optimizer-seed
repeats are nested diagnostics. Frozen raw JSON and fingerprints override reports.
The latest catalog rejects the tested static role prior, homogeneous parallel-8,
and short public-NAAdam families; EXP-070 produced no valid pair and therefore
does not reject restart-CMA scientifically
([experiment catalog](../../catalog/experiments.json),
[EXP-075](exp075_terminal_result_2026-09-01.md),
[EXP-076R](exp076r_terminal_result_2026-09-01.md)).

## Adapted research loop

1. **Generate:** allocate one slot to each mechanism cluster, even if one cluster
   has more fashionable variants.
2. **Proximity:** cluster by causal intervention, required information, and
   expected trajectory effect. Cosmetic hyperparameter siblings share one slot.
3. **Reflect:** try to reject each idea using current source, the catalog, failed
   gates, competition rules, and the cheapest local check.
4. **Rank:** pairwise compare expected information gain, causal isolation,
   distinctness from rejected work, local falsifiability, and implementation risk.
   This ranking predicts research value, not final loss.
5. **Evolve:** combine mechanisms only after each parent contributes a unique,
   measured benefit. Preserve every rejected parent and its reason.
6. **Meta-review:** after a gate, update proximity clusters and stop rules before
   generating another variant.
7. **Human supervision:** any Objective evaluation, cloud action, four-hour run,
   or submission change requires a separate preregistration and explicit approval.

## Proximity clusters and candidates

| Cluster | Candidate | Distinguishing causal question | Current evidence state |
|---|---|---|---|
| M — measurement | **M0 equal-evaluation repeat + trace contract** | Are candidate reversals mostly wall-clock/evaluation-count exposure or uncontrolled numerical variability? | Required substrate; current traces cannot identify the cause. |
| E — local exploitation | **E1 guarded archive-to-curvature relay** | Can a short bounded L-BFGS-B/trust phase refine the same feasible basin better than continued Adam? | EXP-040 was a weak `2/3`, `-0.593` screen; family remains open. |
| E — local exploitation | **E2 constraint-tangent sidecar** | Do small margin-aware steps near an archive improvement traverse a feasible corridor Adam misses? | Contingent on a measured corridor signature; projected whole-optimizer variants already failed. |
| B — basin discovery | **B1 restart-CMA then Adam polish** | Does a bounded BIPOP/active-CMA phase find a better basin for the proven refiner? | EXP-070 failed before a valid pair; no scientific result. |
| B — basin discovery | **B2 heterogeneous portfolio** | Do independently validated explorer and refiner roles reduce worst harm relative to identical chains? | Homogeneous parallel-8 is stopped; no component-complete portfolio exists. |
| T — topology/corpus | **T1 topology-disjoint retrieval + diversity shortlist** | Can public corpus/topology structure supply compatible, non-duplicate starts without replacing the stable exploit lane? | Static single-prior use failed; retrieval plus diversity has not been isolated. |
| T — allocation | **T2 learned role allocator** | Can documented pre-run and causal trace features allocate roles out of topology? | Five mixed action labels are insufficient; defer until at least 20 valid labels and five minority-action wins. |

M0 is not an optimizer entrant. It is the measurement gate every entrant must
pass. E2, B2, and T2 are conditional descendants, not immediate experiments.

## Tournament

### Eligibility round

- More fixed reset times lose to the existing reset branch because they do not
  test a new causal explanation.
- Homogeneous parallel-8 loses to the frozen EXP-075 stop decision.
- NAAdam plus archive resets loses to EXP-076R's two-arm harm and reversal.
- Any learned selector loses until topology-disjoint label sufficiency changes.

### Pairwise rounds

| Match | Winner | Reason |
|---|---|---|
| E1 vs E2 | **E1** | E1 has weak favorable evidence and isolates refinement; E2 depends on an unmeasured corridor signature. |
| B1 vs B2 | **B1** | B1 isolates one explorer/refiner relay; B2 combines unvalidated roles and risks decorative parallelism. |
| T1 vs T2 | **T1** | T1 has a zero-evaluation coverage/leakage audit; T2 is under-labelled and leakage-prone. |
| E1 vs T1 | **E1** | E1 asks a smaller downstream question from a common feasible state; T1's offline endpoint quality may not transfer. |
| B1 vs E2 | **B1** | B1 directly tests the frontier-gap basin explanation without requiring a prior geometry result. |
| T1 vs B2 | **T1** | T1 can be killed locally before integration; B2 cannot be interpreted until its roles pass separately. |
| E1 vs B1 | **E1** | Both are causal, but E1 has lower integration risk and a previous favorable, albeit weak, signal. |
| B1 vs T1 | **B1** | B1 more directly tests whether Round 1 missed better basins; T1 first establishes proposer eligibility. |

This produces the research-value ranking **E1 > B1 > T1 > E2 > B2 > T2**.
It is not an Elo estimate of optimizer performance.

## Adversarial review

- **M0:** fixed evaluation counts improve comparability but change the official
  equal-clock estimand. Report both; never promote on equal-evaluation results
  alone. A source/RNG audit cannot prove deterministic GPU execution.
- **E1:** the favorable EXP-040 mean could be one small-sample accident.
  Curvature compilation and line searches can consume the tail, and feasibility
  acceptance may reduce the method to expensive Adam continuation.
- **B1:** near 200 dimensions, CMA may spend too much clock before locating a
  finite feasible elite. It must not be relabelled parallel-8, and a failed
  adapter or transport run remains infrastructure evidence only.
- **T1:** Differometor-30k is topology-skewed and dominated by singleton topology
  strings. The rejected static prior warns that attractive endpoints need not
  yield better downstream trajectories. Group leakage can manufacture an offline
  win.
- **E2:** the needed signed margins or reliable corridor geometry may not be
  available without extra scored evaluations. Whole-trajectory projection and
  coordinate freezing would repeat rejected mechanisms.
- **B2:** role interaction makes attribution difficult. A portfolio is ineligible
  if a role never contributes a unique incumbent or preregistered diagnostic.
- **T2:** topology identity can leak through features, and optimizer seeds do not
  create new topology samples. A selector trained now would overfit five labels.

## Ranked top three and cheapest discriminators

### 1. E1 — guarded archive-to-curvature relay

**Falsifiable hypothesis:** on fresh topologies, a short bounded curvature relay
from the exact same finite feasible archive yields a lower tail minimum than
continued submission-48 Adam often enough to survive bounded-harm and repeat
gates.

**Cheapest local/zero-Objective check:** audit the proposed call graph and pure
optimizer state transition: only documented warmups run before `start_logging()`,
all result-producing value/gradient requests run after it, the transform remains
in bounds, the finite feasible archive cannot be overwritten, state restoration
is deterministic, and solver callbacks stop on the shared budget. Kill on any
lifecycle, accounting, or archive defect. This check establishes implementability,
not performance.

**Smallest future scientific discriminator:** common-state, equal-clock tails on
four untouched topologies with two optimizer seeds, counterbalanced order, plus
one exact repeat. Predeclare a `0/4` topology futility stop, a maximum overhead
share, minimum unique relay contribution, and the existing `+0.75` worst-harm
ceiling. A separate approved preregistration must choose the exact thresholds.

### 2. B1 — restart-CMA basin discovery then Adam polish

**Falsifiable hypothesis:** a fixed early BIPOP/active-CMA allocation discovers a
finite feasible basin whose subsequent exact Adam refinement beats spending the
same scored clock entirely on submission 48.

**Cheapest local/zero-Objective check:** deterministically replay the ask/tell,
restart, seed-separation, unit-cube mapping, batch-shape, aux parsing, and archive
selection logic using immutable recorded inputs. Prove that the 25/75-style clock
split is fixed before losses are seen and that no pre-clock result-producing API
is reachable. Kill if feasibility cannot be retained or population accounting is
ambiguous.

**Smallest future scientific discriminator:** the first four pairs of the already
specified eight-topology screen, with automatic futility at zero wins or any
identity/accounting defect. Do not infer rejection from EXP-070's transport
failure and do not relax the prior breadth gate after seeing results.

### 3. T1 — topology-disjoint retrieval with diversity admission

**Falsifiable hypothesis:** a role-compatible, topology-disjoint corpus retriever
can supply a shortlist of structurally distinct starts whose downstream Adam
outperforms an equally sized random-diverse shortlist while retaining the exact
submission-48 exploit lane.

**Cheapest local/zero-Objective check:** run grouped-by-topology and lineage-aware
offline folds over the local corpus. Before examining endpoint loss, require exact
parameter-role compatibility, no held-out topology or descendant leakage, and a
predeclared minimum number and pairwise-distance spread of eligible donors. Kill
the branch if coverage or diversity fails; an offline endpoint win still does not
authorize a downstream claim.

**Smallest future scientific discriminator:** only after the offline gate, compare
retrieved-diverse versus random-diverse starts under identical Adam refinement,
clock, population width, and preserved control lane. The held-out topology is the
unit; no result may be selected by optimizer-seed luck.

## Decision

Use Co-Scientist's process to widen and police the idea funnel, not to add an LLM
vote on top of weak experiments. Start locally with M0 and the zero-Objective E1,
B1, and T1 eligibility checks. The first performance-facing proposal should be
E1 because it is the smallest unresolved causal contrast with prior favorable
signal. B1 remains the strongest orthogonal basin-discovery question. T1 is the
best fully offline family-level falsification opportunity.

This note launched no Objective evaluation, accessed no cloud resource, changed
no submission, and did not access Codabench, W&B, or latenttrace.
