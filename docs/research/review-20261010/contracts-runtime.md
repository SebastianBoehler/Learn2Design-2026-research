# Objective and runtime review — October 10, 2026

Jonas Keller, fictional engineering lens. Independent first pass; no new persona
reports were read. Authority: local evidence review and future-source planning.
No Objective evaluation, remote inspection, launch, cancellation or frozen edit.
The parent owns the transferred monitor and current capacity readback.

## Decision

The 88 four-hour endpoints reproduce from retained raw files. Their scientific
closure survives the controller failures. MAL5's extra-search mechanism remains
unidentified: six runs execute no extra batches, yet already differ during the
initial audition. A larger panel improves performance evidence but cannot fix
that attribution gap. Qualify a common prefix and complete future trace before
calling any measured gain the benefit of extra search.

Keep byte-exact prepared packages as performance arms. A driver can preserve
existing histories; it cannot recover candidate origins or optimizer states that
the producer never records. A causal diagnostic needs a separate, narrowly
instrumented future source, with recording cost included in its scored clock.

## Evidence reproduced locally

Frozen cutoff: **October 10, 08:18 Berlin**, not a fresh scheduler observation.
The independent [audit receipt](../../../.journal/day-review-20261010/jonas-static-audit.json)
lists every endpoint, its raw hash, script identity, phase summary and package.
Its input snapshots are
[original](../../../.journal/claude-continuation-20261009/snapshot-20261010T061834893067Z.json)
and [recovery](../../../.journal/claude-continuation-20261009/recovery/snapshot-20261010T061831Z.json).

| Item | Reproduced result | Limit |
|---|---|---|
| Four-hour science | 74 successful originals + 14 registered replacements | Long runs excluded |
| Curves | Finite, ordered, strictly improving; exact minima equal endpoints | Improvement history, not every evaluated point |
| Seeds/budget | Exact topology and optimizer seeds; 14,400 seconds | One seed per these topologies |
| Raw and scripts | Result/receipt hashes, specs, identity and batch bytes match | Does not replay floating-point physics |
| Original worker failures | 14 retained OOM allocations, no result | No loss imputed |
| Controller timeouts | 19 retained failures; 17 completed science workers have separate observer closure | Two x16 workers unresolved at cutoff |
| Source observations | 42 local files match the 42 observed remote hashes | Large remote assets were not rehashed |
| Prepared packages | Both ZIPs and every member reproduce their manifests | Static qualification only |

All 88 best visits lie inside their own budget. The last best visits range from
0.366 to 325.479 seconds before expiry. Removing the final minutes would alter
the measured endpoint. Optimization-call wall times are 14,626.613–14,694.030
seconds. These include warmup but exclude earlier imports, problem construction
and package loading; they are not complete container-runtime measurements.

The [integrated checker](../../../.journal/claude-continuation-20261009/recovery/check_results.py)
also verifies unchanged science commands, parent failure, allocated CUDA device,
Python/package versions and no duplicate policy/context selection. The original
checker alone omits the 14 replacements. Neither checker claims bitwise method
replay or component causality.

The [114-attempt index](../../../.journal/day-review-20261010/receipts.csv)
contains 95 originals and 19 recovery attempts: gate, four manager attempts and
14 workers. The CPU1 manager failed before receiving a numeric ID. Managers
2952572 and 2952627 were cancelled; CPU3 manager 2952629 completed. Their outcomes
remain distinct from science. The replacement registry fixes one child per failed
parent; it is not best-of-retry selection. See
[registry](../../../.journal/claude-continuation-20261009/recovery/registered-replacements.json)
and [manager closure](../../../.journal/claude-continuation-20261009/primary-comparisons-complete-20261010T043924377671Z.json).

## Objective contract and clock

Official upstream was checked directly today. The scored clock begins at
`start_logging()` and lasts four hours. Submission work after that call counts.
Only Objective-provided warmup is free; custom raw-callable compilation is
charged. The container has a separate 4 h 30 min cap. Public metadata, additional
modules and pretrained assets are permitted. The submission must use the supplied
Objective and avoid simulator imports/private bypasses. The H100 resource limits
and published batch-scaling examples do not restrict every method to batch eight.
[Official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md).

