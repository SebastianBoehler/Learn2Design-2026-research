# EXP-092: complete public recipes versus submission48

User authorized September6 after both previous GPU lanes become free.
Two Galvani gfh527/gehler normal A10040 lanes, one per topology377/378.
Each runs three native methods for14400 scored seconds each; maximum13h
allocation per lane including setup. No automatic extension or retry.
Order377: rank4/control/rank14;378: control/rank14/rank4. Separate optimizer
seeds92101/92102 and instance-independent proposal seeds92201/92202.
No pre-evaluation selection of these seeds. Corpus overlap checked before scoring.

Rank4-associated Imbernoulli commit8a9fa0f41bc922d88beeb007c6ac232a26eb4651:
submission/parallel_adam_submission.py, dataset/dataset.h5,
explore/canonical_index.npz. Preserve baked16chains,96transplants,1024screen,
diversity and selection/kicks. Compatibility-only patch substitutes documented
Objective metadata for obj._problem and public max_time for private access.
No simulator bypass. Freeze original and patched bytes and asset hashes.
Require canonical coverage of the target size class and successful warmstarts; no silent asset fallback.
Rank14-associated YesterdaysLemon commitf117bed969a483699c1cb21c8d5a1a8fe3bd3989:
submission/submission.py unchanged defaults, including native safety stop and
preclock_warmup=False. Exact submitted control source unchanged.
These repositories are associated with ranks, not hash-proven leaderboard ZIPs.

Separate child process per method, same topology/base identity per allocation.
Zero-evaluation runtime probe exits before science; GPU-free parent gate.
No extra scientific pilot: initial mechanics are verified in each full run;
errors preserve failed row and prevent remaining methods in that lane.
Native Objective logging supplies full batched losses/feasibility/timestamps.
Keep native stopping behavior: rank14 may stop slightly early for batch safety;
report actual elapsed and last evaluation rather than force more work.
All elapsed after start_logging counts, including instrumented persistence.
Capture progress every60s and final full trace; independently reconstruct
feasible minimum and1h/2h/4h checkpoints, validate summed evaluation counts.
A100 public-topology evidence is not an H100 hidden-score reproduction.
No promotion from two development topologies. Assess all six rows together.
Terminal success requires raw validation and complete remote/local hash match
before deleting only each exact campaign root. Preserve nonce tombstones.
Any failure preserves root, logs and raw partial evidence; no replacement.

The unused16-proposal fingerprint is a zero-evaluation reproducibility check,
not a claim about native initialization. Record the first evaluated population
hash separately. Native algorithms generate their own initial populations.

## September 6 corrected topology377 replacement

The user explicitly renewed launch authorization and requested sustained use of
up to two GPUs until the Round2 deadline. Run a new topology377 allocation with
unchanged seeds, native assets, method order and scored budgets. The only
execution change accepts the exact native recovered screening-warmup diagnostic;
other mechanism failures still stop the lane. Preserve the failed original
allocation and deploy a new source archive, root, nonce and identity ledger.
Run the zero-Objective infrastructure smoke before this replacement's science.
The replacement has its own13h hard limit; never extend the running topology378
allocation. Subsequent evidence-driven jobs are authorized within the two-GPU
ceiling and deadline, each with a frozen protocol and successful preflight.
Retain the untouched confirmation and final packaging windows. No Codabench
mutation is authorized. Each failure still preserves its original evidence.

## EXP-093: preregistered overnight fresh-topology replication

September6 evening user requested concrete experiments on both GPU lanes through
at least September7 09:00CEST, possibly longer. Two new full native-recipe
comparisons on development topologies379/380 test whether method ordering
replicates beyond377/378. They are not the untouched final confirmation set.
All three methods receive14400 scored seconds; no tuning or method selection
based on tonight's partial results. Orders379 rank14/rank4/control and380
control/rank4/rank14. Optimizer seeds92103/92104, proposal seeds92203/92204.
These unused seeds are fixed before any objective evaluation. Existing corpus
coverage/overlap, runtime, clock, and full-trace validation gates apply unchanged.

