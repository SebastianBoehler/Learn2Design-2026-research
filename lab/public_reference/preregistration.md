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
