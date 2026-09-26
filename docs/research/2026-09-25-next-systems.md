# Systems review: the clock is an optimizer input

Independent active review began **2026-09-25 08:33:26 UTC**; completion and
elapsed time appear below. Research and local read-only validation only:
no Objective evaluations, cloud commands, submission changes or frozen edits.

## Decision

Prioritize a controlled update-index cooling experiment and exact scalar
decision capture. There is presently no measured case for a large GPU/kernel
rewrite. P/M/T have almost identical continuation throughput within a topology,
while their endpoints differ substantially. The first P/M coordinate divergence
is explained by the learning rate's wall-clock input; its responsibility for
the eventual endpoint divergence remains unproved.

Preserve both P426 results and P423's discovery. Neither the poor repeat nor
the earlier win alone is an adequate description of P. M425's advantage starts
before its moment-retention intervention, so that comparison cannot establish
the intervention's benefit.

## Evidence and reproducibility

Read STATUS, submission/scoring contracts, current manifest, research approach,
catalog guidance, Sep24 overnight review, Sep25 results/repeat reports and the
[mathematics review](2026-09-25-next-mathematics.md). Independently reran
`lab.overnight_wave.validate.validated` for every locally retained arm using
`.venv/bin/python`: **all nine pass**, including retained-array/hash checks.
Read raw results, curves, acquisition arrays, sparse evaluated states,
selection/restart events and all runtime manifests. No simulator was invoked.

