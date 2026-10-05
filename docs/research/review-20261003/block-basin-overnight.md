# New physical block basin search: overnight October 4–5

The human requested a method designed from the challenge and accumulated evidence,
then selected a distinct search method, a09:00October5Berlin finish, and up to15GPU
hours. PBS-20261004 is a new independent campaign. The original four-wave campaign,
all prior pilots, raw/source and submitted366 remain preserved.

## Scientific design

The score rewards the single best physically feasible setup within four hours.
The public coordinates describe mirrors, suspensions, sources and shared arm
lengths. Reflectivity, tuning and suspension mass of one component can interact.
Mass and length bounds cover several orders of magnitude. A sigmoid chart makes
small physical changes difficult near a boundary. These are reasons to test
component-coupled direct search, not evidence that it outperforms gradients.

W1/W2 rankings vary by topology and optimizer seed. Rare large NP gains dominate
initial means. All12 full SGR cases accepted zero proposals. F5 exercised improving
insertions and continuation on three full cases, yet lost all three anchors on
both selected historical contexts. These observations motivate persistent,
independent exploration rather than trusting sparse local proposals as a route
to better endpoints. Late improvements motivate the full14400-second horizons.

PBS is new search code. It contains no native Adam loop, moments, surrogate,
Jacobian model or inherited F5 policy. It retains the attributed public dataset
and canonical parameter index solely as an initialization resource.

1. Transplant128 nearest public donor topologies through documented parameter
   identities. Screen64 actual physical candidates after logging; keep32 basins.
2. Use linear bounded coordinates for reflectivity, tuning, power, db and angle.
   Use logarithmic coordinates for positive mass and length. The Objective receives
   actual bounded physical parameters; no simulator imports or private state.
3. Poll positive and negative moves for every basin. Alternate individual-coordinate
   sweeps with joint component directions; also couple all source powers.
4. Keep an actually measured improvement. Adapt each basin/component radius from
   its own outcome, widening after success and shrinking after failure.
5. Renew stagnant non-incumbent basins from the public donor pool. Protect the
   best active basin. Every evaluation, adaptation and evidence write is charged.

Physical feasibility outranks the finite loss of an infeasible setup. Each
qualification must have a feasible endpoint, measured improving selection and its
next search generation. Full science uses the identical search policy. Qualification
only changes the600-second observer stop and its evidence label.

This is an exploratory combined policy. It cannot identify which design component
caused an endpoint difference. Its practical risks are slow derivative-free refinement,
donor-biased coverage and constraint boundaries. Qualification tests execution and
resource compatibility; it cannot reject a four-hour family for short-run quality.

## Fixed cases and clock

Two selected W2 cases have complete historical N/SGR/NP controls. W2L3 is the
influential NP win; W2L4 is an SGR win with very late refinement. Selection is
explicitly informed by old outcomes. It is not a fresh population test.

| Arm | Topology seed | Optimizer seed | Scored horizon |
|---|---:|---:|---:|
| PBS-Q, separate ten-source qualification |143798382|504000|600s|
| PBS-S1, selected W2L3 |570892381|303103|14400s|
| PBS-S2, selected W2L4 |1525717631|303104|14400s|

Historical bases must match exactly. Compare each selected case separately against
its own anchors. Allocation date/source differ. Do not combine these selected
cases with the original unfiltered means or infer component causality.

One GPU lane reserves36000seconds:1500qualification, two16800-second science
stage envelopes and900bookkeeping. Infrastructure reserves240seconds. Total
36240GPU seconds=10h4, below the approved15-hour limit. Concurrent new GPUs≤1;
combined original+new peak≤5. No retry, replacement, released-job cancellation,
extension, upload, commit/push or cleanup is authorized.

Scientific validation must finish byOctober5 08:15Berlin. The final45minutes are
for retention; all authority for this new lane ends09:00. Complete GPU latest start
isOctober4 22:15Berlin. The CPU manager must admit its own infrastructure earlier.
A late allocation denies science; it does not truncate a full horizon.

Exact target:mlcloud-galvani,galvani,gfh527,gehler,a100-galvani,normal.
Remote root:/mnt/lustre/work/gehler/gfh527/learn2design/pbs-20261004.
Existing qualified executable and A100/4CPU/32GiB compatibility remain required.
The new manager owns own infrastructure, method qualification, sequential science,
validation and terminal accounting independently of workstation SSH.

Retain the exact package/source, public context, pre-evaluation runtime, full
Objective curve/checkpoints, method state, transition arrays, driver logs, immutable
identity ledgers and terminal accounting. Own isolated validation reconstructs
selection and radius updates from measured arrays without new Objective calls.

Official lifecycle and public-dataset permission were checked October4 against
[upstream submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md).
Evidence basis: [complete W2](wave2-results.md), [complete F5](fifth-lane-results-20261004.md).

## Durable submission and startup: October4 21:26Berlin

Source48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249 is
frozen in `run_data/pbs-20261004/frozen-v1`;92source files are retained-v1 preserved.
PBS ZIP244d9cf73d368e9c12569be802f021ea6a428ca9de98b79a378dd9c8c946f629 is exact.
Authorization is TRUE for this source. Twenty focused checks and2169 repository
tests pass,3expected fixture warnings; source/control/package, real public donor
mapping, artifact/doctor/graph/compile/diff and live Galvani preflight checks pass.
The selected historical physical bases match exactly, with zero preflight evaluations.

