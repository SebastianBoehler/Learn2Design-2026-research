# Fourth independent skeptical review — October 2

## Strongest decision-changing concern

**Do not launch the exact frozen `proposal-four` as the optional fourth lane.**
Its `qualification-R2-SG` assignment allows only 120 scored seconds (440 seconds
participant cap), while the retained qualification of this exact repaired-SGR
package reached its first sparse boundary at 113.261 seconds. That event took
63.117 seconds and produced no proposal; model/trial execution occurred only in
later events starting at 179.457 and 264.541 seconds. The frozen October 2
validator requires `mechanism_executed == true` for SG qualification. The retained
timing therefore predicts that the 120-second SG check will exhaust the Objective
before producing both a model and a trial, fail validation, and stop R2 before
any J2 science arm.

This is a readiness defect, not a scientific argument against the fourth J2
replication. The mutable `lab/october2_campaign` now describes longer 600-second
qualifications and a larger R2 allocation, but those bytes are not the exact
`proposal-four` source identity. Regenerate and re-review that freeze before it
is eligible. This should not delay the independent primary `proposal-three`,
whose SG qualification is 600 seconds.

No proposal is currently launch-authorized: both authorization files say
`authorized: false`; the new cap and later hard finish remain unapproved. I made
no cloud call, Objective evaluation, upload, git action, or mutation outside this
report and its [receipt](../../../run_data/review-20261002/skeptic/receipt.json).

## Bottom-line scientific judgment

Run the three primary lanes only after explicit cap/launch approval and live
infrastructure admission. Exact N, repaired SGR and NP on J2/301003 plus fresh
K2/K3 answer a useful question: does the complete sparse-probe bundle replicate
against its disabled native-fork twin? They do **not** identify insertion benefit,
equal-work benefit, or a population ranking. Keep selected J2 separate and use
K2/K3 alone for the fresh-case mean.

The three earlier reports converge on this design, but the convergence is partly
because they share the same reconstructed receipts and framing. `evolution.md`
is only a pointer to `systems.md`, not an additional independent evidence pass.
The recommendation is still reasonable, but its evidential meaning must remain
narrow.

## What raw evidence changes the story

I independently rescanned the six complete J2–J4 N/SGR raw traces and compared
all nine SGR before/after NPZ snapshots. The endpoint comparison reproduces:

| Case | N | repaired SGR | SGR − N |
|---|---:|---:|---:|
| J2 | .3945462163 | .3432410081 | −.0513052082 |
| J3 | .1589104554 | .1604290193 | +.0015185639 |
| J4 | .1747569658 | .1706303570 | −.0041266089 |
| Mean | .2427378792 | .2247667948 | −.0179710844 |

Omitting selected J2 leaves only **−.0013040225**. This is a fragile observed
whole-policy advantage, not evidence that the intended mechanism worked.

- All three pairs match for the first 130 batched trace rows, then their values
  differ around 114–119 scored seconds—roughly two hours before the first probe.
  At 7,200 seconds SGR−N is −.021481/+ .002347/−.013554 on J2/J3/J4.
- Science recorded 5/5, 5/1 and 5/4 models/trials on J2/J3/J4, but zero accepted
  insertions. Ten trial executions represent only five distinct physical points;
  every trial worsened sensitivity. J2 trials were infeasible, while J3/J4 trials
  were feasible but worsening.
- Every event preserved `X`, moments, RNG, step and global incumbent. J2 event 0
  nevertheless changed `best_x` and `best_merit`, so zero insertion is not zero
  policy effect. Charged probe time was 157.034/151.663/166.769 seconds.
- Current-parent derivative correctness was never checked. The observations
  support finite-scale prediction failure; they do not distinguish a derivative
  bug from curvature, branch changes, saturation or another nonlinear effect.

NP is correctly described as a **bundle removal**: it retains the repaired-SGR
native fork and real boundary/update hooks while disabling model construction,
trials, archive refresh, persistence and insertion. SG−NP can measure that
bundle under their respective clocks. It cannot be called equal-work, an
insertion-only ablation or a same-state counterfactual.

## Challenges to the three reviews

### Physics

The event accounting, distinct-point correction and unsafe-candidate distinction
are supported by frozen raw. The remaining ambiguity is more basic than the
report's physical conjectures: no retained finite-difference test establishes
the derivative on the actual SGR parents. A new geometry family should first
demonstrate derivative agreement and finite-step prediction on distinct points;
otherwise another LP/radius change risks optimizing an unverified local model.

### Optimization and statistics

The matched endpoint arithmetic and topology weighting are sound. It is still
too easy to overread the next panel:

