# NEXT-SEARCH-001: stratified fixed-proposal admission

Frozen before any 427/428 scoring on September 24, 2026. The user requested a
three-lane, roughly 8–12-hour follow-up after the full raw download and four
independent reviews. The full analysis is in `docs/research/2026-09-24-next-*.md`.
No competition upload or previously completed campaign is altered.

## Hypothesis and controls

On four development cases fixed proposals U selected no original-screen start;
426 also selected all sixteen from one proposal island and lost to submission213.
But U423 won strongly with the same one-island concentration. This is a measured
allocation pattern, not a proven cause. Q asks whether assigning refinement
capacity to the native screen and each proposal origin improves cross-topology
robustness without giving up U's wins. Submission213 S is the current incumbent;
U is the matched fixed-proposal control. Native N's strong426 result remains a
historical comparator, but is not a new arm in this six-arm window.

Q uses exactly the U original1024 screen and8192 fixed Gaussian proposals with
the same four centers, sigma0.4 and seed. It reserves256 original and192 per
island among the1024 candidates passed to the native optimizer. Its16 starts
are four original and three from each island. Within each origin, choose best
then greedy farthest among its top64 finite-merit points, using the existing
native screen's parameter distance calculation. Exact coordinate duplicates
keep their first finite owner; an origin shortfall fails the arm. All actual
merits and Objective logs are retained unchanged. Q then runs the unchanged
native U Adam correction clock, zero-noise updates, LR/kicks/selections to the
four-hour clock. Quota membership at admission does not promise lineage survival
after native management. A win is a whole-policy effect; separate future
ablations would isolate start quota from reservoir quota.

## Exact three-lane schedule

Cluster `galvani`, SSH `mlcloud-galvani`, Slurm user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. One A100, four CPUs and32G per science
or pilot allocation. Each science job requests04:35 and runs14,400 scored seconds.
Each job has its own five-minute zero-evaluation infrastructure smoke.
A single Q425 mechanics pilot receives1,200 scored seconds and a35-minute
allocation. The pilot gates all science arms; it is not performance evidence.

| Lane | Wave 1: topology427 | Wave 2: topology428 |
|---|---|---|
| 1 | Q427 | U428 |
| 2 | S427 | Q428 |
| 3 | U427 | S428 |

The wave2 smoke for each lane depends on its exact wave1 science job. All wave1
smokes depend on the verified pilot. `afterok` blocks failed chains without
requeue or automatic replacement; no early loss screen cancels a valid full arm.
Maximum running science concurrency is three. Two04:35 allocations consume at
least9h10 per lane after the pilot, plus smokes and queue delays. No desktop
heartbeat, automatic expansion, release-job cancellation or remote cleanup is
authorized. All results and logs remain retained on the cluster until separately
verified and downloaded.

## Freshness, legality and decision

427 (`DBGCCDHAB-LSSLLLDLLSLL`, public-context base hash
`c5a859bc45f1fdc8f5c9861dd49c3133bb4487ec07eb7cc50191f4d4ceaacb32`)
and428 (`FCFFHEBHE-LSSLLDLLLLSS`, base hash
`7f377b245d1e01e15dce3b2bba9d269248f2095e069d8ed9d170780a92d51942`)
were selected with zero Objective evaluations and no historical seed, exact
topology, base or donor-corpus occurrence in the recorded local audit. Declared
corpus lineage also has no cross/missing-target link; graph equivalence closure
is not proven. Optimizer seeds are200109/200110; proposal seeds201109/201110.
All methods in a wave share seeds, public base, evaluator, runtime class and
14,400-second scoring horizon. Public initialization and Objective warmups may
precede the scored clock; no instance scoring or custom raw-callable compilation
does. Physical feasibility, not boundedness alone, determines the endpoint.

Mechanism must show all8192 U/Q proposals, exact Q origin quotas, consistent
selected starts and retained Objective logs; source, bootstrap, clock, runtime,
raw array and controller identities must pass. Record sparse per-chain evaluated
coordinates/gradients on all three methods at the same cadence. The per-arm
endpoint is the best feasible loss logged within14,400seconds. Report paired
Q−S and Q−U effects by topology, equal-case means and worst harms. A provisional
engineering signal requires both means<=−.01 and both worst harms<=+.03, with
complete feasible outcomes. These are risk tolerances, not a significance claim.
Two one-seed A100 cases cannot establish ten-hidden-topology mean, a negative
official mean, H100 transfer or top-three rank. Even a positive gate needs a new,
wider untouched panel and official-hardware check before considering a submission.

Source, archive, Slurm scripts, exact job IDs and SHA-256 receipts are frozen
before release. Controller submission uses held jobs and fails closed; an observer
disconnect cannot authorize a replacement. Pilot and each science arm retain
their own runtime probe, curve, proposed/selected arrays, quota evidence,
trajectory samples, terminal row and stdout/stderr. No W&B gate.
