# EXP-084 matched basin screen

Prepared September 5, 2026. Scientific matrix fixed; **not launch-ready** until
source freeze, worker, offline validation and Slurm operational checks are complete.
This uses the authorized 12 science hours in the basin lane, not new allowance.
Only EXP-082 is live; one additional GPU may run. Never exceed two concurrently.

## Matrix and hypotheses

Four topology groups 340/341/342/343; optimizer seeds 84101–84104 and distinct
proposal seeds 84201–84204, mapped in order. No prior scored rows for these seeds
were found in local run_data/.weco JSON or experiment protocols at preparation.
The recorded scan is `run_data/round2/proposed_seed_340_343_prior_rows.txt`.
Recheck against new work before launch; these are not the final confirmation set.
Three 3600-second arms per group, rotating order by group: control/random/corpus.
Exact task IDs and ordering are defined in protocol.py. Twelve hours of science.

- Control: byte-identical submission48 with initial parameters equal to the
  first paired random proposal; optimizer seed still passed separately.
- Random: four eight-minute clipped-Adam screens, then 28-minute continuation.
- Corpus: same screen/continuation, with exact-role donor-transferred starts.

Each group uses the same four proposal draws across arms. Match starting state
for the control to the first random chain. Corpus changes only mapped coordinates;
unmatched unbounded coordinates remain bit-identical. All sampling/public-context
preparation is zero-evaluation; result-producing work is inside logging. No
private evaluator properties. Exact donor artifact SHA is frozen in protocol.py.

Selection: four distinct recorded roots, exact-role coverage first, then max-min
RMS parameter separation on shared mapped coordinates, then stored loss/hash.
The corpus artifact contains corrected bounded values; correction provenance is
retained. Full audit: all 823 donor identity transfers pass, maximum normalized
bound violation 1.116e-12, correction limit 2e-12. Current feasibility is unproven.

Screen selection is feasible-first, finite-loss second, stable chain-index tie.
All nonfinite losses are a recorded failure. Continue the chosen current params
and full Adam state, without resetting or restoring incompatible archive params.
All evaluated feasible minima remain eligible for objective scoring.

## Gates and decisions

Runtime: one Galvani A100-PCIE-40GB, float64 JAX 0.9.0.1, dfbench 0.3.3,
differometor 0.0.5, optax 0.2.8. Freeze exact source and artifact hashes. Persist a
zero-evaluation probe, base/fork/proposal identities, full feasible/loss/time trace,
selection and chain summaries, runtime and failures. No reuse of completed rows
without identity verification; no automatic resubmission or source change mid-run.

For each topology report all pairwise deltas, feasibility, worst harm, proposal
coverage/root IDs, selected chain and stage contribution. Four groups are the
independent units. No sign or effect inferred from aggregate chains. No gate
eliminates an unfavorable topology. A candidate merits consideration only with
negative paired mean and median versus control, at least 3/4 wins, and worst harm
at most 0.75. These short-screen criteria do not authorize promotion or upload.
Report corpus-minus-random separately to isolate the proposal contribution.

Reserve a probe allocation up to 30minutes and science allocation up to 14hours:
maximum 14.5 allocated GPU-hours, including 2.5 hours setup/overhead from the
existing reserve. Use exact Galvani cluster/user gfh527/account gehler with
one GPU, 4 CPUs, 32 GB RAM, a100-galvani partition, normal QoS. No specific job ID or
campaign nonce exists yet. Complete docs/operations/mlcloud.md before launch.
Preserve local raw evidence and terminal accounting before exact-root cleanup.
Do not use or change EXP-082 source/runtime/root or the closed RunPod.

## Worker persistence

All three arms use the same scalar-trace checkpoint wrapper every 256 evaluations,
inside the scored clock. It records no additional objective evaluations and does
not copy gradients. Partial traces remain distinct from successful full-budget
rows. SIGTERM raises a recorded failure where Python signal handling can run.
The CPU zero-evaluation preparation smoke is under `run_data/round2/exp084_zero_eval_smoke.*`;
this does not replace the required Galvani runtime probe.

## Local operational readiness — September 5

The versioned `mlcloud_plan.py` produces one-GPU probe/science packages capped
at 30 minutes and 14 hours, rejects other campaign roots, and binds exact script
hashes. The worker refuses existing result/probe/partial/warmup paths. Public
warmup duration and its zero-evaluation boundary are persisted separately.
The runner independently validates each row and the complete matrix before
reporting success; missing/duplicate rows and altered raw hashes fail closed.

Local checks: 104 required Slurm/transport tests passed; `make audit` passed
568 tests plus artifact validation and compilation. The all-topology CPU
preparation record is `run_data/round2/exp084_all_zero_eval.json`; it is not the
required on-cluster runtime probe. No source hash or nonce has been frozen yet,
and no EXP-084 job has been submitted. Next: inspect that CPU record, freeze
source and exact deployment scope, capture live Slurm policy/identity/capacity,
reserve the allocation ceiling in the ledger, then submit the bounded probe
through the existing resilient controller. Science follows only a verified probe.


## Future source revision — September 5, after job2847606

The user authorized a lean robustness fix after the terminal failure. The
original deployment remains frozen in `source.tar` under the local EXP084
campaign root, in the retained remote deployment, and in git commit90f079d.
Current checkout bytes are a future revision and require a new fingerprint,
probe and campaign identity before execution. They do not revise historical
results or authorize retrying job2847606.

The optimizer counts only accepted Objective evaluations. An expired call with
no count advance ends the chain without changing parameters, moments or archive;
an unexplained count change remains an error. The runner rechecks shared source
and worker/probe identities, records individual worker/result failures durably,
and proceeds through independent arms exactly once. Missing/unverifiable output,
source drift, incompatible runtime and controller errors still stop execution.
Any failed arm denies full-matrix scoring and promotion; it is never silently
omitted from a successful campaign summary. No automatic retries are introduced.

Validation: 20 focused optimizer, runner, analysis, protocol, ML Cloud plan and
warmup tests pass. Existing heartbeat interval reduced from30 to5minutes;
notifications remain limited to meaningful changes. This is polling, not an
instantaneous event notification or a ready successor deployment.
