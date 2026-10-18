# Early Futility Gate Design

## Objective

Determine the earliest short-run checkpoint that can safely reject clearly
unpromising optimizer candidates without rejecting candidates that later win at
the full strict-clock horizon. The short-run decision is a cost-control device,
not promotion evidence: only a complete preregistered gate may promote a method.

This offline study runs while EXP-049 finishes, does not modify its source or
schedule, and does not authorize EXP-050 or another paid campaign.

## Decision priority

False rejection is the primary error. An early rule may save less GPU time in
order to retain late-improving candidates. Missing, invalid, weak, or ambiguous
evidence always means continue to the full run.

The protocol is breadth-first. A future short screen covers all ten paired
topologies before spending more time on a smaller subset because the completed
campaign shows strong topology-dependent reversals.

## Available evidence

The local archive currently contains 182 scored result rows from 24 experiments.
All 182 rows expose finite-feasible loss at 25%, 50%, 75%, and 100% of their
strict scored budget. Forty-three rows from EXP-045 through the current EXP-049
reset family additionally preserve evaluation-level diagnostic traces. Completed
budgets range from 120 to 3,600 scored seconds.

The inventory is regenerated from canonical local result JSON. Invalidated,
partial, smoke, fingerprint-mismatched, or noncanonical artifacts are excluded.

## Prediction target and sample unit

The prediction target is the final paired treatment effect, not absolute loss.
For topology `i` at checkpoint `t`:

- `L_c(i,t)` is the candidate's best finite-feasible loss observed by `t`;
- `L_b(i,t)` is the paired control's corresponding loss;
- the raw paired effect is `D(i,t) = L_c(i,t) - L_b(i,t)`; and
- the scale-free diagnostic effect is
  `R(i,t) = log(L_c(i,t) / L_b(i,t))` when both losses are positive.

The independent sample is an experiment/topology pair. Individual evaluations
and checkpoints are repeated observations, never independent training samples.
Final decisions reproduce each experiment's frozen raw-loss gate; scale-free
effects are predictors and diagnostics only.

## Offline replay

### Coarse replay

Replay every eligible pair at 25%, 50%, and 75% of its scored budget. At each
checkpoint compute only prefix-visible information:

- paired raw and log effects;
- candidate/control incumbent slopes over the latest available interval;
- candidate/control time since last finite-feasible improvement;
- recent finite-feasible evaluation fractions where traces exist;
- current-to-archive relative loss gaps where traces exist;
- recent momentum-conflict rate and median descent alignment where traces exist;
- paired win count and paired mean effect available at that checkpoint; and
- the number of pairs still capable of satisfying the frozen final win gate.

Absolute gradient norms, raw parameter norms, topology identifiers, and any
post-checkpoint observation are excluded from prediction.

### Fine replay

For the 43 detailed reset-family rows, additionally replay 10% increments from
20% through 80%. Fine replay can refine the earliest checkpoint only if its rule
also passes the coarse cross-experiment transfer checks. It cannot replace the
larger coarse dataset.

### Catch-up bound

For each held-out pair, define residual catch-up as the change from prefix paired
effect to final paired effect. Estimate an optimistic one-sided catch-up bound
using only other experiments. A candidate is rejectable at a checkpoint only if:

1. even the optimistic catch-up bound leaves the projected final mean outside
   the experiment's promotion margin; and
2. even after granting every pair its optimistic catch-up bound, the resulting
   maximum attainable win count cannot satisfy the frozen win gate.

If either condition is uncertain, the decision is continue. The study reports
both conditions independently so an apparent saving cannot hide which constraint
caused rejection.

## Validation and checkpoint selection

Validation groups by whole experiment. No topology pair, later checkpoint, or
arm from the held-out experiment may influence its catch-up bound. Where a
topology appears in more than one campaign, an additional grouped sensitivity
holds that topology out everywhere.

EXP-047 is also reported as a sealed ten-topology transfer case because it is the
widest completed archive-reset confirmation. It is not used to choose features,
checkpoint, or thresholds.

A checkpoint is eligible only if all of the following hold:

- zero historical false rejections of final winners in leave-one-experiment-out
  replay;
- zero false rejection on the sealed EXP-047 transfer case;
- every decision is reproducible from prefix rows alone;
- every invalid or non-finite prefix resolves to continue; and
- at least one final loser is rejected early, demonstrating nonzero utility.

Among eligible checkpoints, select the earliest. Report the number and fraction
of rejected losers, continued losers, continued winners, estimated A100 time
saved, and an exact binomial upper confidence bound for the observed zero
false-rejection count. Zero observed errors is not described as proof of zero
future risk.

If no checkpoint qualifies, the outcome is a valid negative result: retain full
gates and do not construct a more flexible predictor.

## Approaches deliberately excluded

No neural predictor, surrogate, topology lookup, random evaluation-row split,
hyperparameter sweep, or multi-feature black-box classifier is permitted. The
sample count is too small for those choices to support a transfer claim.

Aggressive successive halving is also excluded because it optimizes GPU savings
at the cost of the late-improving candidates this design is required to protect.

## Future online protocol

Adoption requires a qualifying offline checkpoint and a separately reviewed paid
experiment specification. The proposed online sequence for a new candidate is:

1. freeze the candidate, control, ten fresh topology seeds, arm order, short
   budget, and futility rule;
2. run all ten paired topologies at the validated short budget;
3. reject only if the frozen futility rule fires;
4. otherwise rerun the unchanged candidate and control from clean initialization
   for the complete strict-clock gate; and
5. permit promotion only from the complete gate.

Short runs are restarted rather than resumed. This costs extra for survivors but
preserves the strict continuous-clock contract and avoids serialization or pause
effects.

For a 600-second ten-pair gate at $1.59 per A100-hour, the full scored cost is
approximately $5.30. A 25% screen costs approximately $1.33 and saves about 75%
when it rejects. A survivor costs the full gate plus the short-screen overhead.
The hard $4 balance floor remains in force for every future paid campaign.

## Relationship to the reset controller

EXP-049 must complete and be interpreted before controller selection. Its current
question remains fixed 80% versus fixed 60%. The early-futility audit neither
changes that gate nor treats short evidence as a result.

After the audit, the next controller question is whether the second late archive
reset should occur or be skipped. Exact skip-versus-reset labels require a paired
reset-at-20%-only comparator; fixed-60 versus fixed-80 labels cannot answer that
question. A future conditional policy must therefore receive its own frozen causal
design and may use the qualified futility screen only to reject, never to promote.

## Failure handling and reproducibility

The replay tool must fail closed on malformed JSON, decreasing timestamps,
unknown arm pairing, mismatched topology/base identity, missing final evidence,
or unsupported frozen gates. Such rows are excluded with an explicit reason; they
are never silently coerced.

Focused tests cover prefix truncation, absence of future leakage, pair matching,
grouped holdout construction, non-finite continue behavior, catch-up-bound signs,
win-count attainability, and deterministic report generation. The output includes
the selected checkpoint or negative conclusion, every held-out decision, the
source-result hashes, and a concise cost table.

## Deliverables

- one focused offline replay module kept below the repository's 300-line soft
  limit;
- focused tests separated from the analysis implementation;
- a machine-readable replay report;
- a concise Markdown interpretation with explicit limitations; and
- no change to submission 42, Codabench, EXP-049 source, or any running pod.