- J2 is explicitly selected after favorable SGR results. Its new seed is a
  stress replication, not fresh breadth.
- K2/K3 are two consecutive, zero-evaluation topology draws. They are genuinely
  outcome-blind, but two cases do not estimate hidden-case ranking or variance.
- The primary design assigns one method to each allocation for all three cases.
  Method is therefore confounded with node/CPU class/load. Matched base and seed
  do not remove a wall-clock trajectory confound. Report a policy-plus-runtime
  comparison if placement differs.
- A repaired fourth lane would compare all three methods on one allocation, but
  fixed N→NP→SG order adds an order/load/cache confound. It is corroboration, not
  a clean causal rescue.

Large observed N seed ranges (.3350 on F1, .1281 on F3, .1450 on J1) make the
.018 SGR mean advantage replication-worthy, not automatically disqualifying.
No mandatory significance test or win-count veto exists in the official scoring
contract.

### Systems and evolution

The prior own-lane controller/retention evidence is strong and all cited hash
ledgers currently match. It does not qualify new NP bytes or the shortened R2
qualification. The frozen/mutable mismatch above is precisely why source identity
must outrank a current module with the same name. Qualification, successful
science, and causal interpretation remain separate gates.

## Operational recommendation

1. **Primary:** retain `proposal-three` as the launch candidate: N/NP/repaired
   SGR; J2 optimizer seed 301003, K2 seed 302002, K3 seed 302003; three complete
   14,400-second arms per lane. Its allocation envelope is 155,940 GPU-seconds
   (43.3167 hours), with a proposed 158,400-second cap (44 hours).
2. **Before launch:** require explicit human approval of the new cap/later finish,
   immutable source/control revalidation, live infrastructure qualification and
   each lane's own qualification. Queue admission and a common CPU model are not
   guaranteed. A lane failure stops that lane; no retry or replacement.
3. **Optional fourth lane:** reject exact `proposal-four`. Regenerate it with an
   SG qualification long enough to exercise a real model and trial, update its
   allocation/deadline/source/control hashes, and run the narrow local driver and
   validation tests before seeking approval. Do not substitute mutable lab bytes
   into the existing freeze.
4. **Analysis:** report J2 separately; equal-weight K2/K3 for the fresh mean;
   average J2 seeds within topology; preserve all failures/missing arms. Inspect
   pre-probe curves, update counts, archive changes, probe cost, CPU identity and
   wall/scored clocks before interpreting endpoints.

The cheapest check that changes today's decision is the static qualification
timing/gate check above: it rules out the exact optional fourth freeze without
spending GPU time. The next cheapest scientific check is completion of the three
already-frozen primary arms, not another redesign.

## Broader rule-permitted directions after this panel

The sparse-probe comparison is not the whole legal design space. The official
contract permits, among other things:

- topology-conditioned initialization and computation from public bounds,
  `problem_spec` and `optimization_pairs` before logging, without result-producing
  evaluations;
- supplied pre-run warmups and setters, public-dataset pretraining/surrogates,
  and arbitrary pip-installable dependencies except direct simulator import;
- larger batches/populations and use of the official H100/16-vCPU/128-GiB
  envelope. The current A100 4-CPU/32-GiB harness is a research configuration,
  not an official method restriction;
- derivative-informed physical moves after current-parent derivative and
  finite-scale checks, preferably with distinct-point and no-repeat controls;
- restart, state-continuation or allocation policies once matched intervention
  outcomes exist. Forecast accuracy alone does not provide those labels.

These are directions to test, not speculative features to add to today's freeze.
No external literature was needed for this source-bound decision.

## Coverage boundary

The temporal boundary is N366 at September 30 02:51 Berlin. Pre-boundary
F1/F2 and F3-N are comparator context; F3-R completion, repeats, overnight N/NR,
FINAL-FOUR and repaired SGR are post-boundary evidence as documented by the
other reviews.

Deep independent raw coverage here is deliberately focused: six J2–J4 N/SGR
traces and their result/runtime/validation records; nine SGR event snapshots and
summaries; the retained SGR qualification timing; exact N/SGR/NP packages; and
both frozen October 2 proposals and validator/controller source. Older S/N/R,
N/R repeats, N/NR, forecasts and N/B endpoint panels were checked through the
reviewers' source-bound reconstructions and zero-mismatch hash ledgers, but I did
not re-read every raw sample. The exact split, hashes and unavailable claims are
recorded in the receipt. Hidden scores, H100 transfer, live capacity, current-parent
derivative correctness and any accepted SGR child update remain unobserved.
