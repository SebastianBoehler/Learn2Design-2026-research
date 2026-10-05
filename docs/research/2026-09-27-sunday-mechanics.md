# Sunday operator mechanics and readiness

All four600second prefixes ran with nominal14400second schedules on one
A100-PCIE-40GB each. Source`ffaf0930b9be31c43ecd73ebc80114e17f39d931e73c784b1472aff885b94438`.
[Protocol](../../lab/sunday_power/preregistration.md),
[decision](../../run_data/sunday-power/decision.json),
[retained raw](../../run_data/sunday-power/retained/raw/).

|Check|Job|Scored seconds|Charged operator seconds|Result|
|---|---|---:|---:|---|
|A case2|2919761|600.892|3.802330|Validated; actual feasible improving child|
|A case3|2919762|600.103|2.969669|Validated; actual feasible improving child|
|B case2|2919763|600.968|99.781792|Readiness failed; raw retained, allocation FAILED1:0|
|B case3|2919764|600.736|101.056504|Readiness failed; raw retained, allocation FAILED1:0|

A's selected populations equal their retained S controls exactly. Diagnostic
admission records preserve live population, parent, moments and mixed correction
ages. Local gains establish a working single probe, not a four-hour policy gain
or a comparison of total cost against H's multi-episode52–57seconds.

V3 auxiliary host-capture time was1.196/.824/.911/.780seconds respectively over
these600second checks. This measures charged host capture, including its possible
synchronization; it is not an isolated causal GPU-overhead benchmark. The regular
capture alternates population chunks as specified. All actual curves are retained.

## Why B was ineligible

Both B checks stayed under120seconds. Compilation cost75.010/73.712seconds.
They failed the directional derivative sanity check before any actual trial.
Independent offline review confirmed both NPZ hashes against retained receipts.

|Sensitivity high-minus-low finite difference|Case2|Case3|
|---|---:|---:|
|Observed|+1.567160|+.674340|
|Jacobian prediction|−11.262098|−.854624|
|Absolute residual|12.829258|1.528964|
|Worst response residual / tolerance|23919×|910×|

The primal loss/powers returned by base evaluation and derivative execution are
bit-identical. Logged logits reconstruct the requested normalized points to
1.11e−16. On case3, converting the sensitivity Jacobian back to logits matches an
independently retained original Objective gradient with relative L2error7.15e−9.
Case2 differs3.48e−4 with eight deliberately interior-clipped coordinates and
baseline loss shift−7.12e−6. No missing coordinate-normalization factor was found.

The fixed1e−5 normalized probe clips33/32coordinates and shifts its midpoint by
approximately5e−6 from the derivative location. In case2, a reflectivity starting
at normalized1e−12 moves2.87e−6 across the probe interval and dominates the linear
prediction. Measured detector powers outside the four modeled constraints reach
2.25×/298.14×their limits. Modeled power responses also disagree, so adding
detector constraints alone would not cure the failed local model.

These displacements are outside a useful first-order regime. The infinitesimal
correctness of every constraint derivative remains unresolved. Future work can
test shrinking finite-difference scales and boundary-aware coordinates before
trusting an optical direction, with broader constraint coverage. No new probe is
authorized by this diagnosis. This is not a four-hour family rejection.

There is also a separate B telemetry defect: updating an outer probe record with
the inner operator record overwrites its `started` timestamp. The conservation
residuals33.856/53.167microseconds exceed the1e−7second validator tolerance and
caused the allocation's final validation failure. Outer-minus-inner durations
of22.31/20.42milliseconds include persistence; they are a different measurement.
Future source should keep outer/inner timestamps in distinct fields. Frozen
source/raw remain unchanged. Even without this telemetry defect, the genuine
derivative-sanity failure independently denies B readiness.

## Frozen decision

At11:05:29Berlin, before any full endpoint, the recorded decision selected eight
A arms: cases0–3 followed by repeats2,3,0,1 across the four lanes. No short-run
loss selected this alternative, and no B full arm was launched. The full-launch
resource failure and any separately authorized replacement belong in the
[launch record](2026-09-27-sunday-power-launch.md), not this mechanics outcome.
