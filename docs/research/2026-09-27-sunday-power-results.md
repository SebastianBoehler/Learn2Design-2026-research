# Sunday power first-wave results

Historical first-wave/interim record. All runs are now terminal and retained.
The [final raw review](2026-09-27-sunday-final-review.md) supersedes the pending
states below and records the complete outcomes and revised interpretation.

**Four full first attempts completed 0:0; all raw and allocation evidence is retained.**
Cases1/2/3 passed local frozen-source revalidation. Case0 passed on the cluster
but failed strict local reconstruction; its reported endpoint is provisional.
Three repeats have completed and been retained; case0's repeat remains running.
No new resources were launched.

Source: `ffaf0930b9be31c43ecd73ebc80114e17f39d931e73c784b1472aff885b94438`.

## Full four-hour endpoints

Lower feasible loss is better; delta is A minus the retained S control.

|Case|Job|S|A|Delta|Local validation|
|---|---|---:|---:|---:|---|
|0|2919806|0.177908|0.102207|-0.075701|provisional: reconstruction discrepancy|
|1|2919808|0.107397|0.231704|+0.124307|passed|
|2|2919839|0.181263|-0.014090|-0.195353|passed|
|3|2919812|0.169773|0.413481|+0.243708|passed|

Provisional four-case mean: **0.183326**, delta **+0.024240**.
This arithmetic includes provisional case0 and is not a validated panel mean.
The strict analyzer reports missing local validation for case0, all four repeat
endpoints pending, and advancement pending. No promotion or upload is authorized.

All actual scored clocks are14400.93–14401.51seconds; endpoints use only
Objective-admitted evaluations at or before14400seconds. These are full-budget
measurements, not mechanics prefixes.

## Local reconstruction discrepancy

Job2919806 completed0:0 with a source-bound on-cluster validated.json and matching
result hash. Complete local file inventory, byte hashes, controller outcome,
allocation identity and validation-receipt binding pass. The unmodified frozen
validator fails locally at exact proposed-coordinate equality in validate_power.
Diagnostic recomputation finds four differing scalar entries across probes5–8:
maximum absolute difference1.1102230246251565e-16, maximum2ULP. The first failure
is1ULP. This is consistent with host numerical reconstruction differences;
no tolerance override, source edit, raw rewrite or new evaluation was performed.
Do not describe the allocation as failed or promote the provisional endpoint.

[Discrepancy](../../run_data/sunday-power/monitoring/validation-arm-0-discrepancy-20260927.json),
[retention receipt](../../run_data/sunday-power/retention-arm-0.json).

## Mechanism observations

|Case|Probes|Accepted admissions|Charged operator seconds|
|---|---:|---:|---:|
|0|11|3|38.409|
|1|10|8|19.573|
|2|11|2|40.274|
|3|11|9|39.257|

Cases1/3 had eight/nine accepted local admissions but worse four-hour endpoints.
This supports keeping immediate feasible gains separate from whole-policy gain.
The observations do not isolate the cause of divergent trajectories; repeats
remain required by the preregistration, with equal case weighting and no best-run
selection. Case0 mechanism counts remain subject to its local validation caveat.

### Retained trajectory diagnosis

All four A/S initial candidate arrays compare exactly equal after hash-checked
loading. Best-so-far curves already differ before A's first probe in each case;
matching starts alone does not isolate the intervention's causal effect.

- Case2: at160minutes A/S are0.207022/0.201906. A first falls below0.18
  at195.697minutes, below0.1 at198.529minutes, and below0 at224.613minutes.
  Its only two accepted power insertions occurred at35.984/76.867minutes,
  with immediate parent improvements0.010330/0.001593. The late endpoint
  breakthrough is not the immediate size of a power adjustment. Its causal
  ancestry has not been established.
