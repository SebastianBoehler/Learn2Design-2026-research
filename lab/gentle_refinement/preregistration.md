# EXP123: refinement-only step multiplier, conditional autonomous campaign

User authorized launch September17 after the next48h proposal. No upload authority.
This is a future-only implementation; completed118/120/121/122sources stay frozen.
Exact scope: SSH mlcloud-galvani, cluster galvani, user gfh527, account gehler,
partition a100-galvani, QOS normal. One2GPU47h55 science allocation plus one1GPU
5min infrastructure smoke, at most95.916667allocatedGPUh. Preserve all roots.

## Prior evidence and changed condition

EXP122 F failed against both native N and mixed-refinement R on fresh405/406,
despite beating submission213 S. Do not revive F or select its best repeat.
The new candidate D changes R's refinement learning rate0.2to0.1 only, restores
main lr0.2, and retains mixed correction clocks. N and S are unchanged recipes.
Candidate selection is conditional on an explicit sensitivity mechanism gate.

Local numerical review validates16 NPZs (four files per block2/3 lanea/b),
file SHA and every array-byte SHA, against retained EXP122 receipts. Selected
start metadata was retrieved only after checking each remote result SHA against
the existing receipt. This does not close the whole historical campaign.
See run_data/exp122/gradient-review/numerical-review.json and
docs/research/2026-09-17-exp122-numerical-review.md.

Initial candidates match exactly. First gradient relativeL2 differences are
9.101354060983584e-17 and1.0157683625691196e-15. The first Adam update's maximum
difference1.66389e-12 agrees closely with retained second-call candidate
difference1.66356e-12. Second-gradient sign flips occur only below3e-19;
there is no meaningful sign reversal above the1e-8Adam epsilon. No large initial
contract discrepancy was found in these pairs. Amplification is measurable;
its causal contribution to endpoint variance is still unproven.

## Numerical replay before endpoint science

Reused topology406, optimizer/proposal150102. Lanea R, laneb D. Each process
uses the normal1024screen, float64, chunk8,64candidate/24step refinement,
fresh moments and best-visited retention. Nominal evaluator budget14400s;
diagnostic timed stop3600s. No main search runs in this block.
Both lanes perform three refinements from their identical initial screen arrays:
two unperturbed replays and one first-gradient-perturbed replay. First gradients
from the first two replays are retained for numerical comparison, within and
across processes. Input candidate and merit hashes must match across all replays.

Perturbation: deterministic flattened alternating-/+ signs, scaled to relative
L2 norm1.0157683625691196e-15, the larger measured first-gradient discrepancy.
This is not the original error direction and is not a causal reproduction.
Record actual post-rounding perturbation norm; zero effective perturbation fails.
Both methods use the same direction and relative scale, not a tuned favorable
direction. Store all24positions, per-step finite/feasible counts and best merit,
best64positions/merits and exact16selected starts using the native selection rule.
Three additional64point evaluations measure retained-candidate feasibility;
these diagnostic-only costs, array serialization and screen time are timed.

Noise = RMS(best64repeat1-best64repeat0). Response = RMS(perturbed-best64repeat0).
Advance only if all gradients finite, matching initial arrays,24calls/1536points
per refinement, diagnostic<=3600s, Rresponse>Rnoise and>0, Dresponse<=0.75Rresponse,
minimumDfeasible>=minimumRfeasible across replays, and meanDstage/meanRstage<=1.10.
These are heuristic screening thresholds, not significance or endpoint tests.
Any failure stops the entire campaign; no alternate method, retry or filler work.

## Exact endpoint schedule

All endpoint arms use14400scored seconds, identical nominal schedule and telemetry.
Same seed does not imply deterministic GPU trajectories. Repeats are separate
processes; swaps distribute methods across the two allocated GPUs.

|Block|Lanea|Laneb|Topology|Optimizer/proposal|Max scored hours|
|---|---|---|---|---|---|
|0|R replay|D replay|406 reused|150102|1|
|1|N|N|406 reused|150102|4|
|2|D|N|408|160101|4|
|3|N|D|408|160101|4|
|4|D|R|408|160101|4|
|5|S|D|408|160101|4|
|6|N|D|409|160102|4|
|7|D|N|409|160102|4|
|8|R|D|409|160102|4|
|9|D|S|409|160102|4|
|10 conditional|D|N|410|160103|4|
|11 conditional|N|D|410|160103|4|

Prior-use audit freezes local uncompressed historical JSON source hashes,
topology/base hashes and seed matches. It does not claim to read missing archives.
Before scoring reconstruct408–410with zero evaluator calls; reject historical
base/topology or donor-corpus collisions and duplicate bases. No runtime seed
substitution.407and reserved1000001–1000005remain unused.

Native406repeat range changes interpretation but does not trigger scientific stop.
After block9 average every replicate within topology, then weight408/409equally.
Admit410only if meanD-N<=-0.02,meanD-R<=0,meanD-S<=0,max topologyD-N<=0.10.
Missing/nonfinite arms fail. No early-loss screening. No asymmetric best selection.
Final label requires all development conditions, three-topology meanD-N<=-0.02,
all leave-one-topology-out means<=0,max harm<=0.10, and no sign reversal by
replacing one D replicate with another observed D replicate of that topology.
Report repeat ranges and all arms. Never claim three-topology R/S confirmation.
Positive results justify further confirmation, not automatic submission.

## Execution and failures

The versioned controller advances without laptop/heartbeat admission. Setup uses
pinned runtime from protocol.py; source/package/runtime/base/probe checks precede
evaluations. Unknown failure ends the allocation, without automatic retries.
Only admit a block if full scored duration plus1500s remains. Total science cap
90GPUh; remaining allocation covers transitions/setup/smoke. No shortened4h arms.
Launch once via held-submit/persist/verify/release; on lost acknowledgement recover
the exact identity, never dispatch again. No released-job cancellation or cleanup.
Actual start is ASAP after checks and Slurm admission, not the proposal's illustrative
10:00CEST/16:00Shanghai slot. Queue/setup shift every listed window. Monitoring only
observes. Existing heartbeat remains responsible for all older closure obligations.
