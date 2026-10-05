# ROUND3-A100-20260929 launch and retention

September 29, 2026. User approval at approximately 13:00 Berlin explicitly
requires Galvani A100 and three lanes. Ferranti was proposed for H100 correspondence;
it was never connected to or launched from this campaign. The earlier H100 source
bundle is preserved unchanged and superseded by this Galvani source revision.

## Current scope

- Exact target: `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
  partition `a100-galvani`, QOS `normal`.
- Three independent one-GPU lanes, each 4 CPUs/32GiB and 09:45:00. Each runs its
  own mechanics qualification and two full four-hour experiments with validation.
  The [current plan](evidence/2026-09-29-round3-independent-plan.json) preserves
  all S/N/R ZIPs, seeds and assignments. There is no cross-lane start barrier.
- Approved ceiling **48 + 240 + 3 × 35,100 = 105,588 GPU-seconds**, below the
  original 105,600 cap, peak three GPUs. The new infrastructure used ten seconds,
  reducing the current maximum to **105,358**.
- Latest independent start before September 29 **21:00 Berlin**, validation by
  September 30 **06:45**, candidate freeze **08:00**. Upload target **10:00**
  requires separate approval. SSH loss does not stop compute-node advancement.
- No retries, scientific replacements, cluster switch, upload, remote cleanup or
  cancellation of new released jobs. The user's conditional replacement request
  authorized cancellation of the exact unstarted old bundle 2925981 only.

## Original panel completion

At September 30 approximately 01:21 Berlin, all three exact lanes are COMPLETED
with exit code 0:0: S at 01:01:54, N at 01:04:45, R at 01:13:20. All six full
science arms and three mechanics checks passed frozen-source local validation.
[Original retention closure](../../run_data/round3-preparation-20260929/campaign-galvani-independent/retention-original-closed.json)
retains and hash-verifies 147 files, controller outcomes and terminal accounting.
Original allocated usage totals 90,711 GPU-seconds, below 105,600 authorized.

[Complete original comparison](2026-09-30-round3-original-results.md): N wins F1
and F2; means S 0.0925832814, N −0.0385251497, R 0.1634957406. Leaving either
case out keeps N first. R's earlier nomination is not confirmed. Final candidate
review awaits supplemental F3, whose retention remains open. Original jobs are
terminal: use exact accounting and retained identities if scontrol has aged out.
Never recover or resubmit them.

## Approved fourth lane

User explicitly approved “Run and start the 4th lane pls” after the proposed
matched F3-N/F3-R supplement. The [supplement plan](evidence/2026-09-29-round3-fourth-plan.json)
freezes the previously drawn third context (topology 538265998, optimizer 929103,
base `30b00e6682280419658dddc89b5fcf7bc98a53c6a06b10ec8083c66bc8c995f1`).
Zero-evaluation preparation verified 195 parameters and five source powers.
The exact N/R scientific ZIPs, worker and validator remain unchanged. One extra
allocation autonomously runs N for 14,400 scored seconds, validates it, then runs
R for 14,400 scored seconds and validates it. No new scientific retry is authorized.
The existing S/N/R lanes remain intact; F3 has no S arm.

The supplement requests one GPU, four CPUs, 32 GiB and 09:15:00, plus one
source-bound 240-second zero-evaluation infrastructure gate. Its maximum
**33,541 allocated GPU-seconds** fits the additional **36,000** authorization;
combined preregistered ceiling **139,129** fits **141,600**, with peak **four GPUs**.
Latest supplement start is **22:30 September 29 Berlin**, complete validation by
**07:45 September 30**, preserving the **08:00** candidate review. Neither arm is
shortened for queue delay. Distinguish the original two-case S/N/R panel from
this added three-case N/R comparison; report all case differences without
inventing an F3-S score.

Initial qualification **2927233** failed after **one GPU-second** on
`galvani-cn213`, before Objective evaluation: CUDA initialization returned
`CUDA_ERROR_NO_DEVICE`. Ten remote files plus exact accounting are retained
and hash-verified in `campaign-galvani-fourth`; its source/archive remain immutable.
The corrected supplemental controls exclude this node only; the existing R job
on that node remains untouched. This is an infrastructure correction before any
supplemental scientific arm, with the additional consumed second included in
its bounded budget. No scientific trial is repeated.

Current frozen preparation: `campaign-galvani-fourth-device-fix`, source
`2bbf3652be4ac8cd037d5bbe55f790b660e164cd16f81a90044b08a854bd1270`,
archive `f5cb191dac0f2638ea4de6f1012baa34e9440f4cf43a58efd0428d4196638d00`.
Remote root: `/mnt/lustre/work/gehler/gfh527/learn2design/round3-a100-20260929-fourth-2155`.
The 52 frozen inputs and 53 archive members passed hash checks. New pair controls
passed shell syntax checks and eight focused regressions. Fresh exact preflight
and private staging/readback passed. Corrected infrastructure **2927239** completed **0:0** after **12 seconds**;
all 13 retained files passed source-bound validation. Its node/runtime was
qualified without Objective evaluation. The new pair **2927241** is identity
verified, released and **RUNNING on galvani-cn226**, allocation start **21:56:17
Berlin**. F3-N completed its full four hours from the **22:00:31 September 29 Berlin
scored start**, with finite feasible loss **−0.0354388265**. Complete raw and
on-node receipt are retained, hash-verified, and passed the frozen-source local
validator (`retained/pair/F3-N-local-validation.json`). F3-R actually began
scoring **02:05:11.935766 September 30 Berlin**, with zero entry evaluations,
matched source/assignment/runtime and the same GPU as F3-N. Immutable
`retained/pair/F3-R-start-validation.json` validates the start; nonempty trace
confirms evaluation. Snapshot `monitoring/20260930T001518Z.json` retains this
checkpoint. Its full four-hour endpoint is expected around **06:05**, followed
by finalization/validation; estimated complete evidence **06:06–06:15** if
successful. Hard allocation limit remains **07:11:17**. Supplemental retention
remains open until R and exact terminal accounting are retained and validated.
The current possible usage is **13 + 33,300 = 33,313 supplemental GPU-seconds**.
All **1,812 audit tests** passed for this correction, plus frozen archive/import,
artifact/doctor/catalog, compilation and diff checks.

[Exact launch receipt](../../run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/launch-receipt.json)
and `retained/pair/identity.json` govern monitoring. Read-only helper
`PYTHONPATH=. .venv/bin/python run_data/round3-preparation-20260929/observe_fourth.py`
retains scored markers, driver phases and exact active job identity. Reconnect
its immutable observer task; never resubmit job2927241 or either terminal
qualification. N is locally validated and retained; R final raw/endpoint and terminal accounting
remain outstanding. No additional replacement or scientific retry is authorized.

Earlier sections below retain the history of superseded bundle revisions.

## Preflight

The [operating contract](../operations/mlcloud.md) was read in full before SSH.
[Identity/capacity](../../run_data/round3-preparation-20260929/galvani-preflight/identity-capacity.json),
[nodes and runtime path](../../run_data/round3-preparation-20260929/galvani-preflight/nodes-runtime-paths.json),
and [runtime metadata](../../run_data/round3-preparation-20260929/galvani-preflight/runtime-metadata.json)
receipts verify the exact account/QOS/partition, 72-hour partition time limit,
normal fair-share, storage, original executable path and nine pinned package versions.
No JAX initialization or physics evaluation occurred on the login node.

The initial snapshot had no eligible free three-GPU slot. Capacity is not booked;
normal queue admission and the driver cutoff govern the schedule. Existing jobs
2905013 and 2905014 belong to a September 22 architecture-search campaign; exact
readback confirmed they remain pending. They are neither adopted nor modified.

Runtime executable, preserving virtualenv semantics:
`/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python`.
Do not substitute its resolved `/usr/bin/python3.11` symlink target.

Approved driver-repair root; staging and exact readback are complete:
`/mnt/lustre/work/gehler/gfh527/learn2design/round3-a100-20260929-1510`.
Create private directories under umask 077; all logs/results remain below this root.
Source-bound held-submit controllers and immutable nonces govern both allocations.
The earlier `...-1300`, `...-1335`, `...-1345` and `...-1350` roots retain their evidence.

## Infrastructure attempts and retained failures

The original Galvani source passed **1,781 tests** and 41 final focused checks;
independent review verified its 45 source files, 46 archive members, nine
assignments and both controls. Its hashes and audit remain historical evidence:

Source: `73384f341b578cc88ed9e12e298bb61aaa94abcd62cd78aa9e9e27e5c306c04b`.
Archive: `726da00cc24b71c2de53a8a2c36c44819b29609d5202e2f04e5a79a50ea4f152`.
[Prepared proposal](../../run_data/round3-preparation-20260929/campaign-galvani/proposal.json),
[controls](../../run_data/round3-preparation-20260929/campaign-galvani/deployment.json),
and [audit](../../run_data/round3-preparation-20260929/campaign-galvani/local-audit.json).

Infrastructure job **2925626** ended **FAILED 1:0**, consuming **20 GPU-seconds**
with zero Objective evaluations. Slurm's GPU ordinal was incorrectly used as an
NVML global index. The repair obtains CUDA-visible ordinal zero's PCI identity
and queries that exact PCI device. See the retained
[terminal](../../run_data/round3-preparation-20260929/campaign-galvani/retained/infra-smoke/terminal.json)
and [failure log](../../run_data/round3-preparation-20260929/campaign-galvani/retained/infra-smoke/logs/2925626.err).

The first PCI repair passed **1,783 tests**, recorded in its
[audit](../../run_data/round3-preparation-20260929/campaign-galvani-repair/local-audit.json).
Its infrastructure job **2925654** remained held: Slurm rounded the requested
280-second wall time to 300 seconds, so exact identity verification quarantined
it before release. The operator reverified every identity field and cancelled
only that exact held job. Retained [rollback confirmation](../../run_data/round3-preparation-20260929/campaign-galvani-repair/retained/infra-smoke/rollback-confirmed.json)
and [accounting](../../run_data/round3-preparation-20260929/campaign-galvani-repair/retained/infra-smoke/manual-rollback-accounting.json)
report **CANCELLED by 5394**, elapsed **00:00:00**. It ran no payload and used
zero allocated GPU-seconds. Original mismatch and manual review remain retained.

## Whole-minute repair and memory-gate failure

The `campaign-galvani-repair-240` source and controls were frozen for a
whole-minute **240-second** infrastructure allocation with a **180-second**
bounded probe. Methods, all three scientific ZIPs, seeds and nine assignments
are unchanged. Source:
`93503478f10e2884e871ba7cf94498afe51182ef01731b2c34b909085cf0aafd`.
Archive: `39dc056148d1f97bf3a13c37b0c9bc2035dc8e900e75a0d10952aee4b66d683f`.
See the [preserved proposal](../../run_data/round3-preparation-20260929/campaign-galvani-repair-240/proposal.json)
and [controls](../../run_data/round3-preparation-20260929/campaign-galvani-repair-240/deployment.json).

That revision passed **1,783 tests** with three existing warnings
(142.71 seconds), **53 focused tests**, artifact/doctor checks, the 14-campaign
catalog audit, compilation and diff checks. Its [audit](../../run_data/round3-preparation-20260929/campaign-galvani-repair-240/local-audit.json)
binds this exact source. [Private staging and remote hash readback](../../run_data/round3-preparation-20260929/campaign-galvani-repair-240/uploaded.json)
were completed. Infrastructure **2925662** then ended **FAILED 1:0** after
**10 GPU-seconds**, with zero Objective evaluations. Its retained
[runtime probe](../../run_data/round3-preparation-20260929/campaign-galvani-repair-240/retained/infra-smoke/runtime.json)
shows the requested A100, CUDA 13, float64, pinned packages and two CPU threads.
The memory gate expected exactly 8GiB but observed **9,019,428,864 bytes**.
The [live daemon configuration](../../run_data/round3-preparation-20260929/galvani-preflight/cgroup-config.txt)
reports `AllowedRAMSpace=105.0%`; the verified page size is 4096 bytes.
The difference matches the daemon's page-rounded hard limit. It does not justify
silently weakening the gate. See the [terminal receipt](../../run_data/round3-preparation-20260929/campaign-galvani-repair-240/retained/infra-smoke/terminal.json).

## Memory-policy qualification and retained driver failure

The preserved `campaign-galvani-cgroup` source separates requested memory from the
exact configured hard cap. Requests stay at 2 CPUs/8GiB for infrastructure and
4 CPUs/32GiB per scientific lane; hard caps are 9,019,428,864 and 36,077,723,648
bytes respectively. Retained runtime replay passes, and wrong caps are rejected.

Source: `351a9d410c7a9a4c05776b92125b8849cead737bf78b9ebe0d3ef8d7a7e6602e`.
Archive: `a2c777966375b7dcf33c6fb6c1f5dec316068a38bf2578c936fc493459f51910`.
[Proposal](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/proposal.json),
[controls](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/deployment.json),
[remote hash readback](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/uploaded.json)
and [audit](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/local-audit.json).
All **1,790 tests** pass (three existing warnings); 47 focused checks, retained
runtime replay, artifact/doctor/catalog audits, compilation and diff checks pass.
Infrastructure **2925680 COMPLETED 0:0** at **13:49:52 Berlin**, elapsed two
seconds. All 13 retained files and the exact active runtime passed
[source-bound qualification](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/infrastructure-validation.json).
Total actual infrastructure usage is **32 GPU-seconds**.

Bundle **2925682** started on `galvani-cn229` at **14:03:52 Berlin** and
ended **FAILED 1:0** at **14:03:54**, elapsed two seconds. The shared controller
created `driver/` as the parent of its declared result file. Driver line 209 then
called `mkdir(exist_ok=False)` on the same directory, before its first worker
dispatch or Objective construction. Consequently **no science arm or Objective
evaluation ran**. The earlier queued [launch receipt](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/launch-receipt.json)
and [bundle identity](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/retained/bundle/identity.json)
remain historical, immutable records.

[Complete failure retention](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/retention-bundle.json)
verifies all 26 mutable files against remote hashes, exact terminal accounting,
empty driver state and absent results. The bundle consumed **6 GPU-seconds**;
with the infrastructure probes, **usage before the next relaunch was 38 GPU-seconds**.
No job from that deployment remains active, and retention is closed. Preserve the original
frozen source and raw; do not resubmit its nonce or modify the old deployment.

The [independent frozen-source audit](../../run_data/round3-preparation-20260929/campaign-galvani-cgroup/independent-deployment-audit.json)
verified all 45 inputs, 46 archive members, imports, scripts, identities and caps.

Before the final gate, the two failed probes had consumed 30 GPU-seconds.
The reviewed four-minute gate fit within the remaining 270 seconds; its actual
execution used two. Methods, ZIPs, seeds and scientific arms remain unchanged.
Three-way mechanics must still prove distinct GPUs, disjoint CPU/memory isolation
and complete declared policy execution before F1 science begins.

## Previous driver repair and qualified infrastructure

The user explicitly approved the correction and relaunch: “Oh man I missed that
it failed yeah ofc fix and deploy.” The local
[driver patch](../../run_data/round3-preparation-20260929/driver-start-repair/driver.patch)
accepts the controller-created empty private directory while preserving atomic
one-use admission and rejection of stale state. The new regression first reproduced
the old failure through real controller preparation, then passed with the fix.
Repeat starts, stale evidence and concurrent double admission remain refused.
[All 1,795 tests pass](../../run_data/round3-preparation-20260929/driver-start-repair/local-audit.json),
including 52 focused checks; artifact/doctor/catalog/compile/diff audits pass.

The earlier [reviewable relaunch proposal](../../run_data/round3-preparation-20260929/driver-start-repair/proposal.json)
is now implemented in the [approved prepared campaign](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/proposal.json).
Source: `fb4f6186d5809cf8990571379813f1322930b211ed238b83da867d0811fa472f`.
Archive: `d683dbd071ef5c048ccee2f9a8c6368c332be87ea26aff59bc3765a098f04483`.
The [source-bound authorization](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/authorization.json)
and [new controls](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/deployment.json)
bind exact target `...-1510`, the same three scientific ZIPs, all nine assignments,
seeds, full horizons and deadlines. The revised ceiling includes every prior
GPU-second and remains 22 seconds below the original cap.

The [current full audit](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/local-audit.json)
passes **1,795 tests**, with three existing warnings, in **135.55 seconds**;
28 current focused checks and artifact/doctor/catalog/compile/diff checks pass.
The [independent frozen audit](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/independent-deployment-audit.json)
passes 45 inputs, 46 archive members, unchanged scientific packages/assignments,
reviewed driver bytes, exact controls and resource bounds.

The user refreshed MFA, restoring the shared SSH connection. The
[fresh exact Galvani preflight](../../run_data/round3-preparation-20260929/galvani-preflight/relaunch-1510.json)
passed at **15:24:51 Berlin (13:24:51 UTC)**. The source, controls and private
remote root passed [staging and exact hash readback](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/uploaded.json)
at **15:25:02 Berlin**.

Infrastructure **2925966** ran on `galvani-cn213` from **15:26:07–15:26:17 Berlin**,
ended **COMPLETED 0:0**, and consumed **10 GPU-seconds**. Its retained [identity](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/retained/infra-smoke/identity.json)
matches source `fb4f6186…`, nonce `round3-a100-20260929-1510-infra`, exact
Galvani account/partition/QOS, one GPU, 2 CPUs, 8GiB and **00:04:00**.
The [source-bound infrastructure gate](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/infrastructure-validation.json)
passes all **13 retained files** and exact runtime checks. Actual campaign usage
before the new bundle is **48 GPU-seconds**. With its full allocation, the current
maximum is **48 + 3 × 35,100 = 105,348 GPU-seconds**; the 105,578 preregistered
relaunch ceiling remains unchanged.

The old three-GPU bundle **2925981** was registered at **15:27:27 Berlin**
([original launch receipt](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/launch-receipt.json)).
It remained pending, with zero elapsed, no workers and no Objective evaluations.
The user requested independent scheduling if it had not started. After exact
identity verification, the job was held, reverified and cancelled at **16:25:13
Berlin**. Accounting confirms **CANCELLED by 5394**, zero elapsed, no allocation.
[Cancellation and full retention](../../run_data/round3-preparation-20260929/campaign-galvani-driver-fix/retention-cancelled-bundle.json)
verify all 25 mutable files and accounting. Retention is closed; preserve its source
and raw. Never recover or resubmit this terminal job. Total usage remained 48
GPU-seconds. The earlier local later-start-only proposal `e77697a7…` was never
staged and is superseded by the independent-lane deployment below.

## Approved independent lanes

The user refreshed SSH authentication. Fresh
[preflight](../../run_data/round3-preparation-20260929/galvani-preflight/independent-1630.json)
passed at **16:34:57 Berlin**; [private staging and hash readback](../../run_data/round3-preparation-20260929/campaign-galvani-independent/uploaded.json)
passed at **16:35:08**. Current remote root:
`/mnt/lustre/work/gehler/gfh527/learn2design/round3-a100-20260929-1630`.

Source: `e99b44d6c8536e3e31c2fcbab31931a72eec484b20171774303ca233e3ab7024`.
Archive: `0c446049b61c4b1db9b5b9a060b43d1791bae6f25994cf83187602962dbf237d`.
[Authorization](../../run_data/round3-preparation-20260929/campaign-galvani-independent/authorization.json),
[controls](../../run_data/round3-preparation-20260929/campaign-galvani-independent/deployment.json),
[source comparison](../../run_data/round3-preparation-20260929/campaign-galvani-independent/source-review.json)
and [audit](../../run_data/round3-preparation-20260929/campaign-galvani-independent/local-audit.json)
bind all 47 manifest inputs and 48 archive members. **1,804 tests pass**, with three
existing warnings; nine focused lane tests include real controller preparation,
independent staggered starts, full near-cap phase sequences and repeat-start refusal.
Workers, validators, runtime policy, scientific ZIPs and nine assignments are unchanged.
New lane orchestration is frozen in `lane_driver.py` and `lane_deployment.py`.

Infrastructure **2926281 COMPLETED 0:0**, elapsed **00:00:10**; its
[source-bound validation](../../run_data/round3-preparation-20260929/campaign-galvani-independent/infrastructure-validation.json)
passes all 13 retained files. Total actual usage before science is **58 GPU-seconds**.

| Method | Job | Verified state at 21:15 Berlin |
|---|---|---|
| S | 2926282 | RUNNING F2 on galvani-cn221; scoring since 21:01:47 |
| N | 2926283 | RUNNING F2 on galvani-cn226; scoring since 21:04:36 |
| R | 2926284 | RUNNING F2 on galvani-cn213; scoring since 21:13:12 |

The [latest monitoring receipt](../../run_data/round3-preparation-20260929/campaign-galvani-independent/monitoring/20260929T191512Z.json)
confirms all three full F1 arms completed and passed on-node validation. Complete
F1 and mechanics raw are retained locally and pass frozen-source, raw-hash
validation; immutable receipts are under `retained/lanes/{S,N,R}/`.

| First-case endpoint | S | N | R |
|---|---:|---:|---:|
| Feasible loss, lower is better | −0.1642674522 | **−0.3980800109** | 0.0033944974 |

F1 paired deltas: N−S **−0.2338125587**, R−S **+0.1676619496**,
R−N **+0.4014745083**. N wins this case; R loses to both. This is one
case with one optimizer seed, not the two-case decision or a hidden-score forecast.
F1 scoring began at **16:57:17 / 16:59:58 / 17:08:49 Berlin** for S/N/R.

All three lanes automatically advanced into F2. Verified scored starts are
**21:01:47 / 21:04:36 / 21:13:12 Berlin**, and nonempty traces confirm evaluation.
Their full four-hour endpoints are expected around **01:02 / 01:05 / 01:13
September 30**, followed by finalization and validation. Final evidence is expected
shortly afterward if those checks pass. Runtime compatibility fingerprints match
across all six arms; distinct nodes/CPU assignments remain possible timing
confounders. Hard allocation ends remain **02:23:21 / 02:25:52 / 02:34:53**;
these are limits, not completion estimates. Three of six science arms are complete.

The [launch receipt](../../run_data/round3-preparation-20260929/campaign-galvani-independent/launch-receipt.json)
and retained `lanes/{S,N,R}/identity.json` bind source, script, nonce, resources
and exact job IDs; live Slurm identity checks pass. Reconnect immutable observer
tasks only; never submit duplicates. Each lane's compute-node driver performs its
own mechanics gate, full F1, validation, full F2 and final validation without SSH.
Runtime compatibility must hold within each lane; retain and report any node/CPU
or timing differences between independent allocations when interpreting comparisons.

Heartbeat `round-3-galvani-campaign` follows these three exact jobs, stays quiet
when unchanged and stops after complete evidence and candidate decision. Historical
roots and all prior source/raw remain untouched. Three of six full science arms have validated; retention remains open.

## Scientific decision

R remains the provisional nominee. Select between R/N using both complete fresh
means and report comparisons against S, each per-case effect and sensitivity to
either case. Keep the old A100 selected panel separate. These Galvani runs do not
establish H100 transfer. Submission 213 and its manifest remain unchanged.
