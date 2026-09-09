# EXP095 topology381 terminal and EXP096 first arm running

Reconciled 2026-09-07T23:12:57.048903+02:00. Cluster Galvani, Slurm user gfh527/account gehler.
All scheduler actions were read-only; no new job, cancellation, push or upload.

## Validated results

| Topology | Method | Four-hour feasible loss | Evaluations |
|---|---|---:|---:|
|381|native rank4|0.18294052924427356|83120|
|381|submission48 control|3.7468731916563924|38981|
|382|submission48 control|1.0453494766750069|38940|

381 native-minus-control delta **-3.563932662412119**. Native wins all five completed
377–381 development pairs. The large rescue adds breadth but does not establish
hidden rank or authorize promotion.382 native is still running, so its control
is excluded from paired summaries.

Source `b4115af752540889977c1ff0cfe0560990073a4fe153105acf9d92fbcbc45568`. Each completed row was validated by protocol/phase/
analysis modules loaded from its own exact archive after every archive member
matched the source manifest. Remote/local raw, probe and validation hashes match.
Independently reconstructed finite-feasible minima at≤14400s agree with the
stored validation. Method and shared-allocation identities/runtimes match;
runtime fingerprints, evaluator, corpus exclusion, canonical donor coverage,
zero-evaluation entry and GPU-free parent gates passed.

New validation/hash records are `heartbeat-20260907-2305-*` under:

- `run_data/exp095/exp092-breadth381-20260907-133239-b4115af7/`
- `run_data/exp095/exp092-breadth382-20260907-133314-b4115af7/`
- `run_data/exp096/exp092-fixedlr377-20260907-170813-c578d754/`

## Scheduler and successor evidence

381science2856936 COMPLETED0:0 at22:20:20CEST,29347s =
8.151944444 GPUh. Successor smoke2857761 completed0:0; fixedLR377science
2857762 started22:20:43CEST.382science2856938 remains RUNNING, now native rank4.
Exactly two owned GPUs are allocated; all eight pending smoke/science jobs in
EXP096/097 retain their intended afterok dependencies. Full scheduler/accounting
bytes: `run_data/exp095/heartbeat-20260907-2305-reconcile.json`.

FixedLR source `c578d7546253ba2a1f066d701c2152e3ac969ae73d59d16687bc1784de52c777` matches its archive.
Its own runtime/corpus/zero-evaluation/parent gates pass; base and seed identity
match frozen native377. First evaluated batch identity is not in the startup
probe: wait for its first checkpoint or terminal row before a paired claim.
NumPy, fonttools, pip, plotly and tqdm normalized RECORD hashes differ from the
historical reference despite matching versions/metadata. Retain these differences
and allocation/instrumentation provenance; do not call executions byte-identical.
No fixedLR loss endpoint or causal conclusion is available this pass.

Expected full endpoints: fixedLR377 around02:30–02:45CEST and native382
around02:50–03:10September8, subject to runtime/queue variation. Existing EXP097
chains remain booked through09:00 and beyond. No extra successor is needed.

## Terminal closure

For381,38 terminal scientific/controller/observer/log files were fetched and
hash-verified, plus the source archive. Both detached observers reported success;
controller summary/result hashes match. Exact smoke/science accounting and queue
absence were rechecked. Only the exact successful381 remote root was removed;
remaining campaign bytes0. All nonce tombstones and failed roots stay untouched.
Closure: `run_data/exp095/exp092-breadth381-20260907-133239-b4115af7/cleanup-20260907-2314.json`.
An initial cleanup check stopped before mutation when the completed smoke had
aged out of squeue; exact sacct identity plus a successful queue-exclusion query
resolved it. This was an observation-check issue, not a scientific failure.

## Next decision and deadline

Finish382, then EXP096/097 against their frozen historical references. Preserve
five untouched4h candidate/reference pairs (40scienceGPUh),8h transfer/repeat,
September9 18:00CEST freeze and September12 noon packaging. No new mechanism
should displace final-candidate repeat or confirmation.

The official portal API used by its public page was rechecked: phase13 remains
Current and ends2026-09-13T11:59:00Z = September13 13:59CEST. Retained response
`run_data/round2/portal-20260907-2310.json` and adjacent provenance bind its bytes.
[Official phase page](https://submit.learn2design2026.com/competitions/4/#/phases-tab).
