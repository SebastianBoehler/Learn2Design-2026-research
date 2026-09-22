# Second redesign: learn from trajectories, test complete search policies

The user opened the reviews before bulk download completion and approved four
new four-hour runs: two algorithms on423/424, using two parallel lanes and the
verified existing native controls. Each lane runs its two cases in sequence.

## What the previous four runs actually establish

| Four-hour best feasible loss |423|424|
|---|---:|---:|
| Native Adam |0.356683|0.151675|
| Fixed proposals + Adam |-0.206510|0.187245|
| L-BFGS policy |0.667315|0.415228|
| BASIN policy |0.332261|0.160931|

All four new complete curves reconstruct their endpoints; all non-evaluation
inventory files hash-verify. Event/state replay checks QN activation and BASIN
replacements. Bulk per-evaluation arrays remain in transit, so this is not
full raw closure. Evidence packets are under
`run_data/architecture-search/complete-results-20260922/`.

QN stopped improving after21.73min on423 and14.31min on424 despite many accepted
curvature updates/restarts. BASIN424's first-hour lead vanished by2h; its early
gain preceded replacement. BASIN423's final best came from a scout born at62.07min,
with scout best.332261 versus protected-anchor best.431214. On424 the analogous
scout/anchor gap is only.000832. This slot reconstruction is descriptive; the
continued original scout's counterfactual outcome was never measured.

Method choice affects both the trajectory and endpoint on these development
cases. This does not identify an Adam ceiling, prove stationarity, establish a
noise/optical mechanism, or predict hidden rank. Population width, update rule,
noise, initialization and time allocation can all change together in a policy.

## Why the retained data are large

The four inventories total1,565,048,475bytes. Evaluation shards account for
1,515,775,236bytes (96.85percent). A representative shard holds2052 parameter
vectors and gradients, each194float64 coordinates, plus scalar losses,
feasibility, penalties, timestamps and request/padding flags. These arrays
represent paid-for optimization trajectories, not additional training examples
from independent topologies.

Curves/endpoints answer who improved when. Parameter/gradient arrays additionally
support useful-displacement and saturation diagnostics, basin/lineage diversity,
feasibility transitions, update reconstruction and useful-versus-padding audits.
They can provide state features for future learning. They cannot identify the
outcome of an action we never took, nor explain an optical noise source without
the needed observables. Full retention remains useful for audit and later
diagnosis; it need not delay every design conversation. The existing transfer
continues unchanged, without additional transport infrastructure.

## Four independent views and the decision

- [Physics](2026-09-22-physics-second-review.md): prefer post-relaxation basin
  transitions; direct bounded-coordinate projected search is a second option.
  Do not invent spectral Jacobians or exact physical symmetries.
- [Machine learning](2026-09-22-ml-second-review.md): delay admission until
  refinement provides evidence; protect late returns. A future action-value
  controller needs real paired action/continuation labels and topology splits.
- [Systems](2026-09-22-kernel-second-review.md): preserve useful full batches;
  prefer persistent hot/cold gradient populations over serial line searches.
  Padding fractions alone are not wall-clock speedup estimates.
- [Mathematics](2026-09-22-math-second-review.md): refine before judging basin
  moves; use sparse moves to control high-dimensional displacement. Keep
  parameter points and their matching optimizer states together. Coordinate
  saturation is a hypothesis requiring a diagnostic, not a result of QN's loss.

RELAX combines the strongest shared basin-search recommendation with eight
long-lived anchors and a final two-hour refinement period. A512-update trial is
roughly15–20min at the previous throughput, not a prediction of future timing.
Saved-parent acceptance distinguishes it from BASIN's unconditional replacement.
Sparse/full moves and controlled uphill acceptance change search across regions;
this first test evaluates that complete package.

EXCHANGE is an independent sustained-exploration policy. It uses RMS-scaled
gradients without Adam momentum, four quiet chains and twelve exploratory
chains. Better evaluated states move into quiet slots with their full memory
and cached gradients. Every lineage persists. Exchange costs no new objective
evaluation. This is an optimization heuristic, not an exact sampling method.

Bounded-coordinate optimization remains a credible next branch, but current
evidence does not yet establish sigmoid saturation. A learned controller remains
a longer-term direction: neither four curves nor millions of correlated steps
substitute for topology-disjoint intervention data. Those options are deferred
for evidence and implementation reasons, not because novelty is unwelcome.

## What will change the next decision

The exact numerical policies, case/seed identities, stop rules, controller scope
and validation are frozen in [preregistration](../../lab/landscape_search/preregistration.md).
Both first arms start independently after their own infrastructure checks;
second arms wait for successful first arms. No automatic repair or expansion.

Report every endpoint against native and fixed+Adam, full loss curves, time to
common feasible targets, lineage transitions and useful gradient throughput.
Passing the native mean/harm screen alone does not establish superiority to the
strongest complete fixed+Adam policy. Failure or missing data remains visible.

If RELAX wins, test post-refinement admission versus a matched-cost alternative;
if EXCHANGE wins, disable exchanges while preserving roles/noise/update rules.
Those later ablations distinguish mechanisms. First freeze a candidate, then
use an untouched topology panel for generalization. No policy is promoted and
no competition submission changes in this campaign.

## User-approved third lane

The user subsequently added two4h runs on a third concurrent GPU lane. The
geometry branch is now implemented as PROJECTED-SEARCH-003: sixteen normalized-
coordinate spectral projected chains, nonmonotone single-trial admission and
age-protected restarts. It evaluates the same Objective in logit mode and applies
an explicit chain-rule coordinate transformation to optimizer steps. Proposed
points lie in a tiny interior box; this does not claim access to exact0/1 bounds.
See [third-lane protocol](../../lab/projected_search/preregistration.md).

This resolves the earlier implementation concern without a new simulator/JIT
path. An analytic objective and finite differences test the transformed gradient;
actual native starts and the installed sigmoid mapping were checked. No measured
saturation claim is added. The original RELAX/EXCHANGE frozen source remains
unchanged. Total approved scope is six4h candidate runs on three lanes, with
native controls reused; no automatic continuation.
