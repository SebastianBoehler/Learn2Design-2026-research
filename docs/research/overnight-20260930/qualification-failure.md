# September 30 qualification failure and proposed correction

The original independent campaign stopped before scientific scoring. Infrastructure
job **2930465** completed `0:0`; mechanics **2930466** (N) and **2930467** (NR)
failed with GPU allocation errors during prelogging warmup. Neither has a
`scored-start.json`, and both traces are empty. No O1/O2/O3 science job was
submitted. This is no evidence for an N-versus-NR performance comparison.

The initial frozen source is
`13be875072c1fb64d3d9a95c8bba187ee34508be82738388ad182b66040b176d`.
[Retained GPU failure receipt](../../../run_data/overnight-20260930/campaign-galvani-independent/initial-gpu-retention.json)
binds 54 remote/local hash-matched files, exact terminal accounting, raw and logs.
GPU allocation usage: 11 + 835 + 788 = **1,634 seconds**. The pending CPU job
**2930464**, on `cpu-galvani`, has an estimated October 3 start and remains
untouched pending exact cancellation authority.

## Runtime finding

The deployed environment introduced `XLA_PYTHON_CLIENT_PREALLOCATE=false`, which
was absent from the successful historical F2-N run (job **2926283**). It also
omitted the historical compilation-cache and Python hash-seed exports. Measured
x64 precision, nine package versions, evaluator distribution manifest hashes,
GPU class, CUDA, driver, CPU count and memory cap match. Replacing only the new
runtime receipt's execution environment with the historical value reproduces
its compatibility fingerprint for both failures.

Historical F2-N recovered from the same large screening allocation failure;
these new runs also failed the smaller fallback. Allocator configuration is a
strong testable lead, not proven causality. Installed distribution manifest
hashes do not establish a fresh per-file installed-code audit.

## Explicitly approved corrected-source amendment

A separate frozen bundle is prepared under
[the corrected local campaign](../../../run_data/overnight-20260930/campaign-galvani-corrected/local-corrected-checks.json).
Its proposed remote root is
`/mnt/lustre/work/gehler/gfh527/learn2design/native-refine-20260930-corrected-1840`.
The initial source, failed raw, exact N/NR ZIPs and six science assignments remain
unchanged. The new bundle restores the successful historical runtime exports.

One **NR-only** qualification uses a 1,500-second worker cap plus 60 seconds for
validation, in one 1,560-second allocation. N qualification refers explicitly
to the retained full historical F2-N run of the same exact ZIP; it is not a new
N qualification observation. A new infrastructure probe is capped at 240
seconds. The two unrun science schedules each retain three complete
14,400-second arms inside separate 50,400-second allocations.

The future allocation maximum is **102,600 GPU-seconds**; adding the 1,634
already consumed gives **104,234**, below the **104,400** lifetime cap, with
peak two GPUs. No further qualification attempt is authorized by this proposal.
Science must start by **September 30 19:30 Berlin**; missed admission cannot
shorten arms or establish family rejection.

The data lane would use `a100-galvani` with **zero GPUs**, two CPUs and 8GiB,
retaining the fixed cohorts and rules. This requires cancelling only the
released pending Galvani/user `gfh527` job **2930464**, then registering a fresh
CPU-only controller at the corrected root. The dry-run placement estimate is
tonight; it is not a scheduling guarantee.

Both exceptions received explicit user approval at 19:06 Berlin: one corrected
NR qualification and cancellation of exact CPU job 2930464. The original plan sets
`authority.retries=0`, and the
[ML Cloud operating contract](../../operations/mlcloud.md) requires exact current
authorization to cancel a released job. The source-bound authorization now records that approval. CPU 2930464 was
verified cancelled with zeroelapsed; the corrected infrastructure 2930576 passed
in two seconds, NR qualification 2930577 completed and validated in 890
allocated seconds, and zero-GPU analysis 2930575 is running. Science jobs
2930587 (N) and 2930588 (NR) both started at 19:23:12 Berlin, before the cutoff.
Settled qualification usage is 2,526 seconds including the failed first attempt.
Each independent science allocation is capped at 50,400 seconds, so the updated
lifetime bound is 103,326 seconds. Scientific results remain pending.
Corrected source:
`4c1afdd7c78a102dbfbdc45a0eae61bf03a54c9f021a94f9a6cccbe4c249e7ef`.
Submission 366 is unchanged.