Exact immutable ledger jobs: CPU manager2940345 RUNNING, actual21:24:39Berlin;
infrastructure2940347 COMPLETED0:0, actual21:25:09–21:25:19,10GPU seconds;
GPU2940348 RUNNING, actual21:25:39. Its10-hour Slurm hard end isOctober5 07:25:39.
The separate ten-source qualification scored-started21:27:10.362099Berlin with
zero entry evaluations. It remains scientifically unvalidated at21:31:44. Actual A100-PCIE-40GB,
4CPU,32GiB-request, dependency/environment and own infrastructure terminal checks
pass. These establish compatibility, not scientific method qualification.

The initial94MB transfer timed out before any launch task or scheduler attempt.
The source-bound remote root had no attempts/identities. A verified existing F5
ZIP served only as the transfer basis for identical public-data bytes. The resumed
transfer reproduced the exact complete PBS source/package hashes. The versioned
controller then dispatched its first launch once; no scheduler retry/replacement,
new scientific source edit, cancellation or cleanup occurred.

[Launch verification](../../../run_data/pbs-20261004/launch-verification.json),
[launch receipt](../../../run_data/pbs-20261004/launch-receipt.json),
[startup observation](../../../run_data/pbs-20261004/observations/startup-20261004T1926.json),
[28-file startup retention](../../../run_data/pbs-20261004/startup-retention-20261004T1927/receipt.json),
[own startup verification](../../../run_data/pbs-20261004/startup-verification.json).
The existing heartbeat monitors this lane and original W3/W4 through their separate
cutoffs. Original W3/W4 remain pending at21:22Berlin; submission366 is unchanged.

[Fresh scored-start observation](../../../run_data/pbs-20261004/observations/followup-20261004T1932.json)
and [29-file admission/runtime retention](../../../run_data/pbs-20261004/startup-retention-20261004T1933/receipt.json)
verify its actual source/package/runtime clock with zero replay Objective calls.

## Qualification validated and first science: October4 22:03Berlin

PBS-Q passes the remote own frozen validator and EXACT isolated local replay.
Its600.847204685 scored seconds yield feasible endpoint1.045334857791069 at
593.660779476 seconds. There are4984 admitted value samples,4293 feasible;
eight samples beyond600seconds are excluded from the endpoint. These measurements
are qualification only, not a four-hour comparison against F5 or the anchors.

The method records77 generations and1861 accepted merit-improving moves.
All64 retained transitions exactly reproduce bounded proposals, measured selection,
radius changes and improving-child continuation. No gradients were called and
no donor renewal occurred. Acceptance includes merit improvement under the
feasible-first policy; it does not imply1861 distinct feasible endpoint gains.
Renewal is still unexercised remotely. No component causality is established.

[Qualification retention](../../../run_data/pbs-20261004/qualification-retention-20261004T2004/receipt.json)
hash-verifies78 result/driver files,9240151bytes and exact own-frozen replay.
All92 execution-source files remain preserved. The separate
[31-file runtime retention](../../../run_data/pbs-20261004/science-runtime-retention-20261004T2004/receipt.json)
verifies Q/S1 actual A100/4CPU/32GiB-request/environment, source/package/runtime
hashes and zero entry evaluations. Local transfer/replay makes zero Objective calls.

PBS-S1 scored-startedOctober4 21:38:40.905283Berlin, topology570892381,
optimizer303103 with its exact selected W2L3 base. Its projected full horizon is
October5 01:38:40.905283 before actual return and validation. PBS-S2 remains
conditional on own S1 validation. Manager2940345/GPU2940348 remain RUNNING;
infra2940347 remains COMPLETED0:0. No full PBS endpoint/allocation closure exists.
The original W3/W4 remain PENDING at22:03Berlin. All schedules/ceilings/authority
remain unchanged; no scheduler mutation, source edit or extension occurred.
[Fresh PBS observer](../../../run_data/pbs-20261004/observations/heartbeat-20261004T2003.json).

## First full science result: October5 02:03Berlin

PBS-S1 passes EXACT own-frozen local replay at0.44493178357691315 after a full
14400-second horizon. It loses to all3 matched selected W2L3 anchors; no population
ranking/component causality follows.32267 merit-improving moves and72 replayed
transitions establish recorded execution,not endpoint advantage. Best point0.898s
before horizon;preserve full horizons.86science files and33runtime files hash-match.
PBS-S2 scored-start01:40:21.779606Berlin,projected horizon05:40:21.779606before
return/validation. One of two full arms validated;manager/GPU still RUNNING.
[Full first-result report,comparison and complete curves](block-basin-first-results-20261005.md).

## Terminal closure: October5 06:03Berlin

Both full14400-second arms and qualification pass EXACT isolated own-frozen replay.
S1/S2 endpoints0.44493178357691315/0.5494785409535149 lose all3 matching historical
anchors on each selected context. No population ranking or component causality.
Donor renewal was never exercised. All3 own jobs COMPLETED0:0; actual29698GPU
seconds including10 infrastructure, within36240cap. All science, terminal/runtime,
source and driver records hash-retained before09:00; zero analysis Objective calls.
[Complete results, separate comparisons and retained closure](block-basin-results-20261005.md).
OriginalW3continues/W4pending; monitoring stays ACTIVE through original closure.
