# Mathematics and statistics: what the finite experiment can identify

September 7, 2026. Independent retrospective and primary-literature review;
canonical checkout read only, with local descriptive calculations. No Objective
calls, cloud inspection, model training or campaign changes. Source authority is
the raw JSON with its own fingerprints. The parent independently revalidated the
13 completed rows in [evidence-rows.jsonl](evidence-rows.jsonl); this perspective
audits inference from those rows, rather than claiming another raw-source audit.

## Judgment

Native rank 4 is the strongest measured development reference. Spend the next
unit of research effort on resolving its existing controlled comparisons and
protecting independent confirmation. A calibrated continuation model is a useful
later product; present logs cannot identify a policy that takes unobserved actions.
The four-hour feasible incumbent, averaged across topologies, remains the target.

Authority read: canonical AGENTS, STATUS, submission/scoring, current manifest,
PAPER, experiment catalog, round2, public-reference preregistration and September 7
synthesis/search-geometry/meta-control/target-value/telemetry notes. Root journal
folders were absent; the August 15 short-horizon journal and August 18 EXP049–053
retrospective were read in their historical locations. PAPER's cutoff and old
submission statements do not override STATUS or the current manifest.

## Evidence ledger and uncertainty

| Observation | What it supports | What it cannot establish |
|---|---|---|
| Native-minus-control deltas on 377–380: −0.206955, −0.177109, −0.253808, −1.642127 | Four consistent whole-recipe development comparisons | A causal donor, decay, population or reset effect |
| Mean −0.5699998916; median −0.2303816457 | Both summaries favor native on this panel | A population mean with calibrated uncertainty |
| Topology 380 contributes 72.02% of summed improvement; excluding it gives mean −0.2126241559 | Magnitude is concentrated, but the observed direction survives its removal | Permission to remove difficult or unfavorable future topologies |
| Topology 381 has only native completed in this snapshot | One native endpoint | A fifth paired win; EXP095 completion |
| EXP096 has two new fixed-LR arms; EXP097 three current-merit arms, with historical native references | Prospective interventions on reused development topologies | Independent confirmation or contemporary randomized paired treatment effects |
| EXP075/076R exact repeats changed signs; EXP080 state changed effect magnitude | Seed/source equality does not ensure identical trajectories; state interacts with intervention | That every later difference is numerical noise |

The relevant generalization unit is a topology group. Sixteen positions, thousands
of evaluations, and 1h/2h/3h checkpoints are repeated and interacting observations,
not extra independent topology samples. Descendants also share donor ancestry.
Optimizer-seed replication estimates additional within-topology variability;
it does not replace topology breadth. Separate topology and optimizer seeds.

For scale only: under an ideal, prespecified independent fair-sign null, four
wins have one-sided probability 1/16 = 0.0625. This is **not** a valid postselection
p-value for this campaign. With five untouched pairs, the existing requirement
of at least three wins has fair-sign probability 0.5; even five wins yields only
1/32. The full gate also checks magnitude and harm, but it was never a hypothesis
test. Do not relabel it statistical significance or a hidden top-three probability.

Even zero regressions in five independent representative draws would leave an
exact one-sided 95% upper bound of `1 - .05^(1/5) = 45.1%` on their probability.
Getting that upper bound below 5% with zero failures needs 59 such draws. These
binomial calculations illustrate limited information, not an instruction to buy
59 pairs or a model of selected development topologies. Bootstrap resampling
four observed deltas cannot invent unseen catastrophic cases. A Bayesian model
would need explicit topology, runtime, selection and tail assumptions; current
data cannot identify all of them, so a precise posterior would be prior-sensitive.

Use absolute paired loss differences as primary: loss can be negative and zero
is not an optimum, making percentage reductions unstable near zero. Means match
the official objective; medians, signs, worst harm and leave-one-out means expose
fragility rather than replacing that objective. No-feasible runs require the
organizers' baseline substitution; `+inf` describes an unattained incumbent, not
the official substituted score. Never discard failed or infeasible arms silently.

## Five substantive primary readings beyond the earlier synthesis

