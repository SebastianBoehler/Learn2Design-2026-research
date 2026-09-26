# NEXT-WAVE-001 systems and profiling review

September 25, 2026. Independent read-only review of the locally retained nine
NEXT-WAVE raw directories, their [deployment](../../run_data/next-wave/deployment.json),
per-arm retention receipts, source validator, [preregistration](../../lab/next_wave/preregistration.md),
and prior [systems review](2026-09-24-next-systems.md). Frozen campaign bytes and
cluster state were not changed. The [research guide](../agents/research-approach.md)
and [scoring contract](../scoring.md) control interpretation. All observations
below are A100 development observations on reused 425/426, not H100 forecasts.

## Evidence integrity and scope

All three mechanics pilots and six full arms have locally retained `result.json`,
`curve.json`, `pre-evaluation.json`, `scored-start.json`, `validated.json`, and
source-specific artifacts. I checked each local inventory against its
`retention-{pilot,arm}-*.json` receipt, the result SHA against `validated.json`,
job ID/source consistency, and the shared evaluator fingerprint. All nine
checks matched. The worker's [validator](../../lab/next_wave/validate.py) had
already checked every recorded artifact SHA, exact source/base/assignment,
full Objective curve, feasible endpoint, method mechanism and aux schema before
issuing those stamps. This review did not rerun the 1.31 GB full hash pass or
replay optimizer transitions. Those are distinct levels of assurance.

All six science arms report `full14400`, 14,400.8–14,402.4 scored seconds,
and A100 PCIe 40 GB. Their raw curves count the complete scored evaluations;
the validator computes the best feasible endpoint only at timestamps at most
14,400 seconds. All six use source SHA-256 `eba9faa3c2d3b5c0ba9f0c1e5b6cd289d78426ca9a00e7dae785f4a96c648639`,
evaluator fingerprint `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`,
JAX 0.9.0.1 and dfbench 0.3.3; GPU UUIDs differ by lane. Matched 426 arms
share optimizer seed 200108 and base hash `138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d`;
matched 425 arms share seed 200107 and base hash
`1df504304515379a350dbe601c2ccf6bdc6e347e69441a788fcde8b29edd4c6b`.
Each method retains its own `algorithm_source.fork_sha256`; the shared campaign
source does not imply an identical optimizer fork. Topology and proposal seeds
are separately recorded in each assignment. The full local corpus is 3,269
files and 1,311,949,708 bytes. The 425 Lookahead directory alone is 646 MB;
retained bytes are evidence cost, not a measured GPU time.

## Where scored time went

| Arm | Best feasible loss | Scored evaluations | Gradient calls captured | Aux samples | Measured special work |
|---|---:|---:|---:|---:|---|
| C426 `2915327` | 0.405152 | 128,808 | 14,950 | 247 | 8,192 proposal evals; 901.8 s proposal block; 7,475 gradient waves |
| P426 `2915328` | 0.375429 | 130,376 | 15,146 | 242 | 8,192 proposal evals; 895.9 s proposal block; 7,573 waves |
| U426 `2915329` | 0.277578 | 130,088 | 15,110 | 301 | 8,192 proposal evals; 898.2 s proposal block |
| C425 `2915333` | 0.174532 | 133,656 | 15,556 | 311 | 8,192 proposal evals; 876.8 s proposal block; 7,778 waves |
| L425 `2915334` | 0.410890 | 133,136 | 16,516 | 305 | No proposal block; 8,258 waves; 26,400 interpolated slots |
| R425 `2915335` | 0.181265 | 131,280 | 16,234 | 327 | No proposal block; four routing episodes; 16 accepted children |

The proposal block is about 6.1–6.3% of the scored budget in C/P/U, following
roughly 111–118 seconds of initial screening on these cases. C426 and P426
have similar allocation, with 98 fewer C gradient waves (1.3%). U has 15,110
captured gradient calls, normally two eight-point calls per sixteen-point
wave. More evaluations or a faster early curve do not establish greater
four-hour utility: U426 improved its earlier 0.404380 endpoint to 0.277578
but still loses to retained N426 0.159484. C426 did not beat its contemporary
P426 arm. On 425, C and R are slightly better than historical N425 0.185342,
but both lose decisively to U425 -0.032796; L loses to U and S425 0.000662.
These are whole-policy comparisons. The P426 exact-seed endpoints 0.154376,
0.405114 and 0.375429 make a 0.005 one-run lead untenable as a systems or
algorithm effect without replication. The prior three-case 423/425/426 panel
favored U's equal-case mean 0.055025 over P 0.155080, M 0.089729, T 0.345452
and N 0.233836; the present two-case wave must not be merged with it as an
independent or equal-case confirmation panel.