The inspected frozen MAL5 module uses public `problem_spec`, bounds and
optimization pairs, sets its mapping before warmup, then calls `start_logging()`
before building/evaluating starts. Screening and audition use public aux calls.
The baked policy does not activate its optional raw-callable L-BFGS path. Reading
private mapping state in the research runner occurs after optimization when
exporting the saved feasible design; that code is outside the submission.
[Module](../../../run_data/structgen-20261009/mal5-v4c4/package/submission.py),
[frozen runner](../../../run_data/protected-20261007/stage-x15/repo/lab/submission_clean/arm.py).

Feasible batched minima require full feasibility arrays, not a representative
point chosen by total loss. The runner requests `batched_loss`,
`batched_is_feasible` and batched parameter histories, then selects finite feasible
entries together. This matches the documented recording distinction.
[Official Objective reference](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/Objective-API-Reference.md).

**Timestamp limit:** local installed dfbench 0.3.3 samples elapsed time in `_log`
before reducing JAX outputs inside `_log_evals`. That source has no explicit
`block_until_ready` before the timestamp. Thus a logged host timestamp alone does
not prove GPU completion at that instant. The remote receipts retain package
versions, not those exact evaluator source bytes. This is a future qualification
question, not evidence of historical illegal evaluation. Keep Objective timestamps
and synchronized call-return times as separate fields. Never retroactively change
the frozen score or impose a new private clock.

## Source identity has several layers

| Layer | Evidence needed | Current state |
|---|---|---|
| Optimizer | Exact regular module | 449 `f9838fc7`; MAL4 `5377ee6f`; MAL5 `c9ed5fc8`; MAL5X `fd9f9998` |
| Assets | Dataset, canonical index and library bytes/order | Local full ZIP hashes checked; remote 42-file check includes libraries only |
| Runner | Loader, feasible-minimum/curve exporter and imports | Frozen `arm.py`, `diag.py`, `runlocal.py` checked |
| Task | Command, batch script, seeds, horizon and nonce | Exact retained script/spec/identity |
| Runtime | Evaluator source, wheel identity, devices, limits and environment | Recovery admission is stronger than original bare GPU-name logs |
| Observer | Snapshot and receipt/closure validation | Distinct from executed optimizer and worker |

