# EXP-085R isolated population-depth profile

September5: user explicitly authorized a new one-to-two-hour run after cancelling
EXP085. This is a new source/nonce/deployment, not a restart of2847777. Original
EXP085source.tar and all cancellation evidence stay unchanged. Existing optimizer
arithmetic and nested16-start generation are retained. Test only n1/2/4/8 on the
same development topologies350/351,480seconds each:64science minutes. Skip n16.

The GPU probe runs in a separate child process and exits before workers. The
orchestrator imports no JAX/evaluator code. A mandatory GPU-process check verifies
both the parent and exited probe have no GPU context before the first worker and
again in each worker. Persist these checks. Scientific workers retain their own
normal allocator settings. This directly addresses the measured30GB parent
allocation in EXP085; no blanket allocator fallback or silent retry.

Hard allocation02:00:00 including fresh setup; individual worker timeout840seconds
allows compilation overhead, with overall Slurm cap authoritative. Independent
identity-verified failures are recorded; missing output, source/runtime mismatch
or process-gate failure aborts. No automatic retry, extension or further overlap.

One Galvani A100-PCIE-40GB, accountgehler/usergfh527, normal a100-galvani,
4 CPUs/32G, hard02:00:00 allocation including fresh setup. No retries, extensions,
or chained second-GPU jobs. Exact deployment root and nonce frozen at packaging.

Two fresh development topologies350/351, optimizer seeds85101/85102 and separate
proposal seeds85201/85202. Draw16 starting vectors once per topology, use prefixes
for n1/2/4/8. Forward population order on350, reverse on351. Each configuration
runs480 scored seconds, total64science minutes, leaving56minutes for setup and
compilation. n1 is the same portfolio arithmetic, not the exact submitted control.

Algorithm arithmetic is adapted from EXP072's documented parallel archive Adam:
clip each gradient norm to1, Adam learning rate.2, own-chain feasible archive
reanchor and full state reset at20%/60% of shared scored time. No dynamic restarts,
corpus transfer or cross-chain elite cloning. The public Objective controls clock,
warmup and all evaluations. Count only accepted batches. Initial generation uses
public instance context, with no preclock evaluations. No raw evaluator access.

Freeze source plus separate base/population/per-chain fingerprints. A zero-eval
GPU probe binds both topology identities before any worker. Fresh worker per cell;
raw full batch traces persist at cell completion, validation receipts after every
cell. Independent identity-verified result failures do not prevent remaining cells;
missing output, source/runtime drift and unsafe infrastructure failures stop.
Any incomplete matrix is reported, never silently used for a successful gate.

Primary output: total evaluations/sec, evaluations/member, setup+warmup overhead,
feasible chain minima and eight-minute loss curves. n4/n8 runtime feasibility and
refinement depth inform the planned full four-hour diagnostic. Do not select a
winner by eight-minute loss or promote from two topologies. This test does not
measure GPU memory peaks. No n32. H100 transfer remains untested.

After terminal accounting, retrieve and hash-verify all raw/probe/validation/log/
controller files. Cleanup only the exact disposable deployment after complete valid
success, retaining controller tombstones. Failure preserves root and evidence.
