# EXP106/107: correction age at existing native moment clears

User approved the complete staged plan on September9,2026 in task
01a086de-8014-7cb3-bb14-29e377eb545c, including conditional confirmation. This
protocol freezes diagnostics and development; confirmation coordination/panel
sealing must additionally satisfy the approved overnight plan before dispatch.
No Codabench upload is authorized. No new variant or failed-job replacement.

## Scientific contrast

Public rank4-associated compatible source SHA256:
54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3.
Public original, dataset and canonical index are bound by
`lab/public_reference/assets.json`. Preserve all author/license notices.
Adam correction follows Kingma/Ba; local-clock prior work is Ellis etal.,
Adam on Local Time,NeurIPS2024. The proposed optical application is ours;
no claim to invent local time or to have demonstrated a gain yet.

`patch.py` requires unique exact source anchors. Both resulting source strings
are identical except `corrected=False` versus `corrected=True`. Shared hooks
record exact existing clear events and first100 post-clear updates. Native
uses global `step`; candidate uses per-slot age for both bias denominators.
Both retain native betas(.9,.99), clipping, LR decay, RNG, donor proposals,
1024-screen/16-start selection, deme policies and selection fractions(.5,.8).
All-slot native selection clears every age; kicks clear the exact moment mask.
NaN rescue does not clear age. FreshAlgorithm creates new underlying native
state on each optimize call in both arms. Resume/extra optimizer overrides denied.

## Arms and clocks

- EXP106 diagnostic383: candidate then native;384: native then candidate.
  Optimizer92301/92302, proposal92401/92402. Each arm stops at5400scoredseconds
  through PrefixObjective; nominal max_time/progress remain14400seconds.
- EXP107 development385: candidate then native;386: native then candidate.
  Optimizer92109/92110, proposal92209/92210. Each arm14400scoredseconds from
  scratch. Target bases bound by bases.json and zero-evaluation metadata.
- All arms use exact public Objective, evaluator identity from public_reference
  protocol, float64 and one A100-PCIE40GB. Full runtime identity must match the
  same-allocation probe. Different allocations retain their distinct node/UUID.
- Full initial proposal pools AND selected starts must match within each pair.
  Every evaluation is logged. Score only finite feasible observations at/before
  the stage cutoff. Scored endpoint tolerance is120seconds for native batch
  overrun/safety stopping; prefix never counts as a full endpoint.
- Provided pre-start Objective warmups remain permitted; custom target work,
  screening, bookkeeping and observation after logging consume scored time.
  Per-arm4h30 cap for full runs; diagnostic wall cap2h.

## Gates

Before launch: focused source/reset/clock/lifecycle tests,104control-plane tests,
zero-evaluation target/corpus/base checks and an own-source infrastructure smoke.
Benchmark correction bookkeeping on16×256 synthetic arrays without Objective
evaluation. Conservative native iteration reference1second; require added
correction cost<=.01seconds(1%). Preserve raw timing samples and GPU backend.
Both arms receive identical observational work. Report actual overhead separately.

EXP106: own source/runtime/clock/count/screen checks, exact age reconstruction,
scheduled kick at progress.32 observed, and100 following update samples. A missing
mechanism, nonfinite post-clear update, invalid validator or implementation
failure denies further spend.
Ordinary native-handled nonfinite gradients or current infeasibility alone do
not establish a bug. No loss-based efficacy rejection from90minutes.

EXP107: four valid full endpoints with both selection events; both paired
candidate-minus-native losses<0 AND arithmetic mean<=−.02. No tuning after
prefix data, no selective retry. n=2development is not hidden-rank confirmation.
Only a pass permits the unchanged candidate to reach the approved five-group
confirmation gate. Reserved1000001–1000005 are forbidden for development/donors.

## Operations and accounting

Exact target: SSHmlcloud-galvani, clustergalvani, usergfh527, accountgehler,
partitiona100-galvani, QOSnormal. Two concurrent one-GPU lanes,4CPU/32GB each.
EXP106 science caps3h30 per lane; EXP107 caps8h45 per lane; each own smoke5min.
Science totals6+16GPUh; allocation ceilings7.1667+17.6667GPUh. Confirmation
40science+12overhead/contingency remains separately protected.

New names/roots under `/mnt/lustre/work/gehler/gfh527/learn2design/exp106-*`
or `exp107-*`, nonces and source/script hashes are no-clobber frozen locally
before mutation. Exact returned job IDs are persisted before release by the
existing held-submit controller and monitored through resilient remote tasks.
Never resubmit an uncertain nonce. A failed smoke blocks science admission.
Latest EXP106 first/second scoring startWednesday20:20/22:00; late
queued diagnostics stop before scoring. Latest EXP107 first scoring
startWednesday23:50 and secondThursday04:00; missing this invalidates the
nominalThursday09:00 review target. Friday07:00 absolute deadline applies to all
later work; complete remaining schedule must fit before admission. Delays never
justify a shortened full arm. Local/remote observers do not retain GPU contexts.

Cleanup scope: only successful exact deployment roots after fetching raw rows,
screen arrays, source archive/manifests, probes, controller/observer outcomes,
stdout/stderr and terminal accounting. Preserve failures and nonce tombstones.
Debit every exact allocation once, including setup and smoke. No other user or
task's jobs/processes/resources may be modified.

The detailed sequence and confirmation amendment remain in
`docs/research/2026-09-09-overnight-plan.md`. Approval is already granted; no
second permission prompt is needed for its conditional stages when all frozen
gates pass. A different intervention, additional resource or upload needs new
authorization.

## Retained-source validation

Revalidate fetched rows from a subprocess rooted in the complete hash-verified
source archive, with that snapshot first on sys.path and no live lab modules
loaded. The historical three-module frozen-validator helper is insufficient
because this validator imports reset_age modules by absolute package name.
Retain original archive, per-file manifest, raw hashes and validator output.