Each13h allocation follows its corresponding current job:379 follows2851456,
380 follows2852860, on Galvani gfh527/gehler normal A10040,4CPU32G. First queue a
fresh5min zero-Objective infrastructure smoke afterany the exact predecessor;
queue its science afterok the exact smoke. Both dependency links are checked
before held-job release through night_queue and the existing Slurm controller.
This creates two serial GPU chains even though four successor jobs are queued.
No science starts after a failed smoke. Current deployed bytes and limits stay
unchanged. Source archives and individual dependencies/specs/batch hashes are
frozen before submission. Observer timeout36h includes queue plus execution.

Each method produces raw result, native phase log, probe, progress and validation;
runner produces shared runtime/parent gates and terminal summary. Assess paired
method-minus-control losses, signs, worst harm and1h/2h/4h checkpoints across all
available complete development topologies; report incomplete rows separately.
No automatic promotion, no Codabench mutation. Failure stops its own science
lane and preserves raw evidence/root; no within-job retry. Independent validation
and terminal hash/accounting gates precede exact-successful-root cleanup.
Expect379 through roughly14:00 and380 through18:30 September7 if predecessors
complete normally, plus queue/setup variation. Scheduler availability or failure
can cause gaps; this schedule does not guarantee uninterrupted utilization.

## EXP-094: complete missing topology378 rank4 arm

September7 user explicitly requested scheduling the failed rank4 arm again.
Only rank4, topology378, optimizer92102/proposal92202,14400 scored seconds;
unchanged native assets and corrected recovered-screen-warmup gate. Preserve
original failed root and reuse only its already validated control/rank14 scores
for the comparison. New allocation/source/runtime identity; compare scientific
compatibility and base identity, retain hardware/time differences as confounders.
No new topology selection or algorithm tuning. One A10040,4CPU32G,5h hard cap,
5min infrastructure smoke afterany job2853554, science afterok that exact smoke.
Existing source/runtime/corpus/count/clock gates remain mandatory. Failure stops
this new attempt and preserves evidence. No promotion. Expected start~10:05CEST,
result~14:15September7 plus scheduler delay. Observer timeout36h includes queue.


## EXP095 preparation: fresh rank4 versus submission48 breadth check

Prepared September7 before outcomes on378 recovery/380 rank4. Not submitted.
Rank4 beats control on both complete development topologies377/379; test
whether that ordering extends to two more development topologies before
changing the native recipe. Topology381 rank4/control,382 control/rank4;
optimizer92105/92106, proposal92205/92206. Each arm14400 scored seconds;
each one-A10040,4CPU32G allocation capped9h including setup. Native assets,
evaluator and scientific validation unchanged. No rank14 arm in these pairs.

Launch requires auditing381/382 against retained prior run identities and final
confirmation reservations, exact archive/source freezing, local/controller
checks and successful infrastructure smoke. September7 user requested successors queued before leaving the laptop.
The two complete377/379 wins support these unchanged-method breadth checks
independently of pending378/380 outcomes; no interim losses inform selection.
Queue smoke afterok the exact predecessor so a failed predecessor blocks
this chain for diagnosis. Use exact
dependency or terminal predecessor reconciliation; max two allocated GPUs.
Report both paired deltas, mean delta and worst harm; no promotion from this
screen. A reversal motivates diagnosis, not cherry-picked extra seeds. Final
five untouched pairs and September9 18:00 candidate freeze remain protected.


## EXP096: isolate learning-rate decay in the full rank4 recipe

September7 user requested mechanism experiments with useful early signals and
full four-hour conclusions, targeting stronger Round2 performance. Test the
hypothesis that linear learning-rate decay contributes to rank4's advantage.
Only constructor override: fixed arm lr_final_frac=1.0, so lr remains0.2;
reference retains default0.1, giving0.2→0.02. Same native asset bytes,16chains,
donor screening, kicks, selections, seeds, gradient clipping and Adam semantics.
This estimates decay's effect within rank4, not its sufficiency in our control.

User requested reuse of existing development topologies:377 and379, chosen
before fixed-arm outcomes. Run ONLY rank4_fixed_lr for14400scoredseconds each,
optimizer92101/92103 and proposal92201/92203 unchanged. One A10040/4CPU32G,
5hcap per allocation. Compare stored full-rank4 reference rows from corrected
377 EXP092 and379 EXP093; do not rerun control/reference. Require equal base,
initial evaluated population and scientific runtime compatibility; retain all
allocation/package fingerprint differences. This is exploratory reused-topology
mechanism evidence, not fresh confirmation. Both arms retain native gates.
Observe1h/2h/4h minima; early snapshots are descriptive, never early stopping,
arm switching or topology selection. Paired four-hour delta fixed-minus-decay
is primary; report both signs, mean and worst harm. Two wins support decay in
this recipe; mixed results are inconclusive; no automatic submission promotion.

