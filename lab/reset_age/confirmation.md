# Prospective confirmation coordinator contract

This implements the conditionally approved concurrent-pair amendment in
`docs/research/2026-09-09-overnight-plan.md`. Development must pass its unchanged
gate before candidate/panel sealing or confirmation dispatch. No confirmation
evaluation has occurred. The running EXP107 source archive remains immutable.

## Fixed execution

Use two persistent one-GPU22hour allocations, exact Galvani/gfh527/gehler scope,
each with its own infrastructure smoke. A private EXP108 root holds a frozen
source snapshot, one shared prepared Python environment and separate lane/block
directories. Lane A prepares the environment inside its allocation; lane B waits
for immutable successful setup evidence. Neither lane installs or changes it
after readiness. Both retain their complete individual runtime fingerprints.

This shared environment is necessary to meet exact normalized-installation
matching: retained EXP107 probes have matching NumPy2.4.6 version/METADATA but
different normalized installation RECORD hashes. This does not change EXP107's
same-allocation paired design. Evidence is retained in
`run_data/exp107/cross-allocation-runtime-review-20260909-2355.json`.

Each block starts a fresh probe process and fresh scientific worker on both
lanes. The assignments are fixed by `panel_schedule.assignment`; five reserved
topologies, optimizer/proposal seeds and full14400second clocks are unchanged.
No optimizer state crosses arms or topologies. Persistent JAX compilation cache
must be explicitly disabled in the launch environment; process-local caches
expire with each worker. No additional scientific lane or failed-job retry.

## Identity, coordination and validation

`jobs.json` binds one frozen source to distinct exact lane A/B science job IDs.
Each immutable `blocks/<index>/<lane>/confirmation-context.json` binds its own
absolute directory, source, topology, method and lane. The worker must verify
this identity against its actual Slurm job before creating a target Objective.
The final sealed panel/base contract is also required before target preparation.

The public Objective clock starts before the confirmation callback performs
custom synchronization, validation or file I/O. `panel_barrier.coordinate`
retains each exact-job scored-start record and waits at most300seconds for its
peer. Both raw endpoint rows must retain the returned coordination proof.
Maximum scored-start skew is300seconds, and complete remaining-panel admission
uses the later actual start and worst observed transition, at least600seconds.
All science must finish by FridaySeptember11 07:00CEST. Full per-arm container
cap remains16200seconds; a separate whole-process deadline must terminate hung
work and retain incomplete/failure evidence.

`panel_runtime` validates complete GPU/driver/CUDA identity and pinned versions,
then compares evaluator bytes, all normalized package installations, Python/OS,
accelerator class/driver and deterministic settings. Physical UUID, PCI address,
device ordinal and CUDA visibility are retained but excluded from compatibility
equality. Neither an absent CUDA inventory nor a self-consistent wrong evaluator
can pass. `panel_probes` requires zero evaluations, exact bases/seeds,16 valid
fork fingerprints, identical proposal state, corpus exclusion and reconstructed
numerical/overhead evidence, rather than trusting a truthy pass marker.

`panel_pair` revalidates both complete raw endpoints and full initial arrays,
reconstructs losses and binds the coordination proof to immutable contexts and
scored-start records. Both parents must persist matching paired-validation
records. `validated_history` revalidates those records against raw evidence and
checks transition durations before any subsequent block can score. A failure
marker denies further admission; it never authorizes replacement or cleanup.

## Implementation status before freeze

Full `make audit` passes868tests plus artifact, doctor and compilation checks.
The persistent runner, shared-runtime setup, 22hour batch deadline, exact-job
smoke/dispatch registry and worker context/proof wiring are implemented. The
five-block integration test exercises real validators and barriers with synthetic
fixtures; it is not scientific evidence or a live GPU validation. Missing seals,
peer failures, incomplete endpoints and mismatched identities deny admission.

`development_evidence.validate_capture` revalidates both complete EXP107 captures
through their hash-verified archived source. The terminal capture script is
`run_data/exp107/capture_terminal.py`; use it only after both exact allocations
and their observers have completed successfully.

`python -m lab.reset_age.seal_panel --capture CAPTURE --audit AUDIT` creates the
immutable seal only after fresh full development revalidation, the unchanged
gate, a reviewed subsequent-use audit and matching current registered worktrees.
The audit must retain observed_at, reservation_sha256, worktrees (each with its
absolute worktree path and its own passed=true, objective_evaluations=0 and
evaluated_matches=[]), passed=true, untouched=true, objective_evaluations=0,
and evaluated_matches=[]. These fields must come from actual inspection of all
registered worktrees and relevant prior-use evidence, including investigation of
unregistered active clones; they are not declarations to manufacture. Keep the
audit evidence and exact search scope. Audit completion must be within30minutes
of the seal, and sealing must finish by Thursday09:00CEST.

No actual confirmation seal or EXP108 resources exist yet. Remaining operational
gates are all four complete development endpoints, fresh subsequent-use audit,
final unchanged-candidate seal, source freeze and live launch preflight. The
approved confirmation may launch only after those gates pass. Capture, terminal validation, cleanup and one-time accounting tools are prepared
for the eventual exact EXP108 identities.

## Retaining and revalidating confirmation

After an eligible, sealed deployment has published all four exact job IDs,
`python -m lab.reset_age.panel_capture` retains a bounded read-only snapshot of
the registered root. `--terminal` additionally requires successful scheduler,
controller and observer states before capture. No source/environment directory
walk or remote mutation is performed. Exact identities and path containment are
checked before reads; a failed transfer retains already-verified file hashes.
The capture includes its exact helper code, accounting and a hashed inventory.

`python -m lab.reset_age.panel_evidence CAPTURE_INDEX` validates that inventory
and revalidates every contiguous completed pair in the original hash-verified
source archive. Explicit retained_from mapping checks the recorded original root
while reading the downloaded files; it never rewrites raw paths. Directory symlinks cannot redirect a block to a different job registry. Live
worker identity checks still require the actual registered directory. A five-pair
synthetic relocation test removes the original tree and reproduces all decisions.

By default the science-evidence helper reports terminal_closure_validated=false.
Add `--terminal` to validate all four exact allocation lifecycles against their
reconstructed approved batch scripts, held-submission records, identities,
controller/result hashes, observers, logs and accounting. The raw job registry
must match the deployment IDs; both lane summaries must equal all five raw pair
decisions. Scored intervals must fit their allocations and each science start
must follow its own successful smoke. This permits valid negative scientific
results to close without implying candidate promotion.

`python -m lab.reset_age.panel_cleanup CAPTURE_INDEX` first performs that complete
local archived-source validation, saves its report and an immutable cleanup
intent, then obtains fresh exact-job accounting and owned-user queue exclusion.
It recaptures the registered root and requires identical retained file hashes
and accounting before removing only that exact disposable root. Permanent nonce
tombstones remain outside it. A prior intent or receipt blocks automatic retry;
an uncertain transport needs explicit reconciliation, not repeated removal.

After the cleanup receipt is retained,
`python -m lab.reset_age.panel_usage CAPTURE_INDEX` revalidates the retained source,
science, lifecycle and cleanup bindings, then records all four actual allocation
charges once. Matching prior charges are unchanged; conflicting charges fail.
Unrelated entries and reservations are preserved. All reconciliations share
`run_data/round2/usage.lock` around the ledger read/write; per-deployment locks
cannot protect this shared file. These tools have only been
exercised with local synthetic lifecycle/SSH boundaries; no EXP108 resource,
cleanup or debit exists before the conditional launch.