R's four routing episodes began at 1,800/3,601/5,401/7,201 Objective seconds
and each occupied about 10.5 scored seconds. Sixteen stages scored 17 real
candidates each in padded batches of eight: 272 distinct requested candidates,
384 charged probe rows, 112 padded rows. Padding is 29.2% of probe rows but
only 0.085% of the arm's 131,280 evaluations. `routing.spent_seconds=71.82`
includes recurring host hooks and episode work, with nested timings; it is
neither exclusive GPU time nor a number to add to episode durations. R's
observed 1,856 fewer evaluations than L cannot itself explain the endpoint
difference or establish a GPU bottleneck. The 2,400-second pilots showed the
intended mechanics (C 783 cooling steps, L 4,256 interpolated slots, R four
installed children), but their losses do not rank four-hour policies.

## What the richer recording resolves

The [aux capture](../../lab/next_wave/aux_capture.py) copies *already returned*
coordinates, gradient, loss, feasibility, penalty, sensitivity, group powers
and signed threshold headroom at the first/every 100th gradient call and at
each newly feasible best. It makes no extra simulator call. P/C also retain
paired pre-update moments, age, lineage, events, selected incumbent and alpha;
L retains interpolation/evaluation/reset states; R retains candidate probes,
physical feasibility, insertions, release/protection and post-event states.
The full Objective curve supplies every scored loss/feasibility outcome. These
fields establish that the intended interventions happened and support targeted
geometry audits. They do not reconstruct every optimizer transition, the
unobserved trajectory of rejected starts, or a true high-dimensional landscape.

Improvement-triggered aux samples are selected *because* the outcome improved.
Pooling their headroom, gradient or feasibility values as a population sample
would bias the account of typical states. Analyze the every-100th-call samples
separately from improvement events, and compare equal Objective time or update
index. The R value-only probe batches are absent from the generic gradient
`aux_capture` but present in R's own hashed probe files. The retained C/P
lineage makes the winning basin identifiable at an event; it does not create
counterfactual evidence that another admission would have failed.

## Clock and overhead limits

Objective seconds are the score budget. `telemetry.capture_seconds` records
19.6–25.7 seconds for each C/P full arm, or about 0.14–0.18% of 14,400;
`portfolio_audit.seconds` records 14.7–21.7 seconds of state writes. The latter
is called within telemetry capture, so summing these counters double-counts.
`telemetry.finish_seconds` is only about 0.02 seconds. There is no timer around
`Capture.observe`, so the overhead of hundreds of NPZ writes and host
conversions cannot be inferred from those counters. L has no analogous
audit timer; R's `spent_seconds` includes nested operations. Objective wall
time also includes physics, JAX synchronization, host selection, telemetry,
allocation and any compilation after logging. None of these records is a
GPU-kernel profile or an occupancy measure. The earlier C/P initial-coordinate
clock drift is plausible, but the existing timings cannot assign its endpoint
effect to aux capture, GPU load, or scheduler placement. C changes alpha as
well as clock, and the C/P 426 contrast does not isolate timing.

For a **future-only**, narrow timer refinement, time `Capture.observe` with
`perf_counter` in an aggregate counter and label it as inclusive host wall time;
record call counts and bytes written per phase. Time the already-called
Objective value-only and value+gradient methods around their returned results,
then record phase start/end Objective seconds and evaluation counts. Keep
these counters separate from nested P/L/R observer timers and record no new
simulator call or per-step NPZ. If a later profiling pilot identifies a large
gap, use a separately registered JAX/Nsight trace on a short, source-matched
pilot to locate device work. An instrumentation-on/off paired full arm would
be needed to estimate causal score perturbation; counters alone cannot do so.

## Primary literature and transfer

I read the public full HTML main text of Mattson et al.,
["MLPerf Training Benchmark," arXiv:1910.01500v3](https://arxiv.org/html/1910.01500)
(March 2, 2020), especially sections 2.1 and 3.2. Its precise relevant point
is that throughput gains can worsen quality or time to target and that
run-to-run variability and system-specific numerics complicate comparisons.
It predicts a raw signature here: evaluation counts and early rates need not
track best feasible four-hour loss, while same-seed endpoint spread can persist.
The U/P/C data exhibit those patterns, but this paper does not diagnose their
cause or transfer its MLPerf training rules to this competition. The current
[JAX asynchronous-dispatch documentation](https://docs.jax.dev/en/latest/async_dispatch.html)
was also checked: host dispatch timing alone can omit queued device work;
reading arrays or waiting for readiness synchronizes. This supports separating
host hook counters from Objective time, not a claim that async dispatch caused
the observed P spread.

The official target uses an H100 SXM5 80 GB, while these runs used A100 PCIe
40 GB. The common `screen warm failed` messages involve a 48–54 GiB A100
allocation attempt followed by the registered fallback warm path; they are
not scored optimizer failures. A different H100 memory envelope may change
warmup, compilation, batching and update count. Freeze a method before an
untouched 427/428 confirmation and measure on the target runtime before any
hidden-score or rank claim. On this evidence the useful follow-up is a
matched, full-budget anchor and method contrast with explicit repetition,
while retaining the new aux/event captures for mechanism diagnosis.
