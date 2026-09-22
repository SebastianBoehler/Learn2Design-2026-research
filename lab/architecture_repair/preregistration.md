# ARCHITECTURE-SEARCH-001R-QN: numerical validation repair

This continues the user's approved two-algorithm/two-topology schedule. Only the
QN lane is replaced, because its first arm stopped after initialization before
any QN search. Exactly two full QN arms423 then424 remain intended. Original
BASIN424 and its queued BASIN423 continue unchanged; existing U420 is the
explicitly authorized temporary third lane. No additional scientific variant,
topology or full arm is added. Original failed source/outcomes remain immutable.

Original source c4d324090655b064c9ffc02b3235887fa17db094dbbb526a7fa1233075b5af23:
QN423 job2905012 failed1:0 at04:44:55CEST after327 allocation seconds. Its
1024-point screen candidates, fingerprints, feasibility and16selectedstarts
exactly matched native.17 loss values differed by at most3.552713678800501e-15;
one merit by1.1368683772161603e-13. Both runs screened batch8. Same packages,
evaluator and recorded environment, different physical GPU/host; the exact
numerical cause is not identified. This is no evidence about QN performance.
Evidence: `run_data/architecture-search/initialization-difference.json` and
retained failed values validated against original array hashes.

## Only changed rule

The original bitwise loss/merit comparison was too strict for cross-allocation
floating-point execution. This separately frozen source permits absolute
initialization loss/merit differences<=1e-12 with zero relative tolerance.
Require identical finite/NaN/+inf/-inf categories and identical complete merit
rankings under both stable and native-default argsort. Candidate points,
fingerprints, feasibility, selected starts, identity, seeds and source/fork
checks remain exact. Shape/dtype and array inventories remain exact. Compare
against hashes and values retained from the fully verified native controls.
Retain observed errors and both hash sets; never rewrite original hashes.

No optimizer, population, line search, restart, time budget, scientific
comparison threshold or endpoint reconstruction change. The shared original
worker/validator are wrapped only at the initialization-comparison boundary.
Full curves must still reconstruct each own endpoint exactly. This is an
engineering equality tolerance, not an outcome tolerance or significance claim.
The original no-automatic-retry policy remains the historical first-attempt
contract; this explicit documented repair completes the currently authorized
schedule, rather than enabling an unbounded retry mechanism.

## Scheduler and accounting

Exact target mlcloud-galvani / galvani / gfh527 / gehler / a100-galvani / normal.
One repair lane: smoke0 then QN423; smoke1 after successful QN423 then QN424.
Each scientific arm14400 scored seconds and04:35 allocation, smoke00:05.
No dependency on U420. Verify original QN2905012 failed and original followers
2905013/2905014 remain dependency-blocked without GPU allocation or terminal;
never cancel, replace or edit those frozen jobs. Original BASIN2905016/2905018
remain outside repair ownership. At most two new research lanes in aggregate,
temporarily three counting existing U420. Record prior failure spend separately
and charge actual allocations once; estimates are not cumulative approval caps.

Freeze controls and code after focused numerical-boundary, optimizer, source,
adapter, scheduler and controller tests. Preserve all original and repaired raw
results and exact accounting. No automatic further repair, expansion, heartbeat,
remote deletion or competition submission change. The original architecture
preregistration governs every unchanged scientific constant and decision rule.
