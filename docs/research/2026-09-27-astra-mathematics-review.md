# Mathematics review through FRESH-PANEL-FU-001

September 27, 2026. Independent local analysis; no cloud or submission action.
Frozen raw establishes observations. Proposed experiments below are recommendations.

## A factual correction changes the next hypothesis

The [pre-F/U retrospective](2026-09-27-pre-fu-retrospective.md) says the H/S
comparison changes initialization and suggests S donor starts differ from H
native16. On these four cases that is incorrect. Every S
`selected-starts.npz` is byte-identical to the corresponding H
`power-starts.npz`, including provisional H3. Their candidate arrays have shapes
16×192, 16×194, 16×190 and 16×195, with maximum absolute difference zero.

Sources: S under `run_data/fresh-panel/failed-raw-20260926/arms/{0,2,4,6}`;
H under `run_data/fresh-panel-h/retained-20260926/arms/{1,5,7}` and
`run_data/fresh-panel-h/retained-20260927/arms/3`.
The common file hashes, in lane order, are:

```
0ddd29558018d797693f1d0a6f329d10ef83fa42bc9c4a419537d346745b4fc3
a33e3ae6af8d77cbf84d7466335b7cdf5fb60ceb5c17551a8d9d93f8d094f4b7
018fadd9f7b4a6fbfe3983201171a504ec7b16c9ba9d55b244e8e25cce769fe9
acabaae885553d27728e4eb399cce74a6a793c91b9c96ec146d12809371a984b
```

H's native16 already includes the reference's donor screening. The unresolved
contrast includes S's mixed correction clocks, H's native/coordinate lifetimes,
power-child insertions, elapsed-clock differences, and subsequent selection and
restarts. Identical starts do not isolate any one of those causes.

## Recomputed endpoint evidence

I independently minimized every finite, feasible logged loss with
`seconds <= 14400` in the 16 S/U/F/H curves. U/F `result.json` and `curve.json`
SHA-256 values match their eight retention receipts; all four S result hashes
and endpoints match `lab/fresh_panel_fu/controls.json`. This was a narrow raw
recomputation, not a rerun of every source-specific validator or array replay.
H3 remains provisional because its finalization failed.

| Policy | Four-case mean | Delta versus S | Wins | Leave-one-out mean deltas |
|---|---:|---:|---:|---|
| S | .159085597 | — | — | — |
| U | .239770862 | +.080685264 | 1/4 | +.104911, +.082907, +.108479, +.026443 |
| F | .237404314 | +.078318717 | 0/4 | +.091610, +.087791, +.103561, +.030313 |
| H, including provisional H3 | .150196481 | −.008889117 | 2/4 | +.006713, −.051239, +.101363, −.092393 |

U/F both lose even after removing their worst case. Lane 3 contributes 75.4%
and 71.0% of their net summed harm, respectively, but does not explain all of it.
Their unchanged policies have no replacement case here. H's provisional mean
changes to +.101363 when its large lane-2 win is omitted. The three validated
H-pair mean is correctly −.051239, but complete-case analysis does not estimate
the preregistered four-case effect when the missing arm differs systematically.

Across four topology effects, sample SDs are .113664 for U, .098103 for F and
.251984 for provisional H. These are descriptive spreads, combining case
heterogeneity and unmeasured run variability. Four adaptive cases do not justify
normal confidence claims, a hidden-rank prediction, or a source-count router.

The same raw reinforces the horizon issue. F leads S on lane 1 at hours 2 and 3,
but loses by .049902 at hour 4. U and F are both above .42 on lane 3 after two
hours while S is .191494; that miss is much larger than a final-minute deficit.

## The counterfactual portfolio is not free

The hindsight per-case minimum of the S and H four-hour endpoints has mean
.060251. That envelope uses eight hours per case and a hindsight selector.
It is not an available four-hour policy. Even taking the better of their
two-hour prefixes on each case gives mean .189469, worse than S's four-hour
.159086. This calculation uses the observed nominal four-hour schedules; it
does not predict a redesigned half-budget optimizer or an interleaved portfolio.
It establishes why complementarity alone does not justify an expected gain.

H's measured power-stage cost was only 51.849, 54.962 and 56.947 seconds on its
three valid cases, below 0.4% of the full budget. The expensive uncertainty is
what inserted children do to subsequent search. H5 and H7 accepted local gains
of about .0268 and .0245 in total, yet their final deltas have opposite signs.
Summing local gains is not summing an improvement to the final incumbent.

## Research decisions that need correction

1. **Use a frozen executable policy as the primary comparator.** Reusing the S
   bank is efficient and valid conditional on its retained runtime and seed.
   The per-case minimum over all historical methods and repeats is an oracle
   envelope selected downward. It is useful as an attainability reference,
   but requiring a new policy to beat it on every case creates a moving target.
   It does not estimate improvement over an implementable reference.

2. **Optimize the official arithmetic mean.** Worst harm and win count describe
   risks; they are not official vetoes. Historical [fixed replication](../../lab/fixed_replication/preregistration.md)
   required mean ≤−.01 and no harm >+.02. That is a discretionary risk preference.
   Preserve its original fail decision without treating it as family rejection.
   The raw EXP062 gate similarly has mean −.236713 but rejected on 2/5 wins and
   maximum harm 3.361586. It remains a short-horizon, uncertain result, not proof
   that a favorable competition mean is impossible.