The shared `ee05bc8d` task source marker is computed by the
[plan's source list](../../../run_data/protected-20261007/stage-x16/repo/lab/r3_replay/plan.py).
It covers selected research Python files plus the rank4 source. It does **not**
identify the selected MAL package or library. All variants can carry that same
marker. Use the package member hashes and the task command together; do not label
`ee05bc8d` “the MAL5 source.” The separate 42-file scope partly closes this gap.

The recovery entry records actual Python, packages, GPU UUID/driver, CUDA-visible
device, cgroup and job environment. Originals do not have equivalent admission
receipts. Shared-node load and compiler timing can affect wall-clock allocation
even with matching seeds. A100 science is not H100 transfer qualification.
[Runtime entry](../../../.journal/claude-continuation-20261009/recovery/stage/entry.py),
[ML Cloud contract](../../operations/mlcloud.md).

**Actual hardware:** all 88 arms report **NVIDIA A100-PCIE-40GB, 40,960 MiB**.
The 74 originals report this in worker stdout; the 14 replacements additionally
have allocated runtime/JAX receipts. Counts are 24 clean, eight MAL3, eight
MAL3-v4, eight MAL4, 24 MAL4-v4 and 16 MAL5. None of the three primary paired
contrasts changes recorded GPU class or memory. Per-arm node and receipt type are
in the independent audit. This excludes a recorded A100-class change as the
explanation for the six no-extra differences; it does not establish equal load.

For future contemporaneous pairs, bind the exact public problem specification,
bounds and optimization-pair order; both seeds; intended package difference and
all asset bytes/order; evaluator source fingerprints, runtime/driver/X64 settings;
mapping, save configuration, batch shapes and warmup path; GPU model/memory/count,
CPU/RAM limits; native scored horizon and complete feasible history. Retain node,
date and setup/throughput observations. Block paired starts across contemporaneous
allocations; do not silently pool different A100 classes. The current generic
“one A100” retry gate is less specific than this future comparison contract.

Historical cells also need retained initializer/public-base identity, execution
date, resource/accounting closure and exact package/runner source. Where those
fields differ or are absent, retain a contextual comparison or rerun the matching
control. Missing fields cannot become matching fields through a common variant
name. A historical cell is not a fresh contemporaneous randomized control.

## MAL5 attribution: observed pre-search divergence

All six `extra=0` comparisons have different admission merit or slots. Five finish
90 initial audition steps in both arms. Their mean endpoint difference is
−0.028427494. This is a selected descriptive subgroup, not an effect estimate.

For T1760850142 / optimizer 20261015, both summaries report 3/3 rungs, 90 steps
and 1,687 seconds. MAL5 reports audition best 0.015 and seven native admissions;
MAL4-v4 reports 0.241 and nine. MAL5's endpoint improves by 0.049621368.
The divergence precedes any extra batch. Its first four best-curve values match
exactly, but that compressed curve cannot locate the first differing evaluation.

For T1562310386 / 20261014, MAL5 finishes 90 steps in 1,738 seconds; MAL4-v4 stops
at 49 steps in 1,801 seconds. Its 30-minute cap clearly changes executed work.
This shows why matched seeds do not guarantee matched audition effort.
[All paired summaries](../../../.journal/day-review-20261010/jonas-static-audit.json).

Static MAL5 adds remainder-array construction even on a hit that executes no
extra batch. Subsequent learning rate, selection and kicks depend on Objective
progress. These are possible timing channels. They do not explain the measured
pre-admission merit differences by themselves. Other explanations include small
numerical changes amplified by the audition, compilation/resource variation, or
an unobserved source/input mismatch. Determine the first differing input, result
or pruning decision before choosing among them.

The existing [MAL5 test](../../../lab/tests/test_structgen.py) checks source text,
configuration and syntax. It does not execute no-extra equivalence or the extra
batch mechanism. Passing it cannot supply the missing common prefix.

## Prepared packages

- **MAL5-old:** exact `c9ed5fc8` optimizer plus old `23dc8097` library;
  145 entries / 58 topology strings. It completes the missing algorithm/library
  factorial cell. Compare with MAL4-old and MAL5-v4 on identical future seeds.
- **MAL4-union:** exact `5377ee6f` optimizer plus `36f406c6` union;
  216 entries / 88 strings. It tests coverage under the fixed audition cap.
  The whole-policy comparison includes changed candidate order and competition.
  “Union” does not imply monotone endpoint improvement.

[MAL5-old manifest](../../../run_data/day-review-20261010/prepared/mal5-old-library/manifest.json),
[union manifest](../../../run_data/day-review-20261010/prepared/mal4-union-library/manifest.json),
[static-only receipt](../../../run_data/day-review-20261010/prepared/static-validation.json).
These preserve optimizer bytes. No runtime result or H100 qualification exists.

## Long workers: separate validation contract

| Job | Variant / topology / optimizer | Scored horizon | Scheduler limit |
|---|---|---:|---:|
| 2951815 | MAL5X / 1421832150 / 20261010 | 28,800 s | 8 h 45 min |
| 2951816 | MAL5X / 3055352 / 20261012 | 28,800 s | 8 h 45 min |
| 2951817 | MAL4-v4 / 1563879840 / 20261016 | 43,200 s | 12 h 45 min |
| 2951818 | MAL4-v4 / 286471430 / 20261016 | 43,200 s | 12 h 45 min |

The [frozen plans](../../../run_data/protected-20261007/stage-x16/x16-plan.json)
and [harvest plan](../../../run_data/protected-20261007/stage-x16/x17-plan.json)
bind exact commands, two CPUs, 32 GiB, one GPU and normal QOS. At the review cutoff
all four are RUNNING; complete terminal raw is unavailable locally.

After retrieval, validate exact budget/seeds/package/runner/script, finite feasible
curve, ordered times, endpoint equality, bounded design, accounting and raw hashes.
For timed-out controllers use the retained pretimeout witness and distinct observer
closure. Preserve controller failure. The four-hour checker deliberately excludes
these jobs and cannot supply their scientific verdict.

MAL5X uses a four-hour audition cap with an effectively unreachable hit threshold,
inside an eight-hour optimization run. It still prunes within each batch and can
stop when its finite pool is exhausted. Its no-hit result cannot prove physical
impossibility. The long learning-rate horizons differ from a four-hour policy;
their four-hour prefixes are not matching four-hour controls.

The MAL5X producer appends `ma5:` batch entries, but the frozen serializer keeps
only the final 80 non-donor phase entries and excludes `ma5:` from `key_phases`.
Later continuation can erase every batch entry. Final `ma:` summaries and complete
feasible curves may survive; absent batch records must remain absent.
[Producer](../../../lab/structgen/adaptive.py),
[frozen serializer](../../../run_data/protected-20261007/stage-x16/repo/lab/submission_clean/arm.py).

## Concrete future source and qualification plan

1. Freeze a **new** campaign directory. Copy prepared ZIPs without altering them.
   Add a separate driver/serializer and manifest, each under roughly 300 lines.
   The manifest binds package members, input seeds, exact argv, runtime/evaluator
   source fingerprints and artifact schema. Reuse existing provenance collection.
2. Preserve complete existing phase logs and every evaluated parameter/loss/
   feasibility record. Write immutable event chunks plus a final hash index.
   Publish a chunk only after its arrays and metadata are flushed successfully.
   Retain incomplete-run chunks; classify writer failure explicitly.
3. For causal diagnostics only, derive a separate traced module with audited
   event hooks. Record candidate ID/origin/order/parent/rotation; coordinates and
   merit/feasibility; rung, step, survivors and admission; PRNG key; moments and
   moment resets; feasible incumbent's evaluation and candidate lineage. Record
   each extra batch durably when it finishes. A driver-only fix is insufficient.
4. Record Objective elapsed time, host start/return time, synchronized completion,
   phase duration and recording duration. Recording remains charged. Bind call
   indices to Objective histories; do not introduce an unlogged raw evaluator.
5. Zero-evaluation qualification: reject truncated chunks, missing arrays, changed
   hashes, duplicate event IDs and unresolved candidate references; replay every
   pruning/admission decision and final feasible minimum from a real trace fixture.
6. GPU qualification: traced/untraced **same-source** comparison first; then
   MAL4-v4/MAL5 common-prefix comparison. Use T1760850142 / 20261015 (no-extra
   pre-search divergence) and T1562310386 / 20261014 (cap-dependent work).
   Keep `max_time=14400` in both. An explicitly labelled partial diagnostic may
   stop after admission plus initial continuation; reserve at most 4,200 charged
   seconds per diagnostic arm, plus warmup. Four initial arms cost at most
   16,800 charged GPU seconds; they are not four-hour performance samples.
7. Qualification succeeds when complete initial candidates/results/states agree
   up to the first intentional intervention, or the first divergence is explained
   and reproducible. Measure recording overhead and cap effects explicitly.
   A cap-crossing traced run remains useful diagnosis but fails equivalence.

The expanded performance schedule can run byte-exact packages once their own
loading/runtime checks pass. Trace qualification need not veto unrelated legal
methods, but failed trace qualification prevents causal claims from traced arms.
Counterfactual continuations must share a full state and the same remaining
14,400-second total horizon; their source manifest must identify the fork and
charge prefix, intervention and refinement. Separate full-budget ordinary runs
answer whether the proposed policy actually wins under its native clock.

**Strongest objection:** scaling without a common prefix can make an unsupported
mechanistic story more precise. **Strongest supported insight:** recovery preserved
the complete intended cohort and scientific validity without inventing controller
success; neither the failed parents nor the long horizons need contaminate it.

Validation: independent raw/ZIP/source audit passed with zero Objective/remote
calls. Repository-wide `make audit` is owned by the parent for the combined review.

## Future worker implementation and cross-review

Prepared [entry](../../../lab/day_review_20261010/entry.py),
[infra gate](../../../lab/day_review_20261010/infra.py),
[worker](../../../lab/day_review_20261010/worker.py) and
[lossless history codec](../../../lab/day_review_20261010/history.py).
The wrapper preserves packaged optimizer bytes and the existing SaveConfig.
It exports every saved history and the complete phase log after optimize,
without further Objective measurements. Exclusive receipts and hashes bind
manifest, code, package, runtime, endpoint parameters and numeric histories.
CUDA-visible ordinal maps through PCI to the exact NVIDIA UUID/model/memory;
Python, evaluator source, numerical RECORD/METADATA identity, driver, CUDA and
environment must match the infrastructure gate. Actual late starts skip science.
Producer-emitted candidate/relock JSON is separately hashed when present;
absence remains explicit. Acquisition records cannot establish final solver ancestry.

Nadia's A/D shared-prefix requirement is supported. Equal seeds alone cannot
isolate finalist admission; raw states, candidate calls and charged clock must match.
Her six-arm attribution proposal needs a separately qualified producer protocol.
The generic worker retention does not qualify that causal intervention.
Ten worker tests use actual retained arrays, endpoint/runtime and package fixtures;
eight manager tests pass alongside them. No Objective or allocated GPU execution
was performed locally. Allocated infra and 2,100-second package gates remain
required. Gates must show actual transitions; their changed horizon is mechanics evidence.
Terminal export adds host memory, disk traffic and wall time; measurements are
reported in each result. There are no driver hooks inside the charged optimizer loop.
