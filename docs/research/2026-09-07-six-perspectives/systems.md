# Systems perspective: optimize the charged path and preserve the experiment

September 7, 2026. Independent source and primary-documentation review. Canonical
checkout C=`/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026` was read
without mutation; all new artifacts are in this worktree. No JAX import, Objective
call, GPU action, installation or remote inspection occurred. The seven authority
records, round2 plan, September 7 synthesis/SOTA/telemetry notes and retained raw
rows were inspected. Top-level `.journal`/`.learnings` were absent.

## Judgment

Preserve native rank4 and finish the queued mechanism ablations. More total
evaluations, more independent starts, more local updates and less wall time are
different resources. The existing data establish a successful development recipe,
not a universal population width or a hidden-topology rank. A rewrite in C/Rust
does not reach the dominant optical computation through a different sanctioned
interface; it risks replacing a tested algorithm with a numerically different one.

The strongest new systems finding is **a low apparent ceiling on obvious loop
cleanup**, coupled with a measurement asymmetry in the upcoming historical-reference
comparisons. Profile before paying for another systems science campaign.

## Evidence and cost model

For population B, chunk c and d parameters, one native population update costs
approximately `ceil(B/c)*t_objective(c) + t_update(B,d) + t_host + t_events`.
This is an accounting model, not measured independent components. The effective
recipe uses B=16,c=8, after 1,024 value-only screen candidates in 128 calls;
up to 96 donors are constructed but only 16 seed the jittered screen. Each live
update makes two sequential documented `vmap_value_and_grad_aux` calls. [S]

The source-specific raw parser removes those 128 screen entries and pairs the
remaining entries. Raw SHA256s match the independently validated evidence ledger.
The new [metrics](systems-metrics.json) and [extractor](audit_systems_metrics.py)
preserve every source/raw identity. Accepted terminal work can be an incomplete
population step: topology377 has 5,555 complete steps plus one accepted chunk.
Do not round all evaluation counts into complete 16-chain updates.

| Topology | Screen completed at, s | Accepted complete live steps | Median step, s | Between-step minus within-step gap, ms |
|---|---:|---:|---:|---:|
| 377 | 163.54 | 5,555 | 2.567 | 13.96 |
| 378 | 172.76 | 5,227 | 2.718 | 3.35 |
| 379 | 183.80 | 4,959 | 2.858 | 2.91 |
| 380 | 173.19 | 5,247 | 2.704 | 3.69 |
| 381 | 177.20 | 5,131 | 2.764 | 4.27 |

Timing window is 6,300–7,200 scored seconds, with 314–349 complete intervals per
row. A within-step interval brackets the second Objective chunk; a between-step
interval additionally brackets the update/controller and next first chunk. Their
difference is only 0.10–0.54% of median step time. It is **not an identified CPU
overhead measurement or rigorous upper bound**: chunk-dependent physics/runtime,
logging, asynchronous work and transient stalls can differ. It is evidence against
assuming tens of percent are available from Python cleanup. Topology381 is useful
runtime evidence despite its missing matched control in this local snapshot.

Screening ends within 1.14–1.28% of the full clock, including initial preparation.
Halving that interval recovers roughly 82–92 seconds (0.57–0.64% of budget);
it does not double whole-run throughput. Deleting screen evaluations additionally
changes proposal quality, so it is not a pure speed intervention.

At d=187 (topology377), a float64 `(16,d)` array occupies 23,936 bytes; X/m/v
plus a host feasible archive occupy 95,744 bytes in total, across host and device.
The 1,024-candidate host matrix is 1,531,904 bytes. Sixteen int32 per-slot ages
would add 64 bytes. These are not the simulator's live matrices/autodiff buffers:
native value-screen warmup reported a 48.17 GiB allocation request. Compressing
Adam moments cannot rescue that request. A structure-of-arrays population is
already present; claiming host row-major layout controls XLA's internal layout
would be incorrect. [S; OpenXLA source below]

