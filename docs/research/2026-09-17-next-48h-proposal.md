# Next48h proposal: diagnose first, test conservative refinement second

Originally proposal only; user subsequently authorized launch September17.
Execution details are frozen in ../../lab/gentle_refinement/preregistration.md.
No portal mutation authorized. Live dispatch state is recorded in STATUS.md.
[Retrospective and evidence limits](2026-09-17-exp122-retrospective.md).

## Hypothesis and exact arms

D: fixed64x24 refinement with update multiplier0.1instead of0.2; all subsequent
main-search settings, including mixed8+8correction clocks and lr0.2, remain R.
R: existing fixed refinement0.2plus mixed clocks. N: complete attributed native.
S: exact submitted213. No new donor data, width, schedule or state-reset changes.
Same1024screen,16selected,1536refinement points,chunk8,float64,A10040GB,
pinned evaluator/runtime and nominal14400s schedule. All setup that is
instance-dependent and all diagnostic observation costs count in scored timing.
Equal points do not imply equal runtime; record both and compare full4h endpoints.

D is not selected because low learning rate is generally better. It isolates
whether aggressive refinement displaces useful starts under observed sensitivity.
It is conditional on the diagnosis below; no automatic optimizer sweep.

## Before submission: no GPU research spend

- Preserve122and older roots/reservations. Obtain the exact terminal receipts.
- Retrieve only gradient-prefix1/2 and refinement/selected-start arrays for
  122block2a/b and3a/b, resumably with bounded transfer time. Check file SHA and
  every array hash against the retained validation receipts before numerical use.
  If transfer fails, record partial bytes and stop preparation, not bulk retries.
- Compare candidate/loss equality, nonfinite counts, max absolute gradient error,
  relativeL2 error with zero-norm handling, and sign flips separately from near-zero
  entries. Compare first-update displacement, later retained starts and selection.
  Do not call rounding a defect solely because hashes differ.
- Source-audit hidden state, clipping, penalty-gradient semantics and wrapper order.
  A large unexplained error or contract mismatch blocks science pending diagnosis.
- Implement future-only D and diagnostic replay; test that only the refinement
  multiplier changes, main lr stays0.2, all incumbents are retained and evaluations
  remain1536. Test gates/budgets/fail-closed controller before freezing source.
- Provisional fresh topology seeds408/409/410; optimizer/proposal160101/160102/160103.
  A narrow local protocol search found no408–410assignment, NOT an all-history
  freshness audit. Scan all retained campaign inventories/manifests and metadata,
  check reconstructed base/topology against prior work and donor corpus at zero
  Objective evaluations. Any collision stops; no substitute seed at runtime.
 407stays unused; confirmation1000001–1000005remain reserved.

## First hour: bounded mechanism experiment on reused406

Two lanes, at most3600s each, no scientific endpoint claim. Native and R replay
use optimizer150102; D uses the same starts and seeds. Record independent process
and GPU identities. No JAX/evaluator computation on the login node.

1. Identical retained initial candidates: repeat the same gradient evaluation
   twice per process, then across lanes. Measure discrepancies, not just hashes.
2. Run fixed24-step R and D refinements on identical starting arrays. Repeat with
   one common deterministic perturbation whose relative norm equals the measured
   cross-run gradient discrepancy; do not invent a favorable perturbation scale.
   This is a sensitivity probe, not proof of the original causal mechanism.
3. Log all24step displacements, finite/feasible fractions, best merit, resulting
   selected-start identities and stage time. Include unperturbed repeat variation.

Advance only if contracts pass; all gradients are finite; R exhibits measurable
output amplification above unperturbed replay spread; D reduces terminal
perturbation-induced RMS displacement by>=25%; D retains at least as many feasible
best candidates as R; and D stage-time/R<=1.10. These are prospective heuristic
mechanism thresholds, not significance tests or short-loss performance gates.
If unresolved numerical defect, no amplification, ineffective D, or diagnostic
cannot finish within1h: stop allocation. No substitute candidate or retry.

