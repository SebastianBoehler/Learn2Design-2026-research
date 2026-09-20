# September19 thread retrospective: stop optimizing the diagnostic

Scope: this task's September13–19 research and EXP121–123 campaigns, placed
against the [001–120 synthesis](2026-09-13-all-history-synthesis.md).
Report/receipt review, not independent revalidation of every historical run.
STATUS.md controls current operations; frozen raw bytes override this narrative.

## Bottom line

We have evidence for useful initialization and correction-clock interventions,
but not a generally superior replacement for the complete attributed native
method. The last two candidates failed against that reference. Numerical
amplification is real in inspected traces; reducing a sensitivity diagnostic
did not improve endpoint mean. Another small refinement-learning-rate sweep
is not the evidence-ranked default. Revisit search coverage and useful basin
selection, with a small baseline/variance check rather than an entire stability
campaign. These are research priorities, not authorization to launch.

## What this task actually established

|Experiment|Executed evidence|Conclusion and unlaunched work|
|---|---|---|
|121 selected probe allocation|30 arms, 18 full4h reference arms; candidate passed mechanics but failed45min selection|Candidate C never reached4h; reject tested allocation/horizon, not every scheduler|
|121 fixed-refinement references|R/N means −.0838424/.1593235 on401/402/403; R/S .1271231/.2423126 on401/402/404|Useful fresh evidence, but distinct panels;402repeat range .466881 defeats a deterministic-seed interpretation|
|122 native clocks after refinement|20 arms,16 full4h; fresh405/406 F/R/N/S means .078731/.035029/−.002461/.217032|F beats213 but loses to native and mixed refinement; failed development,407never launched|
|123 gentler refinement|Two diagnostic arms and18 full4h arms; sensitivity gate passed,408/409 development failed|D worse than all three controls overall;410never launched; normal scientific stop, not infrastructure failure|

Receipts: `run_data/exp121/observation-20260915-122748.json`,
`run_data/exp122/observation-20260916-223452.json`,
`run_data/exp123/compact-20260919-092652.json`.
See [121 context](2026-09-15-exp121-context-and-exp122.md),
[122 retrospective](2026-09-17-exp122-retrospective.md), and
[numerical review](2026-09-17-exp122-numerical-review.md).
The older122retrospective's missing-gradient-data statement was superseded by
the subsequent numerical review; retain the original as a dated record.

### EXP123 endpoint, every repeat included

D halves only refinement lr .2→.1, restoring main lr .2; R is original fixed
64×24 refinement with mixed clocks; N is native; S is submission213.
Average replicates within topology, then weight topologies equally.

|Topology|D (4 repeats)|N (2)|R (1)|S (1)|D−N|
|---|---:|---:|---:|---:|---:|
|408|.1993317094|.1220784868|.1632344880|.1621905991|+.0772532226|
|409|−.4810545770|−.4705552598|−.4580508361|−.4859802671|−.0104993172|
|Mean|−.1408614338|−.1742383865|−.1474081741|−.1618948340|+.0333769527|

D−R=+.0065467402; D−S=+.0210334002. Negative signed losses are valid;
minimize expected signed loss, not absolute distance to zero. These two cases
do not estimate the whole hidden distribution precisely. R/S single runs give
no within-topology stability estimate. On408, N range .396836 and D range
.095277; the first two close D repeats were misleading about later variation.
The final summary's `incomplete panel` is the unadmitted410extension, not a
missing408/409development result.

### Numerical evidence and limits

Sixteen selected EXP122 NPZ files passed local file and all-array SHA checks.
Initial inputs match; first-gradient relative differences ~1e−16–1e−15 precede
~1.66e−12 first-update differences. Seven sign flips are below3e−19, far below
Adam epsilon1e−8. No large first-step numerical defect was established.
Later amplification is observed; its endpoint contribution remains unproven.

EXP123 perturbed a first gradient in a deterministic direction at the measured
relative scale, not the historical discrepancy direction. R response/noise
.112246/.094165 and D .055536/.034436 pass the heuristic gate but are noisy.
That is neither clean causal identification nor a performance gain. Diagnostic
robustness can trade away productive movement into better basins.

## Historical interpretation, not recency bias

- Complete public-native reproduction explains most improvement over submission48
  (092–105); keeping that reference prevents misattributing inherited gains.
