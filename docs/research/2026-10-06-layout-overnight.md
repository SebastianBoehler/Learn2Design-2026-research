# Four independent layout-search lanes

Authorized October 6, 2026: four additional Galvani GPU lanes through roughly
October 7 lunchtime. Existing GADE and MTB allocations remain separate.
This is a research launch, not permission to replace the submitted artifact.

## Decision and engineering question

The incumbent-centric selection process narrowed practical method development.
Keeping family-wide rejection caveats in reports did not correct the allocation
of effort. Fix the selection process by giving new implementations scheduled
development runs without requiring first-attempt superiority to N.

Claude's completed four-case 30-minute runs found small gains from squeezing
alone and a mixed response to squeezing plus loose routing coordinates. Case 9
improved from N 0.479 to 0.289; case 3 worsened from 0.386 to 0.483. Its physical
diagnostics motivate layout search; they do not establish a universal missing-
squeezer explanation. Ten dB has an ideal amplitude-sensitivity factor sqrt(10),
not a guaranteed 0.5 improvement in the constrained frequency-averaged loss.
Short L-BFGS-B polish gains of 0.001–0.005 show limited local gains from these
particular designs. They do not prove mathematical local optimality.

Source receipts and raw: `run_data/r3diag-20261006/results/`.
Round 3 cases are public development cases, not independent final confirmation.

## Policies

| Lane | Initialization / renewal | Local search |
|---|---|---|
| fresh-adam | fresh metadata-based samples every five minutes | projected physical-coordinate Adam |
| fresh-qn | fresh metadata-based samples every five minutes | eight batched box-constrained L-BFGS-B chains |
| layout-adam | component-wise mirror/squeezer changes between five-minute blocks | projected physical-coordinate Adam |
| layout-qn | component-wise mirror/squeezer changes between five-minute blocks | eight batched box-constrained L-BFGS-B chains |

All four are independent of donor initialization and the rank-4 implementation.
No dataset or incumbent module is included in their executed source. Initial
populations span resonant/unrestricted tunings and zero/full squeezing. The best
measured feasible point is protected across blocks. Layout interventions change
one mirror or squeezer component per candidate; they are not a verified graph
construction of a connected squeezing path.

Adam uses per-property physical steps, including 0.02 degrees for mirror tuning,
instead of inheriting small steps through sigmoid saturation. QN uses normalized
physical coordinates and box constraints. The corrected derivative path keeps a
1e-6 normalized margin at physical bounds to avoid singular optical derivatives.
This is a numerical choice for these policies, not a competition restriction.
Exact-boundary-only optima are not tested by these derivative arms.
Invalid evaluations are counted
and receive a high solver merit and zero derivative. QN may terminate such chains;
Adam's existing moments can continue moving them. Renewal occurs at the next block.
The four-policy comparison is a development experiment, not an exhaustive search.

## Frozen schedule and failure policy

