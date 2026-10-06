# GADE qualification and first science — October 5, 2026

At 22:55:23 Berlin, the source-bound observer confirms manager 2944159 and
GPU 2944161 RUNNING. Infrastructure 2944160 remains COMPLETED 0:0, 10 GPU seconds.
GADE-Q passed its unchanged frozen validator on the cluster. GADE-S1 actually
scored-started at **22:30:48.468898 Berlin**. No full GADE science endpoint exists.
Original W4 manager 2937161 remains PENDING for October 6 at 00:00 Berlin;
no original W4 GPU IDs exist yet. Original progress remains 48/64 full arms.

## Qualification evidence and its limit

GADE-Q completed 600.470443964 scored seconds, with a participant return at
600.330860615 scored seconds. The exact raw reconstruction gives feasible loss
**1.414575775735911**, best at 8.192386150 scored seconds. There are 4816 admitted
value samples, 3014 feasible, zero excluded late samples and zero derivative
placeholders. This is qualification evidence, not a four-hour performance result.

The method completed four differential generations, 16 proposals and two measured
merit-improving admissions. Its remote frozen validator verifies 203 local
transitions, four proposal batches, four selection batches, 64 child updates and
134 parent continuations. It records 1188 gradient calls. Admissions concern the
feasible-first merit policy; they do not establish two feasible endpoint gains.
The mechanism executed, but its benefit and component causality remain unproven.

All 259 transferred qualification/control/runtime/driver files hash-match, totaling
41614449 bytes. Of these, 226 completed science/driver files also hash-match the
stable retained-v1 reconstruction. All 114 frozen/retained source files remain
unchanged. The separate 35-file runtime snapshot verifies Q and S1 actual A100,
four-CPU, 32GiB-request environment, source/package/runtime clocks and zero entry
evaluations. Earlier 28/32/33-file snapshots remain preserved.

**Strict local bitwise method replay is not validated.** The original Mac replay
rejected the initial merit array. The first discrepancy is 5.551115123125783e-17.
The Mac uses ARM/NumPy 2.5.2; the cluster records Linux x86/NumPy 2.4.6. A new
read-only local Linux x86 container with NumPy 2.4.6 also rejected a physical-to-chart
gradient array. Matching the version and architecture alone did not restore bitwise
identity. The exact cause of the arithmetic differences remains unresolved.

A separate diagnostic reruns the unchanged frozen validator with an explicitly
bounded floating comparison: at most 64 binary64 epsilons times max(1, magnitude).
Boolean, integer, shape and nonfinite comparisons remain exact. It completes all
203 transitions and reproduces the same four selections and two admissions.
There are 278 non-bitwise floating comparisons; their largest absolute difference
is 8.881784197001252e-16, largest observed distance 32 representable float steps.
The endpoint, raw samples, source and file hashes remain exact. This diagnostic
supports numerical agreement; it does **not** replace the frozen exact replay gate.

The first retention one-shot stopped before producing its success receipt.
Its snapshot, captured local errors, later transfer verification, local Linux
container and numerical diagnostics are all preserved separately. No remote
scientific retry, scheduler mutation, Objective call for analysis or execution-source
edit occurred. Healthy released jobs continue under their original frozen gates.

## First science and schedule

GADE-S1 uses original W1L1: topology seed 517768070, optimizer seed 303001,
public base `ca1c46456dbe88826ec32d86f3c066ff5e72dde5c62d71f2239077b70461eaf9`.
Its full 14400-second horizon projects to October 6 at 02:30:48.468898 Berlin.
That is a projection, not a return or validation. S2–S9 remain unstarted.
All nine science arms use GADE and retained exact historical N controls.
Known outcomes and different allocation dates prevent fresh-generalization claims.

Own GPU hard end remains October 7 at 16:54:15 Berlin; absolute science/validation
bound is 19:15 and human retention cutoff is 20:00. Earlier actual allocation caps
still govern admission. Original W4 science/retention bounds remain 23:14:59/23:59:59.
The heartbeat stays ACTIVE independently for both campaigns. No replacement,
rescheduling, truncation, extension, cancellation, submission upload or cleanup.

- [GADE exact observation](../../../run_data/gade-20261005/observations/heartbeat-20261005T2055.json)
- [Original exact observation](../../../run_data/october3-20261003/corrected-v3/observations/heartbeat-20261005T2055.json)
- [Qualification transfer hashes and remote validation](../../../run_data/gade-20261005/qualification-transfer-verification-20261005T2058.json)
- [Own runtime retention](../../../run_data/gade-20261005/science-runtime-retention-20261005T2059/receipt.json)
- [Original Mac exact replay rejection](../../../run_data/gade-20261005/qualification-frozen-validator-diagnostic-20261005T2057.json)
- [Local Linux exact replay rejection](../../../run_data/gade-20261005/qualification-linux-replay-20261005T2059.json)
- [Bounded numerical diagnostic](../../../run_data/gade-20261005/qualification-numerical-portability-epsilon-20261005T2101.json)
- [Frozen design](gradient-de-lane-20261005.md)
- [Launch and allocation timetable](gradient-de-launch-20261005.md)
