# Independent optimization and statistics review — October 3, 2026

Reviewer: delegated `optimization_review`. This records the independent final report.

## Introduced finding

**[P2] Stop retrying the unchanged minimum-radius proposal.**
The fixed four-proposal loop in `lab/final_round_sg/policy.py` can repeat the same
parent, radius, Jacobian and LP after rejection at the floor. K2 event02 proposals
1–3 have byte-identical point arrays/deltas and gain−.568811762251612.
K3 repeats its rejected LP candidate. This spends scored work without exploration.
Correct only a new mutable candidate; preserve executed frozen packages.
Removing redundant work does not establish an endpoint improvement.

No other qualifying introduced optimization/scoring defect was confirmed.

## Independent reconstruction

The reviewer verified nine master-bound closure hashes and all93 science files,
replayed all nine own frozen validators and reconstructed timely finite feasible
minima/discovery times/hourly cutoffs. No Objective calls occurred in raw replay.
Separate scoring/NP/SG/repair tests:41 passed,2 deselected, including analytic
mechanics fixtures. No cloud access or source mutation occurred.

| Cohort | N | SGR | NP | SGR−N | SGR−NP |
|---|---:|---:|---:|---:|---:|
| Selected J2 | .3466378844 | .3262221518 | .4102116863 | −.0204157327 | −.0839895345 |
| Fresh K2 | .1875068478 | .1605645516 | .3180064028 | −.0269422962 | −.1574418512 |
| Fresh K3 | −.0744580222 | −.0861159839 | −.0821445719 | −.0116579617 | −.0039714120 |
| Fresh equal-topology mean | .0565244128 | .0372242839 | .1179309155 | −.0193001289 | −.0807066316 |

J2 remains selected replication outside the fresh mean. Fresh paired-difference
sample standard deviation is .010807656551948515, not a population confidence
bound. With two fresh cases, leaving one out returns the other observed delta.

All nine method-pair prefixes match130 value/feasibility batches, then differ
around113s on J2,126–128s on K2 and121–122s on K3, before7200s probes.
Matching seeds and initial losses do not prove matching coordinates, scheduling,
complete continuation state or equal work.

All ten captured optimizer array families and controller encodings remain
unchanged across all six K2/K3 events. J2 event00 changes only best_x/best_merit
among those arrays; its controller encoding is unchanged. Every case has five
models and zero accepted insertions. Timing can influence later clock-dependent
decisions without an array change. The data identify no particular timing cause.

All nine runtime records use EPYC7302/four CPUs/A100. Distinct nodes, UUIDs and
affinities remain; the earlier CPU-class discrepancy does not apply to this panel.
NP leads K2 at one/two hours and K3 at three hours, then loses to SGR at four.
N K2 finds its best at14393.878853321075s,6.12s before the endpoint.
Early plateaus do not identify restart value or justify family rejection.

The original review reconstructed30 earlier arms; this independent pass extends
raw reproduction by nine arms and does not replay those historical30 again.
The dated j2-progress/evidence-map reports contain superseded pending text;
preserve their closure-hashed bytes and use the new [evidence map](evidence-map.md).

## Proposed research priorities

Prioritize unchanged N and exact retained SGR on an outcome-blind common panel.
NP remains the known native-fork control. Archive-only and geometry candidates
could answer useful complete-policy questions after implementation/qualification.
Do not spend all four lanes on geometry variants. Selected J2 can diagnose a
mechanism but must not inflate breadth or choose the final winner.

Common-state branching requires restoration of points, moments, archives, ages,
RNG, selection, donor/controller state and elapsed clock. Current snapshots are
not resume checkpoints. A successful causal fork is a separate implementation
task. Forecasts of unchanged continuation are not restart intervention labels.

The [synthesis](cross-review.md) chooses implemented anchors plus a separately
identified distinct-proposal candidate, while leaving archive/fork ideas in
preparation. Budget, batches, cutoff and dispatch authority remain unresolved.

Reviewed: experiment/context/scoring modules; SG algorithm/policy/model/geometry/
records; SGR repair; NP implementation/package construction; panel selection;
frozen validation and raw analysis/plot scoring paths; changed fresh-panel
validation/persistence and power-profile paths; relevant call sites/tests.
This was a scoped review, not every unrelated dirty path. Exact method ZIPs,
executed sources, raw locations and seeds are in the [evidence map](evidence-map.md).