## Source-backed opportunities and failure modes

**Zero-noise work still executes.** Baked `noise0=noise_final=0` leaves
`random.split`, `random.normal(sub,X.shape)`, multiplication by zero and addition
on every native step (1108–1123). The surrounding loop is not jointly jitted, so
whole-loop dead-code elimination cannot simply be assumed. Removing the unused
draw may save dispatch/kernel work, but no device timing has established its cost.
Keep the split/key consumption; signed zero and exceptional values mean deleting
`X+0` is not automatically a byte-identical rewrite. Any variant requires the
exact finite/nonfinite/signed-zero arithmetic audit and preserves every other RNG
use. This is a measured-cleanup hypothesis, not a new annealing algorithm. [S]

**Host barriers are more important than payload bandwidth.** Losses, feasibility
and penalties become NumPy arrays each step; improving archives copy X; the
NaN-rescue check unconditionally executes `np.asarray(X)` after the update (1141).
Moving only its finite reduction onto the device might reduce transfer bytes,
but leaves a host decision barrier and can add a kernel. At d187, one such full
population copy per topology380-sized run is only about 126 MB total. Aggregate
bytes do not establish expensive transfer time. Reuse already necessary host
values before inventing asynchronous logging or a second process. [S]

**Clock-preserving speedups need science validation.** LR, kicks and selections
use elapsed fractions; moment bias correction and history cadence use step counts.
Faster execution changes how many steps occur before each event. Even a
mathematically equivalent update is not guaranteed to improve equal-clock score;
it changes the time-to-step mapping. Raw JIT loop fusion also changes numerical
rounding, synchronization and admission granularity. Chunking many unlogged
steps can discard intermediate feasible incumbents or charge/log them after the
deadline. Keep exact Objective logging and feasibility enforcement. [S,A]

**Observation has a charged cost.** The future worker exports complete trace
snapshots at 1h and 2h only for `rank4_fixed_lr`/`rank4_current_selection`;
historical native references lack them. `trace(obj)` revisits every stored
loss/feasibility entry; durable JSON adds serialization, file fsync and directory
fsync. These callbacks are after the native log and inside the scored clock.
Do not confuse them with the Objective's own documented checkpoint time handling.
Capture their durations prospectively in matched arms; report the historical
contrast as including this instrument/allocation difference. Current-merit also
omits the native every-20-step merit-history copy, an unmeasured small saving. [W]

Full-vector histories are unnecessary for every update and insufficient for a
causal fork by themselves. Minimal event-only candidate/archive identities can
reuse existing host values. A usable fork still needs X,m,v,counters, RNG,
donors, controller, archives, protection state and consumed budget. Treat
restoration fidelity as a separate invariant, not a consequence of small files.
In particular, native `_save_ckpt` omits extrapolation `_chain_hist` and the two
demes' best/stagnation clocks. Its `cum_time` argument uses the post-screen loop
timer, excluding charged screening. Synthetic transition checks can expose these
omissions; matching X/m/v hashes cannot certify a restored physical trajectory
or preserved Objective budget. A new complete fork representation is required.

## Primary documentation: substantive sections read and transfer limits

