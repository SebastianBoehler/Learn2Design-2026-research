# Sunday campaign: final results and revised reasoning

September27 2026. All15 exact allocations are terminal and retained, including
the failed original attempts and separately approved replacements. All eight A
logical arms completed their full14400second science. Six passed frozen local
revalidation; first case0 and repeat case3 remain provisional because of exact
host reconstruction differences. Execution is complete; validation of both
replicate panels is incomplete. Keep submission213. No new compute is authorized.

## Endpoints and the mean

Lower is better. Average the two attempts within each case, then cases equally.
Stars mark provisional endpoints; all columns using them are also provisional.

|Case|S|A first|A repeat|A mean|Mean delta|
|---|---:|---:|---:|---:|---:|
|0|0.177908|0.102207*|0.215283|0.158745*|−0.019163*|
|1|0.107397|0.231704|0.128092|0.179898|+0.072501|
|2|0.181263|−0.014090|0.185431|0.085671|−0.095593|
|3|0.169773|0.413481|0.409549*|0.411515*|+0.241742*|
|Equal-case mean|0.159086|0.183326*|0.234589*|0.208957*|+0.049872*|

The second panel loses all four comparisons, including its provisional case3.
The first panel delta is+0.024240; second+0.075503. Neither provisional panel
meets the predeclared favorable-panel requirement. The official local analyzer
still labels advancement pending because first panel lacks case0 validation and
second lacks case3 validation. Its six-valid-endpoint diagnostic averages within
case with unequal repeat coverage:0.223583, delta+0.064498. This is not the
intended eight-endpoint comparison. No favorable subset replaces either panel.

Case3 contributes+0.060435 to the overall mean delta; cases0/1/2 together
contribute−0.010564. Removing case3 would yield−0.014085 across the remaining
three cases, which is an influential-case diagnostic, not an approved router or
submission score. First-attempt gains on cases0/2 did not repeat. Case1 varied
substantially but both attempts lost. Case3 stayed consistently poor.

## What the raw data now explains

All A/S initial candidate arrays match exactly. Within each pair of A repeats,
the first observed coordinates and losses also match; their first gradients
differ by maximum1.34e−16 to1.42e−14, with no nonfinite entries. Initial timestamps
differ by fractions of a second. At gradient call100, around197–219seconds,
maximum coordinate differences are2.25–6.99 in optimizer coordinates. This is
before any power probe in either run. It does not measure physical diversity.

The exact retained native source (SHA54feb6fd…) computes learning rate from
wall-clock progress, triggers selection at progress thresholds, and seeds
selection perturbations with the current step. Timing can therefore change
updates, event steps and later random perturbations even with identical input
seeds. Numerical differences coexist with timing differences; these observations
do not identify their separate causal contributions to the endpoint spread.

This strengthens the trajectory-sensitivity explanation and weakens a direct
claim that A's insertions caused every missed escape. It does not show that A
is harmless. A replaces an already chosen native replacement candidate with a
power child: keeping the parent and best archive does not preserve the displaced
candidate's future discovery opportunities. Lost exploration remains plausible,
but is not demonstrated by a plateau or similar losses alone.

For case2, first A falls sharply around196–199minutes; its repeat stays near S.
The first run accepted power children at36/77minutes; the repeat accepted one
at192minutes. All three children improved their own parent but none improved
the run's existing global best at insertion. None of the eight run endpoints
equals an admitted child's initial loss. Any useful effect must be through
subsequent continuation or population interactions; causal lineage remains open.

Case3's S breakthrough occurs around79–95minutes. Both A attempts miss it,
despite nine/four accepted insertions. Their last30minute feasible-evaluation
fractions are89.4%/89.6%, versus S88.7%; endpoint penalties are zero. The failure
is not simply an absence of feasible designs. Similar feasibility rates do not
establish equivalent physical designs or equal optimization difficulty.

Case2's winning endpoint uses a different constraint pattern: maximum normalized
hard/soft/detector powers are0.969/0.983/0.520, versus S0.9997/0.337/0.848 and
repeat A0.992/0.213/0.958. This supports a different physical operating regime,
not merely uniformly higher source power. These utilization summaries do not
identify the interference mechanism or prove the power operator produced it.

Operator time is19.57–40.27seconds per run,0.14–0.28%of the budget. It is not
the16–20minute acquisition cost seen in U/F. Small direct cost can still alter
wall-clock schedules; it is not proof of negligible policy effect. Local gains,
admission count and preserved parent are inadequate predictors of final gain.

## Revised decision and next uncertainty

The bounded source-power primitive works mechanically and finds feasible local
improvements. This complete A policy has not earned replacement of S: gains are
unstable and case3 harm is repeated. Preserve the case2 attainability result;
do not interpret one successful escape as a reliable improvement mechanism.

S has only one retained run per case. A repeats measure A variability, not S
variability, and four reused cases do not establish hidden-case or H100 behavior.
The next decision-changing question is whether A changes escape probability
relative to S beyond that variability. A separately approved targeted S repeat
on case3 and a matched instrumentation/no-insertion comparison would address
that uncertainty more directly than another unconstrained local-step variant.
No such run is launched or implicitly authorized by this recommendation.

## Validation and reproducibility

The two provisional results retain complete byte-verified raw, controller
outcomes, terminal accounting and on-cluster validation receipts. Frozen local
reconstruction differs by1–2ULP in proposed coordinates (maximum1.11e−16).
These post-run discrepancies are distinct from optimization variability and do
not explain the measured losses. No tolerance was loosened and no frozen source
or raw bytes were changed. A future portability repair requires a separate
validator version and supplemental receipts, preserving the original failures.

- [Closure checkpoint](../../run_data/sunday-power/monitoring/final-checkpoint-20260927.json)
- [Frozen local analysis](../../run_data/sunday-power/monitoring/final-analysis-20260927-1733.json)
- [Reproducible raw review](../../run_data/sunday-power/diagnostics/final_review.py)
- [Raw-bound review JSON](../../run_data/sunday-power/diagnostics/final-review.json)
- [All eight trajectories](../../run_data/sunday-power/diagnostics/final-trajectories.png)
- [First-wave and interim receipts](2026-09-27-sunday-power-results.md)
