# Gradient-guided basin hopping: October 5 pilot

The human approved the discussed fifth lane: “agree, sounds good pls start this
5th lane then pls”. GHB-20261005 is independent of the unchanged original
four-wave campaign. It has three complete 14400-second arms and a 15 GPU-hour
ceiling. Submission366 and all previous source/raw bundles remain protected.

## Current outcome: failed qualification, retained; local repair prepared

The pilot launched once. Infrastructure2941252 completed0:0 in9GPU seconds.
GPU2941259 failed1:0 after200seconds; CPUmanager2941250 failed1:0 after352seconds,
with no GPU allocation. Both exact queues are empty. Total209GPU seconds.
GHB-Q scored-startedOctober5 09:54:34.325343Berlin and failed after1.688505411scored
seconds in its first value batch. No GHB-S1/S2/S3 started. The600-second mechanism
qualification did not complete; all full-horizon performance remains unresolved.

The public JAX feasibility output becomes a read-only NumPy view. In-place mask
combination raised `ValueError: output array is read-only`. This was missed by
analytic fixtures that returned writable arrays. The failed frozen source stays
unchanged. The local repair takes an explicit copy before mask combination.
A focused regression reproduces the exact prior error and now passes.2177repository
tests pass,3expected fixture warnings151.60seconds. These tests do not substitute
for a new own GPU qualification. No scientific comparison or method promotion.

Fresh retention contains51own result/allocation/launch files355259bytes, hash-matched
locally, plus95own source files and all earlier preparation/startup snapshots.
Exact terminal identities/accounting and both infrastructure/Q runtimes pass;
own-frozen validator correctly rejects the failed qualification. Partial raw
reconstructs8admitted values,4feasible,minimum1.9193568924195779. This is a failed
prefix, not a600-second or14400-second result. All replay makes zero Objective calls.
[Failed-run receipt](../../../run_data/ghb-20261005/failure-retention-receipt-20261005T0810.json)
binds raw, full error, logs, driver records, clocks, runtime and exact accounting.

A concrete corrected package and GHB2-20261005 replacement proposal are prepared,
not authorized or submitted. The only search-code change is the feasibility copy.
The proposed three full arms, own600-second qualification, latest admission16:30
October5, science cutoff08:15October6 and retention09:00 remain unchanged.
New maximum53040 plus prior209 equals53249GPU seconds, below54000human ceiling.
Fresh source, remote root `/mnt/lustre/work/gehler/gfh527/learn2design/ghb2-20261005`
and fresh unique nonces would be required. The pilot explicitly prohibits automatic
replacements; the proposal carries authorizationFALSE until a new human decision.
[Corrected package checks](../../../run_data/ghb-20261005/repaired-package-check-20261005T0812.json),
[concrete replacement proposal](../../../run_data/ghb-20261005/relaunch-proposal-20261005T0812.json).

The unapproved replacement’s latest actual GPU-start window, October5 16:30Berlin,
has expired. Its FALSE proposal and repaired package remain preserved/unsubmitted.
No late launch or deadline extension is authorized.
[Window reconciliation](../../../run_data/ghb-20261005/relaunch-window-expired-20261005T1457.json).

Original W3 remains independently RUNNING at10:08Berlin,40/64retained full arms;
W4managerPENDING. No original source, scheduler job or submission366 was changed.

## Hypothesis and evidence

PBS loses both selected cases to their historical controls. F5 also loses both
selected matched cases. Earlier logit L-BFGS/QN policies lost full comparisons
despite many accepted steps. These results motivate a distinct exploratory
combination, not another cosmetic version or a claim that CG will win.
See the [old QN cost and outcome review](../2026-09-22-kernel-second-review.md),
[PBS closure](block-basin-results-20261005.md) and [F5 closure](fifth-lane-results-20261004.md).

GHB has an independent projected Polak-Ribiere nonlinear conjugate-gradient
engine, not native Adam or a quasi-Newton history. Public donor initialization
and physical/log chart helpers are reused and attributed. The new search loop
does not inherit the PBS polling policy. This is a new implementation of known
optimization ideas, not a claim of mathematical novelty.

1. Construct128 public donor transplants, then score64 after logging.
2. Select eight basins by ranking and distance among the best32 donors.
3. Use exact total-loss gradients in bounded unit physical/log coordinates.
   Positive mass/length use a log chart. The physical gradient gets the exact
   chart derivative; there is no sigmoid. Project active box constraints.
4. Apply safeguarded PR+ directions, capped at0.05 per coordinate, with at most
   eight Armijo halvings. A step must also improve measured feasible-first merit.
5. After eight initial iterations, perturb one component of a chosen basin.
   Protect the best active basin. Keep the displaced parent unchanged while
   refining its challenger for32 iterations. Admit only measured merit improvement;
   otherwise restore the parent. Seven other basins continue throughout.
6. Wait eight iterations between challengers. Cycle component groups and
   radii0.05/0.15/0.35. Maintain a separate best feasible visited point from all
   value and gradient calls, including rejected line-search and hop trials.

Gradient batches4 and value batches8 use the qualified public Objective API.
All evaluations, search, logging and evidence cost scored time. Objective-provided
warmup occurs after setting the physical space, before start_logging, with no
prelogging Objective evaluations. No private simulator or additional objective.

The main risk is line-search cost displacing productive refinement. Record value
and gradient call counts/time, accepted updates, hop refinement/admission and
final state. Counts are execution evidence, not endpoint benefit. The same policy
runs in qualification and science. There is no short-run quality rejection gate.

## Fixed panel, budgets and independent supervision