Queue afterok existing EXP095 exact science predecessors2856936/2856938,
then science afterok its own5min infrastructure smoke. Max two allocated GPUs.
Reconcile jobs, pass local scientific/control-plane checks, freeze archives,
validate source and exact dependencies before release. Runtime/corpus gates
inside each allocation; failure blocks its chain and preserves evidence.
Observer36h; expected completion September8 before candidate freeze. Preserve
five untouched confirmation pairs and packaging window; no push/upload.

## EXP097: survivor forecasting ablation through September8 morning

September7 user requested the next experiment and two-lane schedule through09:00.
Freeze rank4_current_selection on reused topologies377,379,380 before outcomes.
Only native constructor change: select_rule='current' instead of baked 'extrap'.
Current means per-slot best-so-far merit, not latest loss. Same16chains, donors,
LR0.2→0.02,50%/80%selection, within-deme replacement, protection, noise, kicks,
clipping and Adam state policy. Removing extrapolation also removes its history
collection overhead; actual survivor identities/protected counts may change.
This measures the total effect of that selection policy, not a trained learner.

Each arm14400scoredseconds,1A10040/4CPU32G,5hcap;12scienceGPUh plus setup.
Seeds377:92101/92201;379:92103/92203;380:92104/92204 (optimizer/proposal).
Reuse validated native rank4 references377EXP092 and379/380EXP093. Require
base/initial evaluated population and scientific runtime compatibility; preserve
separate-allocation/instrumentation differences. Full endpoint delta current
minus extrap primary; report all three signs, mean, worst harm and throughput.
1h/2h snapshots descriptive only; no shortened schedule, early stopping or
outcome-based arm substitution. Three wins favor current on this development
panel; mixed signs require magnitude/robustness review, no automatic promotion.

Lane1 afterok EXP096science2857762 → own smoke →377science → own smoke →380science.
Lane2 afterok EXP096science2857764 → own smoke →379science. No more than two
allocated GPUs. Expected last completions~11:00–11:30September8, covering09:00.
Freeze exact new deployment names/IDs in run_data/exp097/latest-*.json; own-source
runtime/probe/validator gates mandatory. Failures block successors; no automatic
retry/cancellation/cleanup. Preserve raw sources/results and confirmation budget.
No Codabench mutation, source promotion or push authorized by this schedule.

## EXP098: contemporary selection comparisons for September8 evening review

September8 user requested a complete retrospective, then evidence-driven daytime
runs and an evening review around22:00–23:00CEST before choosing overnight work.
EXP097 ends with deltas current-minus-native:377 -0.009230184654508755,
379 +0.010200006770876069,380 -0.0293175128814524. Two wins, but omitting380
reverses the mean. Native remains the established reference; selection is
unconfirmed. Hypothesis: the small total-selection-policy improvement survives
contemporary comparisons with symmetric instrumentation/runtime.

Freeze exactly two repeated development pairs, not new topology evidence:
377 optimizer92101/proposal92201: current selection then original native;
379 optimizer92103/proposal92203: original native then current selection.
Same base/corpus/assets and native constructor parameters as EXP097; current
changes only select_rule and its associated history collection. Each pair uses
one fresh allocation/runtime, one shared probe and isolated child processes.
Both arms retain identical checkpoint instrumentation. No untested combination.

Each arm14400 scored seconds, pair8scienceGPUh,1A10040/4CPU32G/9hcap plus5min
smoke. Two independent serial smoke/science chains, maximum2allocatedGPUs.
Total16scienceGPUh:8reserved repeat plus8additional development under the user's
September8 daytime request. Protect40confirmation scienceGPUh,12h overhead,
September9 18:00freeze and September12noon review-ready packaging.

