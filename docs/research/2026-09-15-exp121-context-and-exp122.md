# EXP121 context and next48hours

## Findings and targeted diagnosis

`run_data/exp121/observation-20260915-122748.json`:30arms completed;18were4h,
12short diagnostics. Cpassed equal-work mechanics but failed45min selection:
mean C-minus-R+0.0041694; C-minus-uniform-0.0031737short of required-0.01.
No C4h test ran. Its10min gain does not establish endpoint value.
Reference R/N on401/402/403 means-0.0838424/0.1593235; R/S on401/402/404
means0.1271231/0.2423126. Different panels, not one matched four-case mean.
Independent optimizer401R-minus-S=-0.0001491is essentially tied.
402Rrepeat spread0.4668807; public3spread0.0540695failed calibration.

`run_data/exp121/repeat-review-20260915.json` extracts raw fields from10/b,
11/b,6/b,7/a after checking each raw SHA against its validated receipt remotely.
This is targeted inspection, not all-campaign independent local validation.
Within repeat pairs, source/base/optimizer and complete screen-array identities
match; selected starts differ. On402the64pre-refinement input/merit hashes match,
while post-refinement arrays differ.136456versus136384evaluations differ only
72points(about0.053%). A throughput-only explanation is inadequate: divergence
already exists before main selection/kicks. Later clock-dependent schedules and
step-indexed donor randomness can amplify it. Initial numerical cause is unknown.
The [JAX FAQ](https://docs.jax.dev/en/latest/faq.html#jit-changes-the-exact-numerics-of-outputs)
documents compiler-dependent floating-point changes: plausible context, not proof
of this cause. Next runs retain fixed-work input/gradient prefixes to locate it.

## Historical context

See [all-history synthesis](2026-09-13-all-history-synthesis.md) and its001–120
inventories. Complete attributed native code explains most gains over48.
Mixed clocks helped small109/112panels; all-reset107and survivor-history113failed.
Refinement118/120improved initialization, but increased depth/breadth did not.
120released mean0.217568still lagged published rank4mean0.179759with hardware,
artifact/base and raw-validation caveats.121adds fresh evidence while repeating
081/074/075's warning that seeds do not ensure identical trajectories.
Do not infer a near-zero unseen-topology mean from a lucky negative402endpoint.

## Ranked next actions

1. Missing refinement x clock interaction: Fuses native correction clocks after
   unchanged fixed refinement. F/Risolates that factor; N/Sanchor public/current
   submission value. Existing individually useful mechanisms need not combine.
2. Parallel same-seed repeats and equal-work gradient diagnostics distinguish
   initialization sensitivity from later wall-clock/event amplification.
3. Only if full4h405/406mean gates pass, spend on407; average F's three repeats
   per topology rather than selecting its best run. No cosmetic fallback arm.

Fmay fail: mixed clocks may remain the better hedge, and early refinement
sensitivity precedes the changed clocks. Fis not claimed to fix that sensitivity.
If Ffails, retain R/213and investigate refinement step-size/numerical stability
before any separately authorized successor. More BFGS, wider populations,
current-merit or logit-diversity siblings lack changed-mechanism evidence.
103donor-coherence control remains unrun, not negative. Response-space diversity
and learned allocation need cheap features and net wall-clock value first.

## Autonomous schedule

[Exact13-block schedule, seeds and gates](../../lab/refinement_clock/preregistration.md).
Four10min arms plus22four-hour arms on positive path:88.666667scoredGPUh within
95.916667allocatedGPUh. Start ASAP once prepared/queued. Planning example
T0=September15,21:00CEST /September16,03:00Shanghai (rounded scheduler estimate)
gives maximum end September17,20:55CEST /September18,02:55Shanghai;
actual allocation timestamps supersede this example and queue delays add time.
After diagnostics and paired repeats, six4hblocks test405/406; only a passing
gate admits three more4hblocks on407. No internet or heartbeat admission needed.

No upload.118/120/121raw validation/accounting remain separate obligations.
Small SSHsuccess is not proof that large evidence downloads are now reliable.

## Dispatch receipt

Smoke2883666 passed0:0; science2883667queued for resources after smoke.
Source0cd1d505c65f934d53f4c6a035cd80680ce2997ad35097ecd7600c7f84971a95.
127prelaunch tests passed. Local preparation/run pointer underrun_data/exp122;
latest dispatch observation20260915-125159.json. No scored result yet.
No heartbeat or user check-in required for resource admission and gated execution.