Authoritative payloads: [arms 0–8](../../run_data/overnight-wave/retained-20260924/arms).
Campaign source is
`a367bd7c5afe3e731bdbc248e6f499dbfe8ff2ce2d1cbf0db30b7380c1e2d280`.
Checked archived telemetry, portfolio and reset-age source against current
bytes. All nine package, resolved-distribution, evaluator-source, process,
environment and JAX records agree. Evaluator fingerprint is
`96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.
Hardware UUIDs and host RAM differ; these are not identical physical executions.
The recorded devices are A100 PCIe 40 GB, driver580.173.02, CUDA13000, x64 JAX.
Allocation is four CPUs/32 GB; host totals are not the allocation.

The official score remains mean best feasible logged loss at14400 seconds on
new hidden topologies and H100 80 GB. The development GPU and repeatedly used
cases do not establish that generalization. Public context and Objective
warmup may precede logging; instance scoring and custom raw-callable
compilation must remain inside the charged interval. The official container
limit is4h30, distinct from the development4h35 allocation envelope.

## Measured acquisition, throughput and feasibility

P/M acquire1024 native and8192 fixed proposals; T acquires1024 native.
Continuation rate below is `(total evaluations - acquisition count) /
(14400 - main_started)`, including any final partial batch. These are
end-to-end observed rates, not CUDA kernel timings.

| Case/method | Endpoint | Main starts(s) | Proposal cost(s) | Total evaluations | Gradient waves | Continuation eval/s | Feasible logged fraction |
|---|---:|---:|---:|---:|---:|---:|---:|
|426 P|.405114|1011.56|895.50|130280|7567|9.042|.794|
|426 M|.404970|1008.31|893.65|130688|7592|9.071|.822|
|426 T|.386294|113.23|0|130560|8096|9.067|.760|
|425 P|.313491|990.77|878.37|134104|7806|9.314|.768|
|425 M|.074027|988.47|876.70|134624|7838|9.351|.800|
|425 T|.232773|109.64|0|134368|8334|9.331|.766|
|423 P|−.253365|1093.87|969.20|119512|6894|8.289|.863|
|423 M|−.209809|1098.90|974.72|119568|6897|8.296|.840|
|423 T|.417290|123.39|0|119480|7404|8.297|.857|

Acquisition spends about15–16 minutes on the8192 proposals, roughly6–7% of
the complete budget. T fits about500 additional16-chain waves, yet does not
produce a reliable endpoint gain. Removing proposal cost is therefore not
sufficient. Conversely P423 supports retaining useful proposal/donor paths;
the panel does not prove their average benefit over U.

The first1024 screen completes at109.24–109.27s on425,112.94–113.13s on426,
121.98–122.52s on423. All logs report a failed native64-point warmup requesting
48.53–54.83 GiB, followed by screen chunk size8. This is caught Objective
warmup behavior on40 GB hardware, not a scored-run OOM or invalid result.
It does not establish a large startup bottleneck: prelogging setup duration
was not separated, and80 GB official hardware changes this constraint.

Late inter-chunk timestamp medians are about.854–.857s on425,.881–.882s on426,
and.962–.963s on423. Their99th percentiles are about.934–.948s and1.048s,
respectively. These include synchronization and host work. Without a device
trace, SM utilization, kernel durations and compile/transfer costs are unknown.

All recorded losses are finite. The native screen has346/1024 feasible points
on426,504 on425,658 on423 in all matched methods. Broad failure to find any
feasible point is not the problem. Overall feasibility fractions describe
correlated trajectories; they are not success probabilities over topologies.
Signed physical constraint headroom is absent, preventing attribution to a
specific power constraint or confident near-boundary numerical diagnosis.

## First-update clock drift: an exact local explanation

P/M acquisition and selected-start arrays match exactly within each case.
Actual first-step noise is zero: constructor defaults are overridden by the
baked policy. With fresh moments and clipped gradient g, the first update is
`x2=x1-alpha*g/(abs(g)+1e-8)` and `alpha=.2-.0000125*t`.
I independently fitted alpha from the retained first two states; maximum
coordinate reconstruction residual is below1.84e−15 for all nine arms.

| Case | Alpha P | Alpha M | Implied read time P/M(s) |
|---|---:|---:|---:|
|426|.18729911600649|.18735852599740|1016.071 /1011.318|
|425|.18758296805918|.18761075813472|993.363 /991.139|
|423|.18628522562981|.18622189051807|1097.182 /1102.249|

The resulting coordinate discrepancies are2.78e−5–6.33e−5; the corresponding
gradient-only contributions are2.60e−14–6.85e−12. The mathematics report's
decomposition is consistent with this independent fit. A one-second delay
changes alpha by1.25e−5 even if the numerical gradient is unchanged.
Recorded preupdate-state timestamps precede the inferred alpha reads by
roughly.65–1.36s: storing that timestamp alone is not recording alpha's input.

For old versus repeated P426, old x2 was not retained. The mathematics
review's timing bracket implies an alpha difference7.67e−5–1.08e−4, much
larger than the first-gradient perturbation, but it is a bracket, not an exact
reconstruction. The .250738 final repeat spread cannot be assigned wholly to
clock drift from these observations. GPU roundoff, adaptive decisions and
timing interact later. Same seeds and package hashes do not promise a matched
trajectory when the policy explicitly consumes wall time.

## Donor timing and telemetry costs

Donor-transplant event counts are P/M/T12/12/12 on426,12/15/21 on425,
and9/27/15 on423. Scheduled interventions recur near4608s and7488s, while
adaptive interventions branch much earlier. The7200s selection occurs at
waves3503/3509/4020 on426,3618/3626/4145 on425,3172/3162/3661 on423.
Equal wall-clock event times therefore do not mean equal optimizer age or
state. M425 already reaches.185622 before7200s versus P's.351483. A claim
that retaining moments at that selection created the lead is temporally false.

All ultimate incumbents occur late, between14022s and14397s. This supports
complete-budget comparisons; it does not license eliminating policies from
early loss. Donor identity alone is also insufficient: donor723 has different
perturbed birth coordinates, slots, clocks and continuation histories in
P/M/T423. The donor723 diagnosis in the mathematics report is stronger than
an origin-label correlation, but still not a randomized transplant test.

Nine retained arm directories contain3036 files,907,136,458 bytes:58–123 MB
per arm. Sparse state files are37.5–45.2 MB per arm. This is inexpensive
relative to the storage allowance; reproducing every gradient wave is not
necessary for the first-update finding.

**Correct an accounting trap:** `telemetry.capture_seconds` includes calls to
the parent state writer; `portfolio_audit.seconds` also times those writes.
For P426 the reported28.470s and22.621s overlap. Their sum51.091s is not a
measured additional telemetry cost. Across arms capture is27.23–34.02s and
parent writes20.59–27.47s. Without exclusive timers, the union lies between
the larger timer and their sum, and neither measures a causal counterfactual.
These totals are small fractions of four hours, but early delay still changes
the learning rate and can redirect a trajectory. “Small overhead” does not
mean “scientifically inert instrumentation.”

## Primary sources and reading depth

1. Hansen et al., [COCO: Experimental Procedure](https://arxiv.org/pdf/1603.08776),
   v2, six pages: read main sections1–4, including initialization, restarts and
   timing. Record evaluation effort and execution time distinctly. Its generic
   setup does not override this challenge's permitted public context.
2. Hansen et al., [COCO: Performance Assessment](https://arxiv.org/pdf/1605.03560):
   read sections1–2.3 and the authors' runtime discussion, not the entire
   sixteen-page paper. Fixed-target and fixed-budget views answer different
   questions; failed targets remain censored observations. Official14400s
   endpoint mean remains primary here, not COCO's preferred plotting metric.
3. [JAX asynchronous dispatch](https://docs.jax.dev/en/latest/async_dispatch.html)
   and [benchmarking](https://docs.jax.dev/en/latest/benchmarking.html): read
   main sections. Host materialization synchronizes results; dispatch duration
   alone is misleading. Separate compilation, transfer and execution when
   diagnosing, while retaining complete charged time for performance claims.
4. [JAX profiling](https://docs.jax.dev/en/latest/profiling.html): read programmatic
   trace and synchronization sections. Capture existing work and close after
   completion. `create_perfetto_link=True` can block awaiting a browser visit;
   unattended jobs need noninteractive file capture instead.
5. [cuBLAS13.0 reproducibility, section2.1.4](https://docs.nvidia.com/cuda/archive/13.0.0/cublas/index.html#results-reproducibility):
   read reproducibility and stream/workspace conditions. Version/device/SM
   conditions and concurrent streams matter. Unset CUBLAS_WORKSPACE_CONFIG
   does not prove nondeterminism; no retained trace establishes relevant
   cuBLAS calls or streams. Changing it blindly is not the present priority.
6. [JAX memory allocation](https://docs.jax.dev/en/latest/gpu_memory_allocation.html):
   read allocation/OOM sections. Allocator changes trade fragmentation, memory
   and runtime stability. None makes a54 GiB allocation fit a40 GB device;
   broad allocator tuning is not justified by the caught warmup alone.

## Two bounded future directions

**A. Full-budget P with update-index cooling.** Support the mathematics
review's concrete candidate: preserve acquisition,16 chains, donor streams,
source protection, mixed correction ages, selections and restarts; change
only `alpha(k)=.2*(.1+.9*max(0,1-k/7000))`, k starting at0. Continue at.02
after7000 updates until the real14400s deadline. No additional evaluations;
negligible scalar overhead. The7000 scale is a declared development choice.

Expected signature: alpha at equal k is invariant to injected fake-clock
delay; initial coordinate mismatch follows gradient error instead of a
1e−5 clock term. Record actual alpha to test this. Reject the implementation
if that invariance fails. Endpoint benefit requires complete paired runs
against P and U; a mechanism pass is not a promotion gate. This also changes
first alpha from about.187 to.2, so improved loss would establish the complete
new schedule's value, not isolate clock sensitivity alone. Wall-time branches
remain sensitive, and H100 may reach the floor earlier. Do not promise bitwise
reproducibility or tune the scale silently on held-out cases.

**B. Equal, bounded causal telemetry in every compared arm.** Save the exact
already-consumed alpha/progress value, wave, event ordinal, selected donor,
effective correction ages and decision threshold values. Buffer scalar rows
and flush with the existing50-wave snapshot cadence. At paired snapshots,
save preupdate state and the parameters actually used by the next update.
No extra Objective call and no recomputation of auxiliary physics is needed.
Add exclusive timers around evaluator readiness, host update and serialization;
separate them from nested inclusive counters. Existing public auxiliary values
may be retained if already returned, without an extra evaluation.

For a kernel decision, capture only eight existing waves after initial
compilation, using noninteractive JAX trace files, identically across arms;
cap trace storage before starting. All trace overhead remains charged.
The trace should distinguish host gaps, transfers, compilation and kernels.
Do not build a GPU rewrite if host/serialization critical-path share is below
5%; consider one only when a repeatable avoidable share exceeds10–15%.
These thresholds are decision rules, not measured current values. A short
mechanics/profile check verifies capture and cost; it cannot reject an
optimizer family for its four-hour endpoint.

## Three-lane schedule realism

Recommend P / index-cooled P / U on425 as one concurrent afternoon wave,
then the same trio on426 for an evening wave, with lane allocation rotated.
If a third overnight wave is authorized, use423 to test preservation of its
discovery. Keep instrumentation identical and examine all complete results;
do not change the candidate mid-panel. Fresh427/428 remain confirmation cases
only while untouched. Historical S comparisons need their explicit denominator.

Budget4h35 allocation plus a5-minute dependent smoke per wave: approximately
4h40 each,9h20 for two waves or14h for three, excluding queue delay and any
new mechanics pilot. A2400s pilot with its existing setup envelope can add
roughly1h10 before dependent science. These are conservative reservations,
not measured cold-start durations. Scored-start files cannot reconstruct
Slurm start/end; terminal accounting was not retained locally. Persist that
receipt in the next campaign. Nine science arms consume36 scored GPU-hours;
the three-wave allocation-plus-smoke envelope is42 GPU-hours before pilots.
This is a scheduling recommendation, not launch authorization.

The coordinator's subsequent combined proposal is **C/P/U on426**, then
**C/Lookahead-S/routing on425**. Assuming C is the index-cooled policy, the
first wave has the appropriate contemporary controls. The second is a valid
development screen of complete policies, but lacks contemporary U425 and
parent S425: historical comparisons cannot isolate the Lookahead or routing
intervention from observed runtime sensitivity. Report that limitation rather
than calling wave2 a causal ablation. Do not gate full four-hour arms on short
loss screens. Routing must retain actual decision scores, candidate identities,
source allocation and consumed random inputs; Lookahead must distinguish slow
and fast coordinates and match retained moments to the evaluated fast state.
Any auxiliary scoring/compilation is charged. The same9h20 two-wave envelope
applies, plus pilots and queue delays; the overnight window need not imply an
additional unapproved wave.

Review completed **2026-09-25 08:43:54 UTC**, approximately **10.5 minutes**
active review/research. Local validators passed for all nine arms. Final
Markdown whitespace was checked directly; `git diff --check` was unavailable
because the host Git entrypoint requires accepting an Xcode license.