Target: `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. Four concurrent allocations, each one A100,
four CPUs, 32 GB and at most 15 hours. A fresh, separate infrastructure probe
precedes the scientific launches.

Each lane runs independently, in order:

1. 150-second mechanics qualification on case 1.
2. One-hour screens on Round 3 cases 1, 3, 5 and 9.
3. Complete four-hour runs on cases 1 and 9, from fresh starts.

Qualification additionally rejects a run with invalid-gradient count above80%
of recorded evaluations. This is a mechanics gate, not an endpoint-superiority
gate. Each lane schedules 12 scored science hours plus qualification and startup.
Screens do not gate the full arms on superiority to N. The fixed cases 1/9
provide one weak and one promising context from Claude's selected diagnostics;
they are deliberately selected, and their two-case mean is not a population claim.
No hidden-case specifics enter the algorithm.

Absolute cutoff: October 7, 2026 at 12:00 Europe/Berlin (10:00 UTC).
Before each arm, the allocation driver requires enough time for its whole scored
horizon plus a 25-minute startup/serialization allowance. Otherwise it records
`cutoff` and finishes. An arm timeout or scientific validation failure stops that
lane; there is no automatic replacement. Slurm's 15-hour allocation limit is an
additional cap, not a promise to keep running until it expires.

Expected completion is approximately 12–13 hours after actual GPU start.
Queue acceptance is not a running allocation. A delayed lane may finish fewer
complete arms, explicitly recorded; it never silently truncates a four-hour arm.
Validation and successor dispatch run inside the allocation, without local SSH.

## Evidence and interpretation

Before the first evaluation, record runtime/package/evaluator fingerprints,
Slurm identity, source identity and separate topology/optimizer seeds. Algorithms
receive only the supplied Objective. Custom search work is charged after logging;
only documented Objective warmup runs before logging.

Each arm durably saves its best physical design, full improving curve, all logged
loss/feasibility/time arrays, counters and invalid-gradient count. The successor
gate reconstructs the endpoint from timely feasible logged batch members.
Full arms require a feasible endpoint. A mechanics qualification may have no
feasible endpoint, which is reported rather than mistaken for solver performance.

Compare measured public-case endpoints and checkpoints to the published Round 3
competitors and N. Official checkpoints are upper bounds, and A100/H100 elapsed
minutes are separate hardware measurements; no universal clock multiplier is
used. Follow promising mechanisms through further development before judging a
family. Final selection requires broader complete-budget evidence.

Deployment: `run_data/layout-20261006/frozen-v3/plan.json` and exact controller
specifications. Remote root:
`/mnt/lustre/work/gehler/gfh527/learn2design/layout-20261006-v3`.
Preserve raw/source, active allocations and the submitted N366 artifact.
No cancellations, remote cleanup, replacement jobs or submission uploads are
authorized by this protocol.

## Launch and clock correction

Infrastructure2945696 passed. New jobs2945697–2945700 were verified and released;
the first three started and the fourth was pending at20:38Berlin.
Source797012b49ce248cdcc13e81edf800d2c4e969981f9293169c6d055c55dbce349.

After dispatch, inspecting the actual Objective admission code exposed a bug:
a final call that completes late is returned but not logged. Frozen-v1 reads
the preceding history timestamp, so a new late improvement could enter its own
snapshot. The independent raw endpoint gate would reject that result and stop
the lane. This does not permit accepting an out-of-budget score.

Frozen-v2 checks whether a new public history entry was actually admitted before
updating the best point. A regression reproduces a better unlogged final sample
and confirms it cannot replace the logged incumbent. The corrected source is
prepared separately; frozen-v1 remains untouched. The user explicitly approved
replacement of jobs2945697–2945700; all four are terminal CANCELLED and retained.

The live original fresh-adam qualification additionally recorded1325invalid
gradient rows among1368evaluations, despite endpoint reconstruction passing.
Frozen-v3 uses interior derivative bounds and a qualification finite-gradient
gate. All2295tests and the full repository audit pass. New infrastructure2945703
passed. Corrected source:
fbba3d78e1dc731f053e3847cb3964d8b2891e805a1b4fca6b17e02942347e6e.
Jobs2945704–2945706 started20:45:55Berlin;2945707 was queued at20:48.
Source and exact held-submit identity readback pass. At20:58Berlin all four
150-second qualifications validated with zero invalid-gradient rows. All four
first screens and MTB are RUNNING. The last new lane started20:49:55.
The live qualification/source/job receipts are in
`run_data/layout-20261006/v3-qualified-live.json`. This validates numerical
mechanics and recorded endpoints, not competitive performance or every layout
intervention; the150-second checks contain no five-minute layout renewal.

The user separately requested stopping GADE. Its manager2944159 and GPU2944161
are terminal CANCELLED. Preserve its partial campaign; no complete nine-case mean
is established. MTB remains running. The new planned total is five GPU lanes,
not six. All old/new cancellation and launch receipts are under
`run_data/layout-20261006/`.
