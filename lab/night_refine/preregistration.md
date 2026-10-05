# NIGHT-REFINE-001

User approved September27: "agree, approved pls deploy", following the balanced
four-lane twelve-run overnight proposal. Target and exact authorization fields
are in protocol.py and run_data/night-refine/authorization.json. Four A10040GB
lanes, twelve14400s scored arms,4CPU/32GiB/04:35allocation each; four600s mechanics
prefixes under nominal14400s and00:25allocations; one zero-Objective00:05gate.
No428, retries, requeues, automatic replacement, cleanup, promotion or upload.
Exclude galvani-cn205. Reporting10:00Berlin is preferred; preserve full science.

S uses the complete submitted213 policy with common V3 physical observation and
an all-call feasible archive. P and Q only evaluate independent branches; never
write live x/m/v/age/best_x/best_merit or insert into native selection/kicks.
Observer work is common across all methods; timing can still alter trajectories.
Both probe the best observed feasible incumbent at3600/7200/10800/12960/13968s
when maximum physical utilization>=.9. Mechanics use one opportunity at300s.

P reuses the measured source-power operator,100s total charged work including
persistence. Q uses public Objective logit-coordinate derivatives of sensitivity
and the four most active power ratios. Initial infinity-norm radius.02,
minimum.0003125, maximum.08, four model/trial iterations per opportunity.
Central directional logit step1e-4; measured difference must match derivative
prediction with rtol.05/atol1e-8. No boundary clipping. Linear constraint margin
uses.8 of current headroom; all actual physical limits control acceptance.
Accept only actually feasible loss improvement>1e-10 with gain/prediction>=.1.
Shrink radius×.25 on infeasibility/nonfinite ratio/ratio<.25; grow×1.5 if>=.75.
Recompute the model at the last accepted branch point;240s total charged work
includes compilation, logged derivative primal, finite differences, rejected
trials, host work and persistence. In-flight calls cannot be interrupted; retain
and report overruns, reject late branch acceptance, and fail mechanics on overrun.
Every actual logged point remains part of the official-style scored curve.

Readiness: P and Q each need valid source-bound600s C2/C3 mechanics, unchanged
native arrays and original S initial population, finite working operator and
no charged-cap overrun. Q also needs measured derivative agreement and a finite
logged actual trial; no requirement for lower600s endpoint. If Q fails, freeze
six S/P pairs before full dispatch. If P fails, stop before full dispatch.
All four mechanics must be terminal and retained before using four full lanes.

The coupled grid and power-only substitution are exact in protocol.py.
Fresh N1..N4 use deterministic generator seed2026092718; choose the first four
public3x3 cases with1..8source-power coordinates and no exact prior/corpus match.
No loss-based selection. Prior metadata inventory and all five candidate attempts
are frozen in prior.json/bases.json. Canonical donor coverage is checked; full
historical graph-equivalence closure is not verified. C2/C3 are stress cases,
not fresh unbiased evidence. Baseline/comparisons share exact seeds/base hashes.

Validate raw SHA256 exactly; use8machine-epsilon relative/absolute tolerance only
for power expit/logit recomputation across platforms. Never loosen raw identity.
Report every validated endpoint and missing/failed arm. Pair against tonight's S
per case, equal-weight cases, separate stress/fresh means. Historical S secondary.
A-.01 mean lead suggests broader confirmation only. No automatic promotion.
