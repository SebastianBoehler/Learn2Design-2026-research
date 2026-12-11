# EXP122 retrospective: useful initialization versus fragile trajectories

**Correction (2026-12-11).** The later numerical audit checked the retained first-two-gradient arrays on both lanes for blocks 2 and 3. Those arrays support a prefix comparison. The cause of the endpoint spread remains unresolved. [Numerical review](2026-09-17-exp122-numerical-review.md)

Scope: source-bound worker/gate receipts, targeted code inspection and historical
reports. Not independent revalidation of every raw result or retained array.
Primary receipt: `run_data/exp122/observation-20260916-223452.json`.
Historical context: [001–120 synthesis](2026-09-13-all-history-synthesis.md),
[121 diagnosis](2026-09-15-exp121-context-and-exp122.md).

## Results and what changed

| Topology | F, mean of three | R, one run | N, one run | S213, one run |
|---|---:|---:|---:|---:|
|405|0.252254|0.276110|0.161732|0.289473|
|406|-0.094792|-0.206053|-0.166654|0.144591|
|Equal-topology mean|0.078731|0.035029|-0.002461|0.217032|

F is fixed refinement followed by native clocks; R uses mixed clocks.
N is the complete attributed native method; S is submission213 without refinement.
F beats S on both topology means but loses to N on both. It beats R on405,
loses more on406. Thus the native-clock intervention failed its development gate.
All20executed arms completed;16were4h.407was unlaunched, not a negative result.
The controller stopped safely after66.448333science GPUh; no upload occurred.

Native's near-zero two-case mean is not evidence of a near-zero population mean:
positive405 and negative406 compensate. This is nevertheless the right objective,
not a requirement that every topology have zero loss.

## Repeatability and causal limits

R402 repeats: -0.028419,0.173777. F402:0.167941,0.176154.
F405:0.227492,0.282110,0.247160; F406:0.085910,-0.213544,-0.156742.
Native and S were not equivalently replicated on405/406. We measured F's
variability more thoroughly, not proof that only our modifications are variable.
The tiny F402spread did not predict small spread on the fresh panel.

Recorded array identities locate a discrepancy at the first refinement gradient:
same inputs and losses, different gradient bytes, then different next inputs.
`lab/refinement_clock/telemetry.py` captures actual array-byte hashes, not merely
NPZ container hashes. However, magnitude, sign changes, finiteness and numerical
cause have not been independently checked from the retained arrays locally.
No gradient-prefix NPZ files were found in the local EXP122 tree during this review.
GPU reductions/compiler choices are hypotheses, not a verified diagnosis.

`lab/probe_allocation/variants.py` uses24Adam refinement evaluations on64designs,
lr0.2, fresh moments, global per-design norm clipping and best-visited retention.
The final update is not evaluated within refinement; retain that convention in
comparisons rather than quietly adding evaluations. Reducing the step multiplier
may preserve starting basins, but may equally under-explore. It does not fix
the evaluator or guarantee reproducibility. Clipping gradients before Adam does
not itself impose a bound on the resulting parameter displacement.

## What we got right

- Full4h, native and submitted reference arms exposed misleading partial wins.
- Retaining all candidate repeats prevented selecting the lucky negative406run.
- Finite on-cluster control survived loss of observer connectivity and stopped
  without filling remaining capacity with uninformative siblings.
- First-gradient telemetry narrowed the origin beyond throughput speculation.

## Reasoning to repair

- The hypothesis was legitimate, but changing main clocks cannot address a
  discrepancy that precedes those clocks. Do not describe F as a stability fix.
- Two fresh topologies and unequal replication cannot settle expected superiority.
  A repeat-range gate measures practical readiness, not statistical significance.
- The0.05range rule correctly failed under its frozen contract, but a future
  study should not confuse a maximum range with uncertainty in an expected mean.
- More monitoring did not resolve numerical cause: retrieve a small, hash-checked
  diagnostic subset instead of repeatedly discussing hashes without magnitudes.
- Mixed clocks/refinement helped earlier distinct panels.122weakens universal
  claims but does not erase109/112/118/121or merge their unmatched panels.
-121selection failed at45min, not4h;120depth/breadth negatives are specific.
 103donor-coherence remains unexecuted. No new signal rehabilitates BFGS or logit
 diversity. Prior081sensitivity makes another undiagnosed sweep low-information.

## Ranked next decisions

1. Quantify existing gradient discrepancies and independently test native repeats.
   This is a prerequisite to attributing instability to refinement.
2. Conditional candidate: halve only refinement's update multiplier,0.2to0.1,
   keeping64x24 and mixed main clocks. Test preservation of useful starting basins
   without doubling work, adding a surrogate, or changing the main optimizer.
3. If no meaningful refinement sensitivity is demonstrated, stop this branch.
   Reconsider donor coherence/response-space diversity only through a separately
   frozen mechanism proposal; neither is an automatic fallback in this campaign.

This is a modest falsifiable performance hypothesis, not a near-zero forecast.
[Exact proposed two-lane schedule](2026-09-17-next-48h-proposal.md).