All four rows must pass own-source, shared-runtime/probe, base/seed, first-batch,
clock/count/feasible-minimum and mechanism gates. Compare entire screen only if
actually recorded; first-batch equality does not establish complete equality.
Gate for retaining current selection as candidate: both contemporary full4h
deltas strictly negative. Otherwise retain original native as the default and
close this selection change for the deadline. Report historical and repeat pairs
separately, paired mean/median/worst harm/counts and per-topology repeat spreads;
never average a sign reversal away or count repeats as fresh topologies.
One-hour/two-hour checkpoints descriptive only; no early quality stop or promotion.
This is a robustness diagnostic, not proof of causality or hidden performance.

Freeze new deployment/source/script/nonce identities in run_data/exp098/latest-*.json.
Use versioned controller and detached observer with own smoke gates, terminal
hash/validation/cleanup rules; preserve failures and nonce tombstones. No blind
retry, upload, push or released-job cancellation. Evening review at22:30CEST
chooses qualified overnight work; no speculative overnight successor is queued.

## EXP101/102: September8 evening challenger and morning baselines

The user moved the evening review forward to20:00 and clarified that reproduced
native rank4 is now the working baseline: prioritize evidence of improvements
beyond it. This supersedes the planned22:30 wait. See the completed review in
`docs/research/2026-09-08-evening-review-and-night-plan.md`.

EXP101 changes exactly the initial best64 diversity embedding from
`(C[cand]-lb_s)/rng_s2` to `C[cand]`, where C contains unbounded logits. Preserve
candidate generation, screen losses/merits, max-min selection, native decay,
16chains, moments, later selection and kicks. Original public asset bytes stay
unchanged; the loader validates exactly one replacement and records both source
hashes. This removes physical-unit weighting, not proof that physical priors are
bad. Identical observational hooks retain full evaluated screens and selected
starts in NPZ files; include their measured overhead in the scored budget.

Two contemporary four-hour pairs, one9h allocation per topology:377 order
logit-diversity/native with optimizer92101,proposal92201;379 native/logit-diversity
with optimizer92103,proposal92203. Compare complete screen candidate bytes, bases,
seeds, evaluator and compatible runtime; first-batch equality alone is inadequate.
Selected starts may differ by design. Finite valid endpoint deltas are variant
minus native. Both strictly negative and mean at most-0.02 are required to
qualify ONE unchanged follow-up on fresh development groups. This is a practical
screening gate on two groups, not a significance or leaderboard claim. Otherwise
retain native and close this geometry intervention for the deadline. No retuned
geometry, survivor combination, or promotion from intermediate checkpoints.

EXP102 prepares native four-hour baselines on fresh development383/384, one5h
allocation each, afterok the corresponding EXP101 science and its own fresh
smoke. Optimizer/proposal seeds92107/92207 and92108/92208. Exact metadata-only base
hashes are frozen in protocol.FRESH_BASES. Groups must be absent from the donor
corpus, prior evaluated groups and confirmation reservations. These baseline arms
also provide full continuation curves; alone they establish no relative gain.
If EXP101 qualifies, freeze unchanged geometry4h arms on383/384 after the morning
review, with identical seeds/bases/screen capture. Both fresh deltas<0 and mean
<=-0.02 are again required before candidate nomination; retain separate-allocation
runtime caveats. No morning challenger is submitted before that decision.

Both stages use galvani/gfh527/gehler/a100-galvani/normal through mlcloud-galvani,
one A100-PCIE-40GB,4CPU,32G per lane. EXP10116 plus EXP1028scienceGPUh are new
development allocation, separate from the40h untouched confirmation reserve.
Expected20:30 starts finish paired rows near04:45 and fresh baselines near09:00;
queue/setup may move these times. Actual source/archive/identity/job dependencies
live in run_data/exp101/latest-{377,379}.json and exp102/latest-{383,384}.json.
Every job requires its own smoke/controller/probe gates. Retain all NPZ evidence
with raw JSON and hashes before exact successful-root cleanup; preserve failures
and nonce tombstones. Temporary third-lane EXP103 is independent and may not
change the frozen long-lane source. September9 18:00freeze remains protected.

## September8 third-lane extension

The subsequent explicit full4h third-lane request supersedes the unrun EXP103
plan. See [EXP104 preregistration](geometry_breadth_preregistration.md). Existing
EXP101 archives/jobs stay unchanged; this future source adds the single fresh
geometry arm and keeps both EXP102 native continuations.