The first two original W4 contexts are predeclared and have no outcomes at
selection. The third arm is a second optimizer seed on W4L1. Compare only matching
topology/base/seed anchors as they complete. Two seeds are one topology. Keep
initial, repeat-only and within-topology seed averages separate; NP has no repeat.
Two topologies do not establish population ranking, component causality or H100 transfer.

| Arm | Context | Topology seed | Optimizer seed | Scored time |
|---|---|---:|---:|---:|
| GHB-Q | Separate ten-source qualification |143798382|505000|600s|
| GHB-S1 | W4L1 initial |1626729399|303301|14400s|
| GHB-S2 | W4L2 initial |1262938810|303302|14400s|
| GHB-S3 | W4L1 repeat |1626729399|403301|14400s|

One independent GPU allocation reserves52800seconds:1500 qualification envelope,
three16800-second full science/validation envelopes and900 bookkeeping. Own
infrastructure reserves240seconds. Total53040seconds=14h44, below54000seconds.
One extra GPU; combined original+GHB peak5. A CPU-only22-hour manager supervises
its own infrastructure, qualification, sequential science and exact terminal accounting.
It survives workstation disconnection. Original W3/W4 managers remain unchanged.

GPU latest actual startOctober5 16:30Berlin. This conservative admission cutoff
keeps the full14h40 lane within its CPU supervisor lifetime and leaves room before
W4. Late admission denies the lane; it never shortens a full horizon.
Scientific cutoffOctober6 08:15Berlin; retention cutoff09:00. Actual science is
expected to finish earlier if admitted promptly; projections are not completion.

Qualification must have a feasible endpoint, exact gradients, measured improving
CG steps, next-step continuation and an actual hop with at least two refinement
updates. Qualification does not require a successful hop admission. Replay all
retained directions, line-search selections, component proposals and parent
restore/admit records under the own frozen validator, without new Objective calls.
Only own infrastructure and qualification success admit the full arms.

Exact target: mlcloud-galvani,galvani,gfh527,gehler,a100-galvani,normal. Qualified
A100/4CPU/32GiB request, executable and dependency/environment policy match the
original lane. Remote root:/mnt/lustre/work/gehler/gfh527/learn2design/ghb-20261005.
The tested PBS supervision is specialized from its retained exact source into a
separate frozen namespace; no previous execution bundle is changed.

No automatic retries, replacement, released-job cancellation, extension, upload,
commit/push or cleanup. Retain source/package/runtime/raw/transitions/checkpoints/
final state/logs/driver/own validation and exact accounting in fresh paths.
The existing heartbeat monitors original and GHB independently through closure.

Official [submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md)
were checked October5: public donors and documented gradient APIs are permitted;
every full arm keeps the official four-hour scored clock. Galvani is a development
A100 lane, not the official H100 hardware.

## Frozen launch and startup: October5 09:52:47Berlin

Source654d46e45164cfd59e4d5603b66444f2e00c5c18fcd97aca021da6ecfff50636
is frozen-v3 and retained-v3 preserved,95source files. Exact GHB package
8604f6ac53837d98bddfd250e3034d0eb5c5e0a319592c36bb43e4f4b2d3f7e9 contains
no inherited Adam or PBS polling loop. Two earlier unlaunched preparation snapshots
remain preserved. Preparatory fixes cover box-active CG directions, NaN-preserving
numeric replay, physical-gradient retention and the CPU-supervisor queue allowance.
No earlier GHB scheduler attempt or frozen-bundle edit occurred.

2176 repository tests pass with3expected fixture warnings157.32seconds.111focused
method/controller checks and16isolated frozen-supervisor tests pass. Real public
donor mapping and exact base checks cover all four assignments with zero Objective
calls. Source/control/static package/import/artifact/doctor/graph/compile/diff and
all nine earlier frozen/retained sources plus submitted366ZIP hashes pass.

Live Galvani preflight found zero immediately available complete GPU/CPU/memory
slots. The canonical held-submit controller durably submitted its manager once.
Its own infrastructure nevertheless obtained an actual allocation at09:51:03.
The closed PBS package served only as a verified delta-transfer basis for the new
private target; its original bytes remain untouched. Own exact remote source/control
readback preceded any scheduler action. No scheduler retry/replacement occurred.

Source-bound immutable IDs: CPUmanager2941250 RUNNING actual09:48:49;
infrastructure2941252 COMPLETED0:0 actual09:51:03–09:51:12,9GPU seconds;
GPU2941259 RUNNING actual09:51:17,14h40 hard endOctober6 00:31:17Berlin.
Own frozen infrastructure/runtime/terminal qualification checks pass locally.
GHB-Q is preparing its600-second method qualification, with actual A100/4CPU/
32GiB-request runtime/environment verified. No scored-start marker or full endpoint
at09:52:47. Qualification must pass own measured mechanism replay before S1–S3.

[Launch verification](../../../run_data/ghb-20261005/launch-verification-v3.json),
[launch receipt](../../../run_data/ghb-20261005/launch-receipt-v3.json),
[startup observer](../../../run_data/ghb-20261005/observations/scored-start-followup-20261005T0754.json),
[28-file startup retention](../../../run_data/ghb-20261005/startup-retention-20261005T0753/receipt.json).
All95source and28startup files hash-match; local replay makes zero Objective calls.

The frozen observer module references shared local read-only transport code outside
its scientific closure. An isolated local import failed before any remote query.
Versioned `run_data/ghb-20261005/observe-v3.py` explicitly uses that shared local
transport and binds this exact own manifest/source; it succeeds. This is not a
scientific or scheduler failure and did not change the frozen execution source.

OriginalW3manager/all4lanes remain RUNNING at09:49;W4managerPENDING and40/64retained
full arms unchanged. PBS/F5 are closed. Existing heartbeat monitors original+GHB
independently, with resolved authority and no new submission/upload approval question.
