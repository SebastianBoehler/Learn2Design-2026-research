# EXP107: valid full development, candidate fails qualification

All four four-hour endpoints pass frozen-source validation. The reset-age
candidate wins topology385 and loses386; mean candidate-minus-native loss is
**+0.003207401606322491**. The unchanged gate requires both deltas below zero
and mean at most−0.02. Both requirements fail. Close this candidate without
confirmation, tuning, replacement seeds or a sibling experiment. The40scienceGPUh
plus12overhead/contingency confirmation reserve remains unused. No EXP108 seal,
deployment or evaluation occurred; submission48 remains unchanged.

## Full results

Lower loss is better. Each arm starts from scratch with14400scoredseconds.

| Topology | Candidate | Native | Candidate−native | Decision |
|---|---:|---:|---:|---|
|385|0.21835964883366793|0.4172279350173308|−0.19886828618366287|Candidate wins|
|386|0.334478529837643|0.12919544044133513|+0.20528308939630785|Candidate loses|

| Topology / method |1h|2h|3h|4h|Evaluations|
|---|---:|---:|---:|---:|---:|
|385 candidate|0.4356331263|0.3657965226|0.2665428326|0.2183596488|125352|
|385 native|0.4284114774|0.4222664000|0.4183236841|0.4172279350|125592|
|386 candidate|0.4233009600|0.4147046932|0.3559871101|0.3344785298|119424|
|386 native|0.4747782456|0.42757158499|0.1872496358|0.1291954404|119664|

The3h column is reconstructed from finite feasible raw trace entries at or before
10800seconds; other columns reproduce the validated checkpoint values. Native386
was behind the candidate at2h and substantially ahead by3h. The full horizon
therefore changes the interpretation of early progress. Evaluation counts are
similar within each pair; they do not explain the loss difference by themselves.

## What was verified

Validation runs inside each complete SHA-verified original source archive, with
the archived package first on the import path. It reconstructs raw losses,
evaluation counts/clocks, both native selection stages, correction ages and reset
masks, scheduled-kick recovery and finite post-clear updates. All four endpoints
are finite and feasible. All four arm wall times are below16200seconds.

The complete1024-candidate pools and16selected starts are byte-identical within
each topology pair. Source, evaluator, seeds, base and same-allocation runtime
identities pass. Feasibility flags, initial fingerprints and merits match; three
topology386 screen losses differ by at most8.881784197001252e-16. No claim of
bitwise trajectory equivalence is made. The existing screen-warmup OOM recovery
is retained in the logs; endpoint validators and numerical/overhead probes pass.

Both science and smoke controller records, exact submitted script hashes,
outcomes, detached observers, stdout/stderr and terminal Slurm accounting pass.
Science385 ended06:26:10CEST; science386 ended06:28:39CEST, September10.

This is two-topology development evidence on Galvani A100, with one optimizer
seed per topology and counterbalanced same-allocation order. It establishes a
failed qualification gate for this frozen candidate, not a universal judgment
about correction-age policies or an H100/hidden-leaderboard result. EXP106's
successful mechanism diagnostics remain valid and did not establish efficacy.

## Closure and accounting

| Topology | Smoke job / seconds | Science job / seconds |
|---|---|---|
|385|2864281 /0|2864282 /29514|
|386|2864283 /0|2864284 /29614|

All four jobs completed with exit0:0. Actual allocation use is59128GPU-seconds,
or16.424444444GPUh, including setup and smokes. Each exact job was charged once
under the shared usage lock; both EXP107 reservations were released. Cumulative
recorded Round2 use is230.056388889GPUh and no active campaign allocation remains
in the local ledger.

All92 captured files plus both complete source archives/manifests were retained.
Fresh exact accounting and owned-queue exclusion, source/archive and retained-file
hashes passed before removal of only the two successful registered roots.
Permanent nonce tombstones were retained and rehashed. Cleanup receipts record
zero remaining campaign bytes. Never remotely poll, reclean or redebit these
removed roots. All later review can use the retained local evidence.

## Evidence and next action

- Validation: `run_data/exp107/terminal-validation-20260910-0644.json`.
- Capture: `run_data/exp107/terminal-capture-20260910-044414.json`, SHA256
  `0594e33775e0693007500dd8ba19427f6d43e15115cd27dc8af7c6459fdcb02f`.
- Accounting: `run_data/exp107/usage-20260910-0647.json`.
- Each deployment's local root retains `cleanup-20260910-044541.json`, its intent,
  exact cleanup code and transport result; immutable pointers are `latest-385.json`
  and `latest-386.json` in `run_data/exp107/`.
- Frozen scientific source:
  `ed7774355abc6423847e3003eee309c0a2f9f2a18db6d686695a2e4ef6aa0b20`.
- Preregistration: `lab/reset_age/preregistration.md`; approved plan:
  `docs/research/2026-09-09-overnight-plan.md`.

The review result is ready ahead of Thursday09:00. The remaining morning
follow-ups cover local evidence/report completeness only. There is no eligible
new submission package from this campaign. Any different intervention or official
submission change needs a new user instruction.