3. **Do not repeat the early-ranking loop.** The August 15
   [predictivity audit](../../.weco/overnight_a100/journal/2026-08-15-short-horizon-predictivity-audit.md)
   already found only 69.2% pairwise ordering agreement at quarter budget.
   EXP051's frozen 20-minute raw gate had mean delta +.601357 at quarter budget
   and −.915723 finally, with only 6/10 wins; the
   [erratum](../../.weco/overnight_a100/exp051_submission_vs_adam/ERRATUM.md)
   correctly states that win count was not a veto. Repeatedly rediscovering late
   reversal while continuing short-loss family rejection spent information poorly.

4. **Treat a small selected win as a replication question.** Raw P426 endpoints
   across SECOND/OVERNIGHT/NEXT waves are .154376, .405114 and .375429.
   The first .005108 advantage over N is much smaller than that spread.
   The [repeat audit](2026-09-25-overnight-wave-426-repeat.md) shows matching
   admission and early clock-sensitive divergence. Neither numerical inequality
   nor extra evaluations identifies the eventual endpoint cause.

5. **Keep case sampling and method selection separate.** Random generator seeds
   describe a public-generator sample, subject to independence and structural
   overlap; they are not random corpus rows or a known hidden sampling law.
   Seen cases retain real measurements. Adaptive method choice makes the chosen
   mean optimistic, so freeze before later cases. Adding several variants to the
   same four cases increases development information, not independent sample size.

6. **Baseline reproduction was a high-value change.** The historical catalog
   places complete public-reference reproduction at EXP092–095 in September,
   after many August local-control variations. S then earned complete small-panel
   gains at EXP109/112. The official Round 2 mean .178576 and rank 10 were real;
   a top-five forecast was unsupported by those two-case development panels.
   See the [official release review](2026-09-20-round2-results-review.md).

## Preferred eight-run decision

Test one S-plus-power policy on all four existing S cases, then repeat that
unchanged candidate once on all four: eight complete 14,400-second arms, four
serial lanes, no new controls. Freeze all eight before the first endpoint.
Use the existing H schedule and local direction rule, but retain S's exact
initialization, mixed correction-age rules and ordinary selection/restart policy.
An inserted child needs explicit coordinate/moment/age semantics that respect
the target slot's mixed clock; reusing H's native-age state code unmodified
would silently change the intervention. Keep parents and the global feasible
archive, and record child lineage through every subsequent copy/restart.

This is justified as a falsifiable interaction test, not a predicted winner:
H has cheap valid local moves and large mixed effects from the same starts,
while S supplies the stronger observed panel policy. It tests whether those
local moves earn their search cost inside S. It does not test a new initializer.

Primary statistic: for each topology average both candidate endpoints, subtract
its frozen S endpoint, then average the four deltas equally. Report both complete
four-case replicate means, all paired effects, worst harm, and the difference
between repeats. Do not select the better replicate or weight more evaluations
as more observations. Predeclare a practical gain margin, for example .01 in
absolute loss, as a planning choice rather than an official threshold.

Advance to a later frozen cohort if both replicate panel means improve on S
and the aggregate improvement exceeds that margin. A single large topology win
can legitimately drive the mean; it calls for broader cases, not an automatic
harm veto. If the mean loses, retain S. If repeat means disagree, diagnose or
replicate the decision-sensitive cases before ranking tiny effects. No outcome
on these four adaptive cases alone establishes H100 or hidden-score superiority.

Mechanism signature: no candidate-generation change; correct mixed-age updates
before interventions; finite feasible improving power trials; valid state on
inserted children; and retained lineage linking any later gain to those children.
Falsifiers: no useful directions, insertion cost exceeds earned endpoint gain,
recurrent destruction of S's successful trajectories, or gains that disappear
on the unchanged repeat. Local acceptance alone is not success.

A lower-intervention alternative, if state integration cannot be proved locally,
is S plus logged power trials with no child insertion. Those samples can improve
the scored archive directly, while S continues its own search. It is still a
new complete policy because calls consume time and perturb the wall-clock
schedule. Do not describe it as exactly preserving the counterfactual S path.

## Recompute details

Used local `.venv/bin/python` with `json`, `hashlib`, `math`, `pathlib` and NumPy;
no Objective or simulator calls. Endpoints were computed from `curve.json` rows
by zipping `losses` and `feasible`, filtering finite losses and timestamps at or
below each cutoff, and taking the minimum. SD uses `ddof=1`; leave-one-out means
drop one topology, not an evaluation. U/F raw is under
`run_data/fresh-panel-fu/retained-20260927/arms/{0..7}`. P repeat endpoints come
from SECOND arm 1, OVERNIGHT arm 0 and NEXT arm 1 retained `result.json` files.
The historical raw gates read were EXP025, EXP039, EXP051, EXP054 and EXP062;
they retain their original scope and decisions. No files in those campaigns
were changed.
