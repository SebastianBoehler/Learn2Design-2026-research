# Deadline-panel execution readiness

September 28, 2026. Local source inspection and CPU checks only. No cloud resource
was inspected or launched. Submitted ZIP 213 and retained campaign raw are unchanged.
The [proposed allocation](evidence/2026-09-28-deadline-plan.json) is a separate
decision from this worker's availability.

## Decision-changing check

Can a new four-hour comparison execute the intended complete policy, charge its
extra observation work, retain useful measurements after a process failure, and
keep diagnostic failures separate from the endpoint? The cleaned general harness
provides the method/API/scoring boundary. It alone is insufficient as a remote
four-hour execution boundary: it does not enforce a process deadline or write
periodic curves. A small campaign-local adapter now supplies the latter.

## Exact methods and runnable entrypoints

`lab.deadline_panel.methods:build` accepts JSON-safe `package` and `method`
arguments, converts the package path explicitly, and reuses
`lab.probe_allocation.variants.load`. It accepts only this proposed comparison's
five methods; it imposes no topology power-count, donor-overlap or history filter.
The worker separately preserves seed 428's user-reserved status.

| Method | Exact complete policy | Source fork prefix |
|---|---|---|
| S | Submission 213's 16-chain donor-screened Adam; eight reset-age and eight native correction clocks | `aa26cd256128` |
| N | Same complete attributed native recipe and shared correction observation; all native/global correction clocks | `b142e6dfd1e3` |
| R | S plus initial best 64 starts, each refined for 24 evaluations | `7d2c450b896f` |
| C | S plus initial best 64 refined for 12 evaluations, then best 32 for 24 more | `081c2ba6dc08` |
| U | S plus initial best 64 refined for 12 evaluations, then independently random 32 for 24 more | `cfbdb304d373` |

R/C/U each spend 1,536 extra evaluated points. C/U preserve moments and their age
at the 12-evaluation boundary and retain all 64 best visited points. U uses the
historical isolated selection RNG seed 130201; changing the optimizer seed does
not randomize that selection mask. These are adaptive **initialization** policies,
not continuing allocation between live chains. They retain S's later selection,
restart and wall-clock learning-rate policies.

All use the exact `rank4_compatible.py`, `dataset.h5` and `canonical_index.npz`
bytes from submitted ZIP 213. Their hashes are checked before evaluation. The
four current `reset_age` helper files also match the submitted ZIP byte for byte.
This identifies the local submitted source, not the unavailable organizer-repaired
source actually run in Round 2. N includes the same observational patch as its
historical contemporary native comparisons; it is not uninstrumented upstream N.

The small worker is the preferred campaign entrypoint:

```bash
JAX_ENABLE_X64=1 .venv/bin/python -m lab.deadline_panel.worker \
  --package run_data/night-refine/metadata-package \
  --method C --topology-seed 1276646315 --optimizer-seed 928101 \
  --output run_data/deadline-panel/arm-6
```

This is a command template, not a launched run. The output directory must not
exist. For a mechanics prefix, add `--stop-seconds 600`; the policy still sees
the nominal 14,400-second schedule. `horizon.json` reports requested stop, actual
elapsed scored time and an endpoint clipped to that prefix. A returned optimizer
alone does not establish completion of a planned four-hour policy.

For construction or a separate development experiment, use
`lab.experiment.run(build, ..., parameters={'package': ..., 'method': ...},
source_files=source_files(package))`. The CLI's equivalent needs the same explicit
source arguments. Prefer the worker so the capture list is not accidentally omitted.

## Retention and charged timing

The generic runner remains unchanged. The campaign worker adds only public-API
observation around the two batched aux evaluation methods these policies use:

- A durable scored-start marker records nominal budget, requested prefix and
  entry evaluation count.
- The first admitted batch and subsequent batches at least 300 scored seconds
  after the previous flush persist an atomic, fsynced `partial-trace.json`.
- Initial screen and selected starts use the existing observation helper.
  Refinement arrays and allocation details persist after refinement becomes
  available, then remain fixed. There is no new saturation/geometry observer.
- The final generic trace is saved before endpoint derivation. Caught donor/index
  initialization failures additionally yield `policy_execution=method_failed`;
  their endpoints survive, but cannot identify the intended policy for W selection.
  Mechanism and
  correction reports are separate; a serialization failure creates
  `diagnostics-error.json` and does not erase a score or label successful
  optimization as failed. Failure to retain the scientific trace still propagates.

The Objective's installed `save_to_file_every` defaults to `None`;
`checkpoint_dir` by itself enables no periodic saving. Its automatic checkpoint
path explicitly moves `_start_time` forward by the checkpoint duration. Enabling
that feature would exclude our extra persistence time from the scored clock.
The new worker leaves it disabled and never adjusts the Objective clock.

The installed public `save_run_data()` does not adjust time, but its storage
backend uses rename without fsync and its strict state validator can reject a
checkpoint independently of admitted score validity. A small admitted-trace
record therefore fits this comparison better than adding a second full-state
checkpoint mechanism. The new partial record is evidence recovery, **not** an
optimizer-resume checkpoint. Hard kill, OOM, machine loss or a long blocked batch
can still lose work since the last completed flush. There is no automatic retry.

The source ZIP contains explicit local method helpers, assets, attribution and
requirements plus the generic harness. Installed package versions are recorded;
this is not a vendored Python/CUDA environment or an automatically runnable
deployment archive. A remote preparation must preserve the recorded layout and
verify the chosen environment before scoring. No old campaign worker, resource
runtime gate or source-count gate is imported.

## Local measurements and remaining qualification