- Archive/reset interventions helped earlier baselines, but transfer depended on
  state, timing and horizon. Mixed clocks109 and112 are distinct positive panels;
 107all-reset and113survivor-history are meaningful negatives, not contradictions.
- Fixed refinement118 won fresh397/399 against213, second win tiny;120released
  mean .217568 versus published rank4 .179759 is not hardware-matched superiority.
  Six wins out of ten did not offset large3/8/10deficits. Deep64 tied; wide128 lost.
- Learned priors/action selectors, geometric proxies and early polishing often
  failed downstream attribution or longer-horizon tests. More labels or novelty
  alone do not change their evaluation-cost and transfer constraints.
- BFGS relay082 lost three full-budget comparisons; numerical variability already
  appeared in081 and074/075. Neither family should be rediscovered as new here.
- Donor coherence103 was unlaunched, not refuted. Response-space diversity is
  distinct from failed logit-distance diversity only if the descriptor genuinely
  identifies different useful physical responses at low cost.

Follow the synthesis's001–062,063–091,092–105inventories for source caveats,
infrastructure failures and unrun cases. The catalog and PAPER are not a census.

## Reasoning retrospective

**Worked:** full4h native/213 comparisons; fixed prospective gates; preserving
all repeats; timed equal-work controls; finite on-cluster progression without
laptop access; targeted hash-checked arrays instead of causal claims from hashes.

**Repair:** weak-baseline anchoring; treating short screens as endpoint evidence;
assuming candidate-only replication proves control stability; interpreting tiny
gradient sign changes as large updates; treating sensitivity improvement as the
goal; chasing repeated monitoring instead of obtaining discriminating evidence.

**Operational repair:** successful interactive MFA did not imply the observer
used the same multiplexed socket. Explicit `~/.ssh/galvani-codex.sock` worked.
Compact receipts can succeed while the full observer times out. Never infer
scientific failure from SSH failure or call a partial archive complete.

## Next scientific questions, before choosing a candidate

1. How much apparent method gain survives balanced native repeats, lane swaps,
   identical work and full-clock endpoints? Keep this check small and decisive.
2. Does intact donor joint structure buy useful basins beyond marginal coverage?
   Reopen103only with equal donor counts, jitter, screening and wall-clock costs.
3. Can response-space selection avoid redundant starts without an expensive new
   surrogate? First verify API access and cheap descriptor value; compare against
   uniform selection and native selection at equal total work.
4. Are remaining public deficits trajectory/throughput dependent rather than
   initialization failures? Public3/8/10are diagnosis only, never fresh validation.

Reject generic optimizer menus. Literature should challenge these priorities,
not simply justify them. Surrogates need acquisition/training amortization against
our exact batched gradients, not against another paper's finite-difference CPU.

## Closure and review boundary

No successor jobs or portal mutation were performed by this retrospective.
Submission213 remains unchanged; no verified official Round2score is claimed.
All118/120/121/122/123local raw/source/array/accounting closures remain pending.
Elapsed science allocation:121=80.287222,122=66.448333,123=74.272778GPUh;
these computed amounts are not assertions that ledger debits were made.
Retain reservations until exact once-only closure and retain all frozen roots.

Read-only scoped code inspection: gentle_refinement gates, coordinator, observer
and preregistration. No findings meeting the introduced-defect standard.
This is not a complete thread-diff review: Apple Git is blocked by an unaccepted
Xcode license; no legal acceptance, code edits or new test run was performed.
Previously reported129prelaunch tests are historical, not rerun here.

```yaml
simplify_and_harden:
  version: "0.1.0"
  task_id: "01a09a2f-6f87-7ba1-b92e-74c318061861"
  execution: {mode: interactive, mode_source: auto_detected, human_present: true}
  scope:
    files_reviewed: [lab/gentle_refinement/gates.py, lab/gentle_refinement/coordinator.py, lab/gentle_refinement/observe.py, lab/gentle_refinement/preregistration.md]
    original_diff_lines: null
    additional_changes_lines: 0
    budget_exceeded: false
  simplify: {applied: [], flagged: [], cosmetic_applied: []}
  harden: {applied: [], flagged_critical: [], flagged_advisory: []}
  residual_risks: [full_diff_unavailable, full_raw_closure_pending, observer_transport_timeout]
```

Continue from the [fresh-task handoff](2026-09-19-next-thread-handoff.md).