- Case3: S falls below0.3 at78.696minutes and0.2 at95.186minutes; A never
  falls below0.3. Final phase logs show A best/median0.4135/0.4142 versus
  S0.1700/0.4158: S has a successful escape while most chains remain near
  the plateau. Similar A losses suggest concentration in performance, not
  proof of identical physical designs or measured parameter diversity loss.
- Case1: both remain near0.42 through80minutes; by120minutes A/S are
  0.339505/0.182630. The baseline makes a larger subsequent improvement.

The policy inserts a feasible, locally improved child at an existing replacement
site while preserving its parent and the best archive. This still changes which
candidate receives future optimization and resets the destination's moments.
Lost exploration or altered basin access is therefore a plausible explanation,
not a demonstrated cause. Operator work is only0.14–0.28% of the full budget;
its direct cost is small, although timing changes can affect later trajectories.
Wall-clock schedules and numerical trajectory sensitivity also remain possible.

[Reproducible read-only diagnostic](../../run_data/sunday-power/diagnostics/first_wave_trajectories.py),
[raw-bound summary](../../run_data/sunday-power/diagnostics/first-wave-trajectories.json),
[trajectory figure](../../run_data/sunday-power/diagnostics/first-wave-trajectories.png).

## Second wave

At19:24, jobs2919807/2919809/2919813 had completed0:0. All three raw sets,
logs, controller outcomes and terminal accounting are now retained. Fourteen
of15 allocations are retained; only2919840 remains running.

|Case|Repeat loss|Delta versus S|Local validation|
|---|---:|---:|---|
|0|pending|—|job2919840 running at19:24|
|1|0.128092|+0.020694|passed|
|2|0.185431|+0.004168|passed|
|3|0.409549|+0.239776|provisional: exact reconstruction discrepancy|

Case3 repeat's frozen local validator fails proposed-coordinate equality.
Independent reconstruction finds one differing scalar at each of probes2/9,
both1ULP, maximum absolute1.1102230246251565e-16. All raw hashes, full inventory,
controller outcome and on-cluster validation-receipt binding pass. No tolerance
override or source/raw change was made; this endpoint is excluded from the
strict aggregate. [Diagnostic](../../run_data/sunday-power/monitoring/validation-arm-5-discrepancy-20260927.json).

Five endpoints are locally validated: first attempts cases1/2/3 and repeats
cases1/2. Both panels remain incomplete: first lacks case0 validation; second
lacks case3 validation and case0's pending endpoint. Case1's validated repeat
mean is0.179898 (delta+0.072501); case2's is0.085671 (delta−0.095593).
Case2's repeat did not reproduce the initial−0.014090 breakthrough, demonstrating
complete-policy variability on this reused case. S has only one retained control
per case, so these repeats do not estimate S variability or isolate A's cause.
No full-panel decision or promotion follows from these partial results.

[Repeat checkpoint and receipts](../../run_data/sunday-power/monitoring/second-wave-checkpoint-20260927-1728.json),
[frozen-source analysis](../../run_data/sunday-power/monitoring/second-wave-analysis-20260927-1728.json).

|Case repeat|Job|Observed scored start Berlin|Nominal scored end Berlin|
|---|---|---|---|
|2|2919807|15:15:40|19:15:40|
|3|2919809|15:15:20|19:15:20|
|0|2919840|15:29:38|19:29:38|
|1|2919813|15:16:11|19:16:11|

Finalization and retention follow the scored endpoint; times are not completion
guarantees. The30minute heartbeat continues. Original infrastructure failures
2919810/2919811 remain preserved separately from approved replacements.

## Evidence

- [First-wave checkpoint](../../run_data/sunday-power/monitoring/first-wave-checkpoint-20260927.json)
- [Scheduler observation](../../run_data/sunday-power/monitoring/heartbeat-20260927-132520.json)
- [Frozen-source first-wave analysis](../../run_data/sunday-power/monitoring/first-wave-analysis-20260927-1329.json)
- [Current derived comparison](../../run_data/sunday-power/derived/summary.md)
- [Launch and approved registrations](2026-09-27-sunday-power-launch.md)