1. **JAX, Asynchronous dispatch**, future arrays and benchmarking examples:
   NumPy conversion waits for device completion; a dispatch-only timer misses
   device execution. Block at the boundary being measured and include transfers
   in end-to-end timing. This explains the native barriers; it supplies no
   throughput estimate for this simulator.
   [Documentation](https://docs.jax.dev/en/latest/async_dispatch.html).
2. **JAX, GPU memory allocation**, default allocation and common OOM causes:
   the documented 75% preallocation makes a GPU-initializing parent a competing
   allocator; disabling preallocation can increase fragmentation and the platform
   allocator is slow. EXP085's measured parent allocation and EXP085R isolation
   repair fit this mechanism. Blanket allocator changes are not a scientific fix.
   [Documentation](https://docs.jax.dev/en/latest/gpu_memory_allocation.html).
3. **OpenXLA, GPU Architecture**, Layout Assignment and Fusion: logical array
   shape does not specify device physical layout; conflicting layouts can cause
   copies. Fusion avoids intermediate HBM traffic. Inspect generated computation
   and actual kernels before a C/Rust or manual-layout proposal; solver internals
   remain behind the sanctioned Objective contract.
   [Architecture](https://openxla.org/xla/gpu_architecture#fusion).
4. **JAX FAQ, jit changes exact numerics**, algebraic simplification examples:
   compilation can reorder/elide arithmetic and change finite or exceptional
   results. A fused Adam loop must be a new frozen scientific variant, with
   trajectory/feasibility checks; tolerance-equivalent first steps do not ensure
   repeatable nonconvex terminal outcomes.
   [FAQ](https://docs.jax.dev/en/latest/faq.html#jit-changes-the-exact-numerics-of-outputs).
5. **JAX, Profiling computation**, Perfetto/manual capture/XProf; and **GPU
   performance tips**, precision and PGLE: use a noninteractive bounded trace and
   complete device work inside its capture. PGLE may recompile during a run, so
   adaptation has charged cost. The performance tips explicitly target neural
   networks; bfloat16/multidevice recommendations do not transfer to one-GPU
   complex optical solves or certify coupled-power feasibility.
   [Profiling](https://docs.jax.dev/en/latest/profiling.html),
   [GPU tips](https://docs.jax.dev/en/latest/gpu_performance_tips.html).

Official warmups before logging do not consume the four-hour budget; total
container time remains capped at 4h30. The public contract permits documented
metadata inspection and context-based preparation, but this repository's AGENTS
requires pre-logging work to be instance-independent. Keep topology-conditioned
donor construction charged, as in the native recipe. Raw callable getters remain
unavailable before logging, so custom evaluator/constraint-gradient compilation
is charged too. No private simulator path or changed precision is proposed. [A]

## Retrospective: what should remain rejected

EXP085's n4/n8 OOMs were confounded by a 30,792 MiB parent context. EXP085R,
with parent/probe isolation, ran all cells: n8 added only 0.94%/0.41% evaluations
over n4 on350/351 while approximately halving per-chain updates. Its 64 scored
minutes consumed 1.4125 allocation GPUh including setup. This is runtime
saturation evidence for its eight-minute reset-only arithmetic, not native
rank4's four-hour width optimum. Keep the repaired process isolation. [P]

EXP075's ≥2.1859x evaluation throughput did not pass its bounded-harm/repeat
gate. EXP082's tested curvature relay lost all three four-hour pairs. Parallel
width, line-search counts, PSO populations, annealing proposals and BO simulation
efficiency must all be translated into accepted feasible improvement per remaining
second. Revive width only after measured same-hardware native saturation changes;
revive curvature only with a diagnosed precision/conditioning/action failure;
revive expensive learned proposals only when their sparse amortized cost is
repaid against this donor portfolio. Lower overhead is not evidence of better
basins. [A; previous synthesis]

## Two conditional experiments; neither is a new queue instruction

**SYS1 — measure the historical-reference instrumentation difference, zero GPU.**
Question: is 1h/2h full-trace serialization plausibly large enough to affect a
near-tie? Use exact retained native377 `(92101,92201)` and379 `(92103,92203)`
raw rows in the evidence ledger, truncated at3600/7200, and the EXP096 frozen
`trace`/JSON schema. Compare full-history materialization+durable local writes
with the same worker's small progress payload; same payload identity and storage
directory, alternating order,20 repetitions per topology/cutoff after one warmup.
CPU allocation estimate30min implementation/review, benchmark cap5min,0GPUh;
record raw/schema hashes, bytes, serialization/write/fsync timings and p50/p95.
This is a local-host lower-fidelity diagnostic: existing JSON cannot reproduce
GPU-array synchronization or Lustre latency. No terminal score conclusion follows.
If estimated two-checkpoint cost exceeds14.4s (0.1% budget), flag timing materiality;
otherwise do not claim zero impact. Future already-justified matched arms must
time the real callbacks. No isolated extra GPU job is justified by this audit.

**SYS2 — zero-noise execution elision, only if a native profile identifies ≥1%
recoverable whole-step time.** Question: does omitting just the unused normal
draw/multiply/add improve end-to-end throughput without changing update bytes
at fixed inputs and clocks? Preserve key splitting, all Adam arithmetic, screen,
16 slots/chunk8, beta2, LR/kicks/selection/history and exact Objective calls. First
do local arithmetic checks on signed zeros, finite extremes and nonfinite inputs;
do not call matching one initial batch a trajectory proof. Use the same377/379
seed triples as SYS1. If the profile gate passes, a separately authorized 4-cell
600s diagnostic (native/variant, reverse order on379) costs0.667 scienceGPUh,
with ≤1.25 allocationGPUh including fresh-process warmups. Retain original4h
schedule and label600s as a censored runtime probe, not shortened-budget quality.
Log blocked step timings, compiler time, accepted batches, RNG/state hashes,
errors and timing parity. Kill if <1% end-to-end gain, arithmetic divergence or
any feasibility/admission invariant fails. A passing microprobe only permits
consideration of a full paired377/379 comparison:16 scienceGPUh, plus setup,
because historical clocks/instrumentation cannot prove a tiny speed intervention.
Proposed full-budget development gate: mean loss delta≤−0.02, neither harm>+0.05;
this is a decision rule, not statistical confidence. Current timing brackets make
the prerequisite doubtful: defer before this freeze unless stronger evidence arises.

## Cross-review resolutions and priority

EE's scalar active-constraint projection is preferable to assuming a free full
Jacobian. At2.704s/step, every16 updates yields at most about83 derivative queries
per one-hour tail; a5% overhead ceiling permits about2.17s/query including amortized
compilation/checks. Define its proposed d as additive `X_next−X`, since native
`upd` is subtracted. Linearized feasibility still requires exact acceptance.
PhD's per-slot correction age costs negligible memory, but scalar-to-vector
arithmetic can change compilation/rounding; separate that from the intended age
intervention. Both proposals need the full missing forks and matched telemetry.

Finish EXP095/096/097, retain their exact comparator caveats, and prioritize
causal search-quality evidence over these conditional speed projects. Preserve
September9 18:00CEST freeze,40 scienceGPUh untouched confirmation,8GPUh
transfer/repeat and September12 review-ready milestone. The local snapshot has
four complete rank4/control pairs; queued arms are not completed evidence. [A]

## Local source pointers

- **[S]** [Native recipe](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/run_data/exp092/reference/rank4_compatible.py:741), ranges612–653,741–753,846–878,1018–1149,1439–1451,1494. SHA256 `54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3` matched topology380's frozen archive member, source `62cc3d0dddd16e65966e3bc257546e6c7f95d742df0fec953acccb128e3bc437`.
- **[W]** [Worker](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/public_reference/worker.py:34), trace34–42 and callback81–108; [durable JSON](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/campaigns/durable_json.py:10); [Objective logging contract](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/dfbench/Objective-API-Reference.md:630). Historical and EXP096/097 archives retain their own worker bytes.
- **[P]** [EXP085R terminal](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/research_artifact/evidence/reports/exp085r_terminal_2026-09-05.md), source `93441757c26defd4375226751c7c17be276f2f6a52aeca1b448c473514e9e41b`; [preregistration](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/experiments/exp085/preregistration.md); parent-memory record in STATUS483–487. These profile counts are a validated-report reference, not newly revalidated raw rows here.
- **[A]** [STATUS](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/STATUS.md), [round2](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/lab/round2.json), [submission contract](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/submission.md:66), [scoring](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/scoring.md). Evidence-ledger source identities govern scores; the PAPER/catalog snapshot has an older cutoff.