1. **Mussi et al., ICML 2024, rising-bandit best-arm identification.** Read §2–3,
   Theorem 6.1 and Appendix H.1 in the [full paper](https://arxiv.org/pdf/2302.07510), especially
   Assumptions 2.1–2.2 and the lower-budget obstruction. The estimators exploit
   nondecreasing, concave expected rewards; the recommendation concerns the arm
   best after the entire pull budget. This is closer than cumulative-regret
   allocation, but concavity means diminishing expected increments, not merely a
   monotone archive. Native clocks, injections and shared resource rates violate
   the simple rested-arm abstraction. Transfer the warning against premature
   elimination, not its guarantee or a claim that plateaus prove low value.

2. **Takemori et al., AISTATS 2024, model-based decreasing bandits.** Read §3–5
   and §7 in the [full paper](https://proceedings.mlr.press/v238/takemori24a/takemori24a.pdf).
   Its extrapolation uses a known inverse-power basis, unknown coefficients,
   independent sub-Gaussian residuals and model-complexity terms. This explains
   how a specified curve class can make identification cheaper, and exactly what
   assumption is purchased. Our record minima have dependent plateau/jump errors
   and policy events; fitting their shape does not validate that noise model.
   Their illustrative TuRBO curve pools 100 independent trajectories. Our five
   native topology groups do not provide comparable learning-curve replication.

3. **Xie et al., NeurIPS 2024, Pandora's Box Gittins index for BO.** Read §2–3,
   Theorems 1–2 and Appendix D.1 in the [full paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/d14c355d5e88cff437a6303d2d716252-Paper-Conference.pdf).
   Bayesian optimality applies to independent boxes with known distributions and
   a cost-penalized or expected-budget formulation. Substituting a correlated BO
   posterior is a proposed acquisition, and hard-budget experiments are empirical.
   Thus improvement-per-second is useful bookkeeping, not generally an optimal
   finite-horizon policy. Their acquisition initialization uses 200d points and
   10d local starts: at d=187 this would be 37,400 surrogate points and 1,870
   starts per proposal. These are surrogate computations, not physical calls;
   the arithmetic identifies overhead to measure, not a runtime prediction.

4. **Jin et al., 2025 revision, policy learning without uniform overlap.** Read
   §2–5, Corollary 4.4, §7.1.2 and the sequential-extension discussion in the
   [June 2025 manuscript](https://arxiv.org/html/2212.09900v4).
   Pessimistic policy learning can compete with a well-covered comparator without
   requiring every action to be well covered. It still uses known propensities;
   weakly observed optimal actions remain a limitation. The paper treats
   contextual bandits; sequential policy extension is explicitly future work.
   Our inference: deterministic native decisions give zero support to an unused
   alternative at the same full state. Pessimism, importance weighting or a
   neural model cannot recover that action's value without additional assumptions
   or intervention data. This strengthens the earlier missing-counterfactual audit.

5. **Clerico, 2024 preprint, coin-betting mean estimation.** Read §2–4, including
   the confidence-sequence construction and e-class optimality result in the
   [full manuscript](https://arxiv.org/html/2412.02640v1).
   The construction permits repeated monitoring for independent bounded draws;
   it does not turn every checkpoint into a new draw. No documented finite loss
   range permits blindly applying its bounded-mean formula to raw topology deltas.
   A prespecified binary topology win is bounded, but estimates a different
   quantity from the score mean. For the small final panel, retain the fixed
   endpoint and existing decision gate rather than adding a sequential test.

These assumptions were checked in substantive sections, not inferred from titles.
Publication-specific bounds do not authorize Learn2Design promotion.

## Finite-horizon allocation and overlooked causal failures

For a feasible incumbent q, define the value of a computation block a as
`E[q - q_final | full state, action a, remaining seconds b]`. Cost includes
proposal, compilation, synchronization and persistence, plus displaced refinement.
The distribution of final improvements matters: maximizing the chance of crossing
one selected threshold, or averaging immediate gains, can rank actions differently.
The earlier target-integral derivation supplies the correct expected-improvement
connection. Its feasibility and integrability qualifications must remain explicit.

**Monotone archive is not a concave learning curve.** Record minima are monotone
by construction even when new gains accelerate after a delayed basin transition.
The August short-horizon audit already found reversals; its then-20-minute findings
must not become a four-hour stopping rule. Later native traces offer direct long
horizons, but their five continuation groups still cannot calibrate a rich model.
The recorded continuation action includes future native selections and kicks.
It does not label uninterrupted local descent or survival of a removed lineage.

**Interference changes the experimental unit.** Replacing one slot can copy another
slot's archive, alter global selection and reset survivor moments. Slot-level
treated/untreated comparisons therefore mix direct and population effects. A
whole-recipe arm estimates total policy effect. A causal fork must copy the whole
population/controller state, not just the target vector, and preserve original
schedule time separately from each moment's age. Random streams must be isolated
by purpose so disabling one action does not shift every later random draw.

**EXP097 offers an unclaimed diagnostic.** Its first survivor choice is near 2h.
Before that event, differences cannot be credited to which survivors were chosen.
The current-rule implementation omits history collection every 20 updates, so
prefix throughput/numerical differences are possible. Compare pre-event curves
and counts, retaining actual timestamps and historical allocation caveats. This
negative-control period can reveal drift; subtracting its scalar loss difference
from the endpoint is not a valid correction for nonlinear trajectory divergence.

**Sparse decisions may repay overhead; frequent ones may not.** At an illustrative
5s cost per decision, decisions every 30s consume 16.7% of four hours, versus
0.278% every 30min. These assume fixed scheduled intervals and exclude physical
query costs. A 1% overhead ceiling is 144s total. Measure on the final hardware;
neither acquisition FLOPs nor simulation-count savings establish wall-clock gain.
Dense GP covariance alone at 85,000 points occupies 57.8GB in float64 before
factorization/workspace; fitting every recorded native evaluation is not a cheap
default. A small candidate-set model and sparse decisions are separate hypotheses.

**Generic optimizer revival conditions.** BO needs evidence that useful uncertainty
or proposal structure repays its overhead against native. Annealing needs measured
escape/acceptance behavior and maturation time under the real score; asymptotic
annealing arguments do not allocate four hours. Particle-swarm social copying is
not sixteen independent restarts, and its evaluations displace exact gradients.
Adam's successful recipe does not imply universal superiority. Reopen a rejected
family only with a new failure mechanism and matched comparator, not a new name.

## Cross-review of physics, engineering and the neural-geometry proposal

- The professor's constant-gradient reset pulse is a useful derivation, explicitly
  conditional on stable gradient/epsilon assumptions. Survivor-moment retention
  and the PhD's local correction-age change are two interventions on overlapping
  state dynamics. Choose at most one; favorable isolated effects are not additive.
- EE's unit-weighting comparison is surgical but a unit-invariant metric is not
  automatically better. A successful donor-correlation scramble test would show
  useful joint information in that initial distribution; it would not identify
  which optical mechanism supplied it. Scrambling also changes the refiner's
  input distribution. This is later explanatory work, not a winning candidate.
- The proposed individual gates differ: both-negative versus allowing +0.05 harm.
  Freeze the selected question and its single gate before seeing results. Choosing
  the most permissive gate afterward would add another selection layer.
- EE's later active-margin intervention selects eligible near-boundary states.
  Analyze the whole paired endpoint and log every eligibility decision; the
  treated subset's improved crossing rate alone cannot establish a policy gain.
  A derivative of a maximum also needs explicit handling of tied active constraints.
- Freinberger's fixed decoder represents geometry while explicit physics and
  constraints remain in optimization; see the [full-paper audit](neural-geometry-transfer.md).
  A proposal representation, objective surrogate, power predictor and exact
  acceptance are separate products. Smoothness/box bounds do not certify coupled
  power feasibility. Optimized endpoint data are selected, not unbiased boundary
  samples. Normalized power margin is not signed geometric distance; held-out
  prediction error alone cannot protect against optimization exploiting that error.
  Require lineage/topology grouping, two-sided constraint data and exact acceptance.

## Two bounded specifications; do not add both to the existing queue

**S1 — contemporary replication of one chosen full-budget comparison.** Question:
does the selected difference survive a new, matched reference allocation? Use the
existing conditional 8 science GPUh transfer/repeat reserve, not extra funding.
If the candidate is modified native, compare it with exact native; if native is
unchanged, compare native with submitted control 48 to test recipe adoption.
Freeze this choice and both source hashes after EXP095–097 and any one optional
development change. That change must precede this sole reserved pair: otherwise
the repeat would not check the final candidate. Omit the optional change unless
it and this pair can both finish and be reviewed before candidate freeze.
Use reused `(topology, optimizer, proposal)=(377,92101,92201)`, exact base/assets,
4h per method, separate processes on the same allocation. Run submission48 then
native for adoption, or modified native then original native for added value,
reversing the corresponding historical sequence. H100 if the authorized
transfer branch is ready; otherwise A100 repeat. Hardware choice must be frozen.

Allow 8h scoring plus an estimated 0.3–1 GPUh setup/validation from contingency;
retain the hard job cap fixed at preregistration. Log complete source/runtime,
screen input and selected start hashes, event IDs, loss/feasibility curves, first
divergence and charged rates. Screen identities must reflect the intended change.
1h/2h are descriptive; only both full endpoints answer the question. A sign reversal
or invalid comparison blocks adopting the modification on its development claim;
a consistent result only supports proceeding to untouched confirmation. Do not
pool this repeat as a new topology or call an H100 difference a pure hardware
effect when hardware and allocation time both changed.

**S2 — protected frozen-candidate confirmation.** Question: does the chosen method
improve the prespecified comparator on new topology groups at four hours?
Preserve the existing 40 GPUh: five pairs × two arms × 4h. Freeze candidate and
comparator hashes by September 9 at 18:00 CEST. Preserve September 12 noon
review-ready packaging, the 8h conditional transfer/repeat reserve and 12h
overhead/contingency from current `lab/round2.json`. The old 104h ceiling is
superseded; the usage ledger mixes completed allocations and running/queued
reservations, so its sum is not consumed science hours or free budget.

**Proposed deterministic seed rule; no panel was verified here:** retain any
already-reserved authoritative confirmation panel unchanged. If none exists,
freeze the complete retained identity/reservation union, then scan topology seeds
from10001 upward. Take the first five metadata-defined topology/base groups absent
from prior use, corpus overlap, other reservations and the groups already selected.
First scan optimizer seeds from99301 upward, then proposal seeds from99401 upward;
take the first five unused/unreserved IDs in each respective namespace, and assign
by panel index. The proposal scan also skips the five newly chosen optimizer IDs.
Record every skipped ID/group and its documentary reason. Unresolved identity or
compatibility checks block the panel; they do not justify trying easier seeds.
No selection by loss, dimensions or expected difficulty. Freeze the resulting
five triples, base/group hashes, method order and exclusion record before scoring.
Use candidate-first on panel indices1/3/5 and comparator-first on2/4. Every group
and all replicates stay together. This is a proposal, not an existing reservation.
Do not inspect or tune on confirmation outputs before candidate freeze.

All ten valid arms are required. Retain the existing practical gate: negative
paired mean and median, at least 3/5 wins, no harm above +0.75, and report every
leave-one-topology-out mean; a leave-one-out sign change is inconclusive. No
early quality stopping, tuning or gate edits after unsealing. Failures remain
visible and follow the already frozen failure policy. First-feasible time,
endpoint, event provenance and charged throughput are required; intermediate
curves explain rather than substitute for endpoints. A pass supports a submission
recommendation within this evidence scope; it never certifies hidden rank.

## Recommendation

Finish EXP095–097, then use at most one additional development mechanism before
freeze. A new learned controller is not the deadline bottleneck. Useful new data
would be prospectively matched action outcomes with complete state, while useful
new modeling would first predict continuation on disjoint topology/lineage groups.
Do not spend protected confirmation hours to explain every native ingredient.