## Two-lane schedule: relative scored windows

N/N406 is a diagnostic repeat, not fresh confirmation. All later rows are4h.
Candidate replicate means use every D result per topology, never the best run.
N has two independent runs per fresh topology; R/S one each on408/409.
Same optimizer/proposal seed within a topology; independent processes per arm.

|Hours from diagnostic start|Lane A|Lane B|Topology|Optimizer/proposal|
|---|---|---|---|---|
|0–1|Mechanism replay|Matched replay|406 reused|150102|
|1–5|N|N|406 reused|150102|
|5–9|D|N|408 provisional fresh|160101|
|9–13|N|D|408|160101|
|13–17|D|R|408|160101|
|17–21|S|D|408|160101|
|21–25|N|D|409 provisional fresh|160102|
|25–29|D|N|409|160102|
|29–33|R|D|409|160102|
|33–37|D|S|409|160102|
|37–41,conditional|D|N|410 provisional fresh|160103|
|41–45,conditional|N|D|410|160103|

No science stop from N/N406range alone: it estimates baseline variability and
changes interpretation, not candidate selection. Contract failures always stop.
Four D repeats per408/409and two per410 are not independent topology samples.
Primary native comparisons use equal topology weighting, not pooled run weighting.
R/S comparisons cover408/409only; do not claim a three-case factorial panel.

## Development and final decisions

After hour37, average all four D and both N runs within each408/409.
Admit410only if mean(D-N)<=-0.02, mean(D-R)<=0, mean(D-S)<=0 and maximum
per-topology D-N harm<=0.10. Missing/nonfinite rows fail. Two-case thresholds are
engineering screening rules, not statistical proof. No short-horizon loss gate.
Failure stops and leaves capacity unused. No switched method or replacement case.

Final promising-mechanism label requires equal-topology mean(D-N)<=-0.02 across
408/409/410, every leave-one-topology-out D-N mean<=0, maximum harm<=0.10,
and the408/409R/S conditions above. Report all repeat ranges and means plus
contemporaneous lane-pair differences; do not inherit122's0.05range gate as a
claim about expected performance. Historical122verdict stays unchanged.
If changing one candidate replicate to another observed replicate reverses the
overall native-comparison sign, label repeat-sensitive/inconclusive even when
the arithmetic mean passes; no submission readiness claim. No automatic upload.
Positive: propose an independent larger panel/optimizer-seed confirmation later.
Negative: reject this multiplier at4h; do not infer all refinement is useless.

## Wall clock and offline execution

One2GPU47h55 allocation plus5min1GPU infrastructure smoke: cap95.916667GPUh.
Eleven4h blocks=88scoredGPUh; diagnostic allowance2GPUh; total<=90GPUh.
Remaining5.916667allocatedGPUh covers setup/transitions/smoke. Admit a block
only if its full budget plus1500s remains; never silently shorten4h to fit.
Prelaunch engineering, transfer and queue time are outside this48h allocation
window and must be reported, not hidden in a promised start time.

Planning assumption: allocation starts September17,10:00CEST /16:00Shanghai.
At zero setup/transition overhead: diagnostic ends11:00/17:00; N repeats end
15:00/21:00;408panel ends September18,07:00/13:00;409panel ends23:00 /
September19,05:00;410extension ends September19,07:00/13:00.
Hard allocation end September19,09:55CEST /15:55Shanghai. Actual starts replace
this illustration; queue delay shifts the entire schedule, overhead shifts stages.

Use existing held-submit identity controller and durable finite on-cluster gates.
Exact Galvani/user/account/QOS contract applies. No heartbeat, internet or laptop
needed for progression. Monitoring observes only. Runtime failure stops without
retry; no successors, cleanup, extra GPUs or portal changes. Preserve raw arrays,
event traces, source/base/runtime hashes and exact once-only terminal accounting.