A CPU replay of the actual arm-11 night curve (16,342 rows, 130,141 points) took
0.069 seconds for public-history conversion and 0.114 seconds for a durable
7.16 MB JSON write. Process peak RSS was 109 MB. This describes one local Mac
process/filesystem, not GPU memory use, Lustre latency or worst-case throughput.
Receipt: `run_data/deadline-panel/local-readiness/profile.json`. The Objective
still retains all score histories in memory; conversion and JSON create temporary
copies. Parameters/gradients are not retained for every call. Qualification must
observe peak CPU/GPU memory and final-write latency on the actual target.

The factories construct all five methods locally. A real analytic Objective test
checks scalar/batch feasibility, scored start, prefix stopping and that the start,
trace and mechanism writes all advance the scored clock. Existing EXP121 tests
check exactly 1,536 refinement evaluations, moment continuity and stable/random
selection. These checks do not execute four-hour UIFO optimization or establish
A100/H100 performance. Existing full A100 source-level evidence is relevant to
method mechanics; the new observation wrapper needs its own target qualification.

Each target run needs a process/allocation deadline. The prepared supervisor
below supplies it. Budget a
4h30 slot including startup, source packaging, donor-index loading, Objective
warmups, 4h scoring and final retention. The method warms gradient batch 8 and
screen batch 32 by default, with its historical warmup retry behavior retained;
compilation and memory fit must be measured on the exact target. If preparation
leaves insufficient room for four scored hours, stop before scoring and retain
the failure. Do not call a truncated prefix a full arm or compress the policy clock.

A Linux launch boundary interrupts its worker after at most 16,110 seconds,
kills its process group 30 seconds later if needed, and retains the last completed
partial flush if Python cannot finish. The 90-second reserve covers interruption,
termination and durable process accounting; logging starts only if at least the
requested scored horizon plus 30 seconds of finalization remain inside the worker
deadline. Queue wait is additional schedule uncertainty. A pending
H100 qualification must check the actual H100/CUDA/dependency environment and
package runtime; an A100 run cannot substitute for it.

EXP121 C and U previously stopped at 2,700 scored seconds; their four-hour
performance is unanswered. Its R reference did run four-hour comparisons, including
large same-case spread. The proposed complete C/R/U comparison should not be
cancelled solely because of a short loss ordering. Mechanics admission asks about
correct execution and cost; submission merit asks about full-budget paired losses.

## Verification

Focused deadline-worker, generic-harness and EXP121 tests passed: **71 tests in
40.24 seconds**, including six new worker tests. The two warnings come from the
existing explicit float32 setup probe. Compilation and diff whitespace checks passed.
The repository-wide audit is performed by the owning review after all parallel
edits finish. No tests or commands inspect remote resources, and no case 428 is
evaluated. Each new runtime module remains below 300 lines; no scheduler or
general experiment framework was added.

## Offline deployment preparation

`lab.deadline_panel.preparation` prepares an explicit, versioned source ZIP and
existing `SlurmJobSpec`/`render_smoke_batch` scripts without connecting or submitting.
The bundle contains this worker, its method and generic-harness dependency closure,
the submitted assets/attribution, the selection code and the existing Slurm and
resilient-transport controller modules. It does not copy an entire historical
campaign. The science source manifest is checked before each future allocation.

Final local proposal:
`run_data/deadline-panel/proposed-20260928-1000/proposal.json`.
Source `ecf18801de6fdf56fea2e3689d7174c083f0851d97c0948b961ac81146b5688c`;
archive `15d5f664efba74cca85240cc6ae15dcf6f65d9fc2df5da6df4435dd9681a7e34`.
All 48 source members passed hash and Python compilation checks; all 20 prepared
scripts passed `bash -n`. Imports from an isolated extraction passed. The earlier
`proposed-20260928-0956` draft is retained as superseded preparation. The final
worker/preparation/selection suite passed 39 tests in 10.86 seconds; the existing
control-plane suite plus then-current worker/selector checks passed 140 tests.

Prepared allocations are one five-minute infrastructure smoke, five separate
30-minute mechanics allocations, and fifteen 4h30 science allocations: **252,300
GPU-seconds, or 70 hours 5 minutes** at most, with at most three concurrent GPUs.
All five mechanics prefixes use declared case G2, which has nine source powers,
so qualification includes a context excluded by the old power-count sampler.
Fourteen fixed science scripts are rendered now. The W script is absent until
all six wave-3/4 process receipts match the frozen source, required raw files pass
their retained hashes, full endpoints reproduce from admitted curves, and the
selector accepts their exact cases/seeds/horizons and declared policy execution.
The selected method is saved durably before rendering arm 14. The final S/N/W
wave must wait for this common barrier. No script releases another allocation.

The exact proposed target is Galvani, user `gfh527`, account `gehler`, partition
`a100-galvani`, QOS `normal`, one GPU, four CPUs and 32 GB per science/mechanics
allocation. The candidate Python path is copied from a retained local night
batch file:
`/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python`.
**Its current existence and runtime are unverified.** There was no SSH, queue,
storage, account or resource inspection in this preparation.

`allocation.py` verifies source, assignment and controller-created exact identity,
executes an exiting runtime-provenance probe, checks the proposed A100/CUDA13/x64
and core evaluator versions, then supervises one worker. The runtime probe exits
before worker JAX initialization, avoiding simultaneous probe/worker GPU memory
reservation. Success/failure/timeout and output hashes go to `process.json`; a
timeout never triggers a replacement. Hard machine loss still requires exact
Slurm terminal accounting and recovery of the last durable partial record.

Required remaining launch work is explicit: authorized live preflight, fresh
infrastructure smoke, target mechanics/memory/dependency qualification, and
controlled submission/release through the existing durable Slurm controller and
resilient transport. Release only the exact registered wave, with no more than
three concurrent allocations. There is no new scheduler or automatic cloud action.
