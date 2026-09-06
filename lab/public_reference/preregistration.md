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
