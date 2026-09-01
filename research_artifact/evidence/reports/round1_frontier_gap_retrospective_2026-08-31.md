# Round 1 frontier-gap retrospective and Round 2 plan

Date: 2026-08-31  
Evidence cutoff: EXP-069S and the 2026-08-31 organizer email  
Research window: **2026-08-31T08:25:32Z--10:02:29Z (96m57s)**

## Executive diagnosis

Codabench submission 48 scored **0.885837**, ranking **31/43**; the organizer
reported a best score of **0.019674**. These are email facts, not independently
retrieved leaderboard rows. The exact submitted ZIP remains bound by
`submissions/current/manifest.json`; no hidden topology score, trace, runtime,
error, or competitor method was disclosed.

The result is consistent with our own evidence but not with our estimate of the
frontier. Submission 48 is `0.866163` above the winner and its positive loss is
`45.03x` the winner's (a descriptive, unstable near-zero ratio). Thirty entries
were ahead and twelve behind. EXP-051's exact candidate averaged `1.577190` at
20 minutes, so the hidden four-hour mean is `0.691353` lower (`43.83%`), despite
nonmatching topologies and clocks. It is also numerically better than the official
AdamGD `1.1 +/- 0.3` anchor, although that comparison is unpaired.

The main failure was **research allocation**, not evidence that submission 48
malfunctioned. Round 1 learned a real but heterogeneous second-order mechanism:
moment reset and feasible-archive reanchoring sometimes rescue Adam. It spent many
sequential gates tuning that mechanism while weakly screening or never testing
whole basin-discovery regimes already present in the public dfbench 0.3.3 wheel:
IPOP/BIPOP/active CMA, Nevergrad, EvoX population variants, TuRBO, basin hopping,
Powell trust-region methods, and many gradient optimizers. The leaders' methods
remain unknown. The gap only establishes that our family did not approach the
observed field frontier.

## Evidence and research method

Frozen JSON and fingerprints were read before derived reports. The reconstruction
used the [scoring contract](../../../docs/scoring.md), [submission contract](../../../docs/submission.md),
exact submission manifest, raw-snapshot tables, post-snapshot EXP-068/069 ledgers,
and the H100 profile. The active research window inspected primary papers, official
documentation, public source, release histories, issue comments, the dfbench 0.3.3
wheel, and the full HDF5 corpus. No GPU, provider, Codabench, W&B, or latenttrace
query or mutation occurred.

Important evidence classes are not interchangeable: standalone fresh-topology
runs can inform submission performance; shared-prefix forks isolate actions;
selected seeds and short screens generate hypotheses; zero-evaluation preflights
test protocol only; invalid ledgers test neither arm.

## Chronological Round 1 retrospective

All measured campaign GPUs below were read from run records, not directory names.
Unless stated otherwise, topology and optimizer randomness were historically
coupled by one seed; that limits variance attribution.

| Era / hypothesis | Exact contrast and evidence | Decision and transfer |
|---|---|---|
| Legacy--EXP-020: establish an incumbent and add breadth | Fixed/clipped Adam, schedules, shallow restart/population variants; mostly 45--1,200 s development on A100, tiny `n`; legacy best groups were selected development evidence. | Adam `lr=0.2`, clip 1 became control. Population work was too shallow to prune population search as a family. |
| EXP-021--026: escape plateaus or enforce feasibility | Feasible line search 0/3, `+1.049`; perturbed walkers 2/3 but `+0.160`; cold/hot restoration 0/3; orthogonal kick 2/3 but `+0.131`; stagnation reset 1/3, `-0.027`. Matched A100 short clocks. | The exact interventions were rejected. Line search, population exploration, and perturbation families were only weakly screened. |
| EXP-022: eliminate implementation throughput as bottleneck | Stock Optax Adam versus JIT Optax/fused Adam, 3 topologies x 120 s, A100-SXM4-80GB. Warm rates were 2.69--2.95, 2.73--3.00, and 2.73--3.00 eval/s respectively. | No decision-relevant fused speedup. This says nothing about batched independent candidates. |
| EXP-027--033: midpoint reset and state causality | Midpoint reset passed 2/3 then 3/3; standalone schedule passed 2/3; common-prefix full reset passed 2/3. Gauge recenter 1/3 and penalty homotopy 1/3 failed. At 25-minute tails EXP-033 reset versus continuation differed by about `0.001` mean and failed. | A short-horizon state effect was real, but did not transfer as a uniform long-tail improvement. The campaign nevertheless continued to emphasize reset timing. |
| EXP-034--037: semantic/topology initialization | Semantic overlay beat random base 3/3 at 5 min and 2/3 at 20 min; at 1 h it won 1/3, and strict submission-clock replay won 1/3 with mean harm `+0.972`. | Exact overlay rejected for transfer and clock comparability. Topology-conditioned initialization as a family was not pruned. |
| EXP-039--042: pools, curvature, and resets | Two-base early commit 0/2 (`+1.152`); guarded 15-step L-BFGS 2/3 with favorable `-0.593` but failed mechanism/robustness; progressive multistart 0/2 (`+1.514`); fixed 20/60 reset later won 3/3 with `-0.960`. | Pool implementations were underpowered. Guarded curvature remained promising but weakly screened. Fixed resets earned a candidate role. |
| EXP-043--051: identify reset/reanchor policy | One versus two resets won 1/3 (`+0.938`); third-reset probe worse; event reset 0/3 (`+1.217`); archive screen 2/3 (`-0.179`). Archive confirmation improved mean by `-0.763` but won only 5/10, so failed breadth. Dynamic timing passed 2/3; fixed 80% lost breadth 3/5. EXP-051 exact 20/60 archive candidate beat Adam 6/10: `1.577190` vs `2.492913`, delta `-0.915723`, median delta `-0.148931`, candidate SEM `0.4548`, bootstrap one-sided upper `-0.118168`. | Evidence supported submission 48, not a universal reset law. Much of the mean gain was rescue-concentrated; EXP-051 was a 20-minute selection gate, not a four-hour forecast. |
| EXP-052--055: current versus archive action | Common-prefix mechanisms: current reset 4/4 (`-0.176`), archive 3/4 (`-0.338`, one rescue). Exact current-vs-archive won 1/5 with `+0.408`; selector fork had archive 5/6 but selector only 3/6. | Uniform selector/archive variants rejected. Shared-prefix results legitimately show action heterogeneity, not standalone superiority. |
| EXP-056--062: donor and topology priors | Typed donor 1/5 (`+0.341`); two richer representations rejected; topology-disjoint role endpoint signal passed offline; labels were insufficient; downstream confidence gate won 2/5, mean `-0.236713`, worst harm `+3.361586`. | Exact representations/static prior were rejected. Retrieval/learned initialization was not broadly tested; the useful signal was endpoint-only and unsafe downstream. |
| EXP-063--067: protocol and action labels | EXP-063 earlier-fingerprint zero-eval audit; EXP-064 source-matched H100 compatibility probe; EXP-065 archive vs role rescue on five shared forks: 2 rescue, 2 archive, 1 tie, mean `-0.275701`, worst rescue `+2.166648`; EXP-066 unrun; EXP-067 posthoc zero-threshold freeze, zero evaluations. | Uniform rescue lane closed; selector-data lane opened but five labels authorize no trained controller. None changed submission 48. |
| EXP-068--069S: ActFlow-inspired active trajectory controller | EXP-068 CPU/GPU preflights made zero Objective evaluations. EXP-069 and 069R failed the frozen 40/60 schedule after one prefix/continue fork. EXP-069S on A40 accepted topology-308 rows but campaign failed: `measured phases do not conserve the scored tail clock`. | **Invalid/unresolved.** Topology-308 prefix `4.920306` and tails (`4.505486` continue, `4.603610` current reset, `4.481322` archive, `4.483666` rescue) are descriptive artifacts only, not action evidence. |

The atlas contains 315 run-like artifacts, but 135 are Adam-like and 99 are
schedule/reset. That concentration, plus repeated `n=2--5` branches, is the main
opportunity cost: one matched public-family bakeoff would have discriminated a
larger performance-regime hypothesis than another reset coefficient.

## Forecast versus observation

An honest pre-email forecast was a central **0.9--1.0**, a broad plausible range
of **0.5--1.5**, and a conservative failure envelope of roughly **0--2**. This is
not a formal interval: the anchor was official Adam `1.1 +/- 0.3`; EXP-051's robust
median paired benefit was only `-0.149`; its candidate SEM was `0.455`; horizons
and topologies differed; and rescue effects were concentrated. A point forecast
near `0.95` follows from the external Adam mean minus that median benefit.

Thus `0.885837` is central, not anomalous. It is compatible with longer-clock
improvement of the exact artifact and provides no aggregate-only evidence for a
hidden-topology domain shift or implementation mismatch. Artifact hashes match,
and the score is better than the unpaired public Adam mean. To distinguish domain
shift from execution failure we need the ten per-topology feasible minima,
time-to-best/evaluation counts, feasible fractions, runtime/error records, and
ideally anonymized baseline rows. A single mean cannot identify tails or variance.

What failed was our competitiveness forecast: “consistent sub-0.5 would look
strong” understated a reported winner near `0.02` and a field with 30 entries
ahead. Local reset evidence predicted submission 48 reasonably; it did not predict
the field.

## Lane audit

| Classification | Families |
|---|---|
| Tried thoroughly enough to decide the exact rule | Adam `0.2`; fixed 20/60 full reset; archive reanchor breadth; event reset bundle; exact semantic overlay; exact typed donor/static role prior; tested action labels. |
| Weakly screened, do not prune family | Guarded L-BFGS/line search; progressive/two-base multistart; perturbation/orthogonal escape; penalty/constraint shaping; dynamic timing; topology retrieval; selector. |
| Invalid or unresolved | ActFlow/controller EXP-069/069R/069S; EXP-066; posthoc EXP-067 rule; cross-GPU ranking; A40/A100/H100 numerical parity. |
| Never run end-to-end in our campaign | Active/IPOP/BIPOP/sep CMA; Nevergrad NGOpt/TwoPointsDE; EvoX PSO/ES variants; basin hopping/dual annealing; TuRBO/SCBO/TuRBO-LBFGS; PDFO/PyBOBYQA/OMADS; ReSTIR/VAE; most 34 Optax and SciPy trust methods; a corpus-trained, topology-disjoint proposer. |

## Primary-source and public-implementation audit

The [dfbench 0.3.3 package](https://pypi.org/project/dfbench/0.3.3/) is MIT/alpha.
Its wheel publicly contains the families below and the competition base image
already supplies SciPy, Optax, CMA/CMAES, Torch/BoTorch, Nevergrad, and evosax.
However, dfbench's own `Algorithm-Status.md` calls only 11 classes (22 variants)
finished and 74 classes (88 variants) branch/merge-ready, even though their files
are in the wheel. Each adapter therefore needs CPU import, deterministic seed,
Objective lifecycle, feasibility logging, and budget-stop tests before a GPU run.

| Priority / family | Source, feasibility, and smallest useful check |
|---|---|
| **P1 restart CMA + Adam polish** | [pycma](https://cma-es.github.io/apidocs-pycma/cma.evolution_strategy.html) is BSD-3-Clause; dfbench's MIT wrapper searches the unit cube, vmaps candidates, and implements active, IPOP and BIPOP. The published vanilla CMA baseline (`4.1`) used one default population and no restart, so it does not reject these variants. Its scalar objective does not preserve our explicit feasible archive; adapt `vmap_value_aux`. CPU lifecycle test, then the recommended matched experiment below. |
| **P1 differential evolution / NGOpt** | [SciPy DE](https://docs.scipy.org/doc/scipy-1.15.2/reference/generated/scipy.optimize.differential_evolution.html) supports bounds, constraints, vectorization and custom strategies; default `15*d` population is impractical near 200D. [Nevergrad](https://github.com/facebookresearch/nevergrad) is MIT and recommends TwoPointsDE broadly while NGOpt selects from dimension/budget/workers. dfbench NGOpt is sequential and converts candidates to float32, so verify numerical and batch behavior; test a compressed vectorized population, not defaults. |
| **P2 basin hopping / local curvature** | SciPy/dfbench provide bounded basin hopping with L-BFGS-B and repeated BFGS/trust methods. EXP-040's 2/3, `-0.593` screen prevents family rejection. Test from one shared feasible archive with exact feasibility retention and compile time inside the clock. |
| **P2 TuRBO/SCBO** | [TuRBO](https://proceedings.neurips.cc/paper/2019/hash/6c990b7aca7bc7e0d4b91ac0c4ed2f54-Abstract.html) localizes BO; [SCBO](https://proceedings.mlr.press/v130/eriksson21a.html) and the [BoTorch implementation](https://botorch.org/docs/v0.17.0/tutorials/scalable_constrained_bo) use separate constraint GPs, constrained Thompson sampling, sparse coordinate perturbation and adaptive restarts. BoTorch is MIT and preinstalled. At ~200D, `2*d` initialization, GP fitting, and 2,000--5,000 acquisition candidates can consume the clock; first compare overhead and five batches on 3 topologies. |
| **P3 Powell/OMADS/ReSTIR/Optax sweep** | PDFO, PyBOBYQA, OMADS and dfbench ReSTIR are public; many require extra packages. The 34 Optax variants are cheap to screen, but most change local dynamics rather than basin coverage. Run a short CPU lifecycle matrix, then only promote methods with distinct trajectories and no lifecycle defects. |
| **P3 topology-conditioned corpus proposer** | Differometor-30k has 29,650 rows but 12,437 topology strings; 11,797 are singletons. Only 823 rows across 37 topologies are negative, with 61.85% in one topology and 95.26% in five. Exact-string lookup will rarely generalize. Train/evaluate splits must be topology-disjoint and lineage/group-aware; retrieve by component roles/graph structure and map only compatible parameters. Compare proposer+Adam with random+Adam, never inject held-out answers. |
| **P4 Urania-lite / learned generation** | [Urania's PRX paper](https://doi.org/10.1103/PhysRevX.15.021012) used pools of thousands, 1,000 parallel adapted-BFGS runs, Boltzmann donor choice, perturbation/replacement and topology simplification at ~1.5M CPU-hours; [GWDetectorZoo](https://github.com/artificial-scientist-lab/GWDetectorZoo) releases designs, not a directly portable optimizer. A small pool/refiner is plausible, but topology mutation and its numeric claims do not transfer. |
| **Defer ActFlow / learned optimizer** | [ActFlow](https://arxiv.org/abs/2606.08802) actively expands a pretrained flow's generable set using verifier uncertainty in a learned representation; its [code](https://github.com/riccardodesanti/active_diffusion_models) targets molecules/proteins. EXP-069 implemented an action-controller analogy without a validated flow, label set, or valid campaign. Require a topology-disjoint generator and at least 20 fresh action labels with minority wins before reopening. |

No public leaderboard method disclosure was available during research. Upstream
Learn2Design remained at commit `1bb7f547` (2026-08-22); public issues clarified
the pre-clock lifecycle, `problem_spec`, last-submission-only evaluation, dataset
physical bounds, and a planned September 1/2 leaderboard publication.

## Competing explanations and falsifiers

1. **Leaders discover better basins.** Falsify if restart-CMA/DE plus the same
   Adam refiner fails both known-negative positive controls and fresh topologies
   after adequate synchronized-candidate throughput.
2. **Leaders use topology-conditioned priors.** Falsify if a frozen,
   topology-disjoint role/graph retriever cannot improve time-to-target or final
   paired loss over random-init Adam across fresh topologies.
3. **Leaders refine the same basin better.** Falsify if safeguarded L-BFGS-B,
   trust-region, and Adam-to-LBFGS from identical feasible checkpoints cannot
   preserve feasibility or improve long-tail paired minima.
4. **Different topologies require a portfolio.** Falsify if broad action/family
   labels are homogeneous, or a preregistered selector cannot beat the best
   uniform arm out of sample. Five EXP-065 labels are insufficient.
5. **Our result reflects evaluator/hardware mismatch.** Rule in only if matched
   A100 package emulation changes numerical decisions, feasible archives, or
   candidate/control ranking. The aggregate email and hashes currently do not.

## GPU transfer, memory, fidelity, and cost

The official evaluator is one A100 with AMD EPYC 7302. Existing evidence is not
a cross-GPU benchmark. EXP-022 measured sequential A100 Adam around 2.69--3.00
eval/s. EXP-064 measured H100 Adam at 3.375 eval/s on another topology. EXP-069S
on A40 measured about 0.95--0.96 eval/s on topology 308 but was schedule-invalid.
These topology/workload differences prohibit speedup or ranking claims.

The H100-only profile found forward throughput 3.24/s at batch 1, 10.21/s at
batch 16 and 10.56/s at batch 32; value+gradient was 3.84/s at batch 1 and 9.37/s
at batch 8. Compile cost was 40--53 s forward and 85--104 s gradient; dense
complex128 LU consumed 83--90% of GPU-stream time. Temporary memory was 1.86 GiB
(forward b1), 29.33 GiB (b16), 56.18 GiB (b32), and 3.16/23.02 GiB for gradient
b1/b8. NVIDIA specifies [A40 48 GiB/696 GiB/s](https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/a40/NVIDIA%20A40%20Product%20Brief.pdf),
[A100 80 GB/>2 TB/s](https://www.nvidia.com/en-us/data-center/a100/), and
[H100 SXM 80 GB/3.35 TB/s](https://www.nvidia.com/en-sg/data-center/h100/).
Vendor peaks do not predict this LU-dominated JAX workload; A40 cannot fit the
observed 56.18 GiB b32 executable.

### Smallest matched calibration matrix

| Question | Matrix and gate |
|---|---|
| Numerical transfer | One exact topology, topology seed, optimizer seed, base/source/fork fingerprints on A40/A100/H100; two same-GPU repeats; batch-1 loss+aux+gradient and Adam checkpoints at equal eval counts 1, 8, 32. For each metric, accept cross-GPU discrepancy only below `max(5 * same-GPU repeat discrepancy, numeric floor)`, with initial floors scalar `atol=1e-8, rtol=1e-7`, vector/update relative L2 `1e-6`, archive loss `1e-7`; preregister the measured floors before comparing GPUs. Feasibility and selected candidate must agree exactly unless a constraint lies inside that measured tolerance band. CUDA explicitly warns floating-point reductions are non-associative, so no byte gate ([CUDA guide](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/mathematical-functions.html)). |
| Wall-clock and memory | Same topology on each GPU: synchronized forward b1/b8/b16 and gradient b1/b4/b8, two warm repeats; record compile, warm eval/s, peak memory, time-to-target. Probe b32 only on 80 GB. No algorithm is screen-eligible on a cheaper GPU until it fits and produces the same archive decisions. |
| Ranking transfer | 3 fresh topologies x 2 algorithms (incumbent and best new candidate) x 3 GPUs x one 20-min clock = 18 arm-runs. Report equal-clock and equal-eval paired deltas. Cheap-GPU screening is allowed only if all three paired signs agree and magnitudes remain decision-equivalent. |
| Evaluator fidelity | Final promotion reruns the exact package/container on A100, then a 10-topology four-hour A100 confirmation. H100 profile used Ubuntu 24/CUDA 13; evaluator documentation says Ubuntu 22/A100. H100 cannot substitute for final fidelity. |

The 2026-08-31 [RunPod secure pricing page](https://www.runpod.io/pricing)
listed A40 `$0.44/h`, A100 SXM `$1.59/h`, and H100 SXM `$3.29/h` (prices drift).
Raw four-hour GPU cost is `$1.76`, `$6.36`, `$13.16`; a two-arm paired
topology-hour is `$0.88`, `$3.18`, `$6.58`. Cost per synchronized evaluation is
`price / (3600 * matched eval/s)` and cannot be ranked until the matrix exists.
Decision cost must additionally include compile/setup, failures, storage, and
idle time. Policy: A40 only for proven ranking-preserving sequential screens;
A100 for breadth and all final emulation; H100 only when a batch method's measured
cost per useful synchronized candidate or gate beats A100 despite its premium.

## Ranked, gated Round 2 program

| Rank | Experiment, budget, controls | Promotion gate / stop rule / information gain |
|---:|---|---|
| 0 | CPU lifecycle suite, then the cross-GPU matrix above; no scientific claim. | Zero pre-clock evals; correct aux/feasible archive; deterministic seeds; exact budget stop; ranking-transfer gate. Stop an adapter on any contract defect. |
| 1 | **EXP-070 restart-CMA basin screen**: exact submission-48 control versus 25% BIPOP-CMA bounded exploration + 75% clipped-Adam refinement from the best feasible elite; 8 fresh topologies x 20 min on evaluator-like A100 after calibration; separate topology and optimizer seeds. | Promote at >=5/8 wins, mean delta <=`-0.25`, one-sided paired-bootstrap upper <0, leave-one-win-out mean <0, worst harm <=`+0.75`, lifecycle all valid. Futility stop after 4 pairs at 0 wins or any archive/accounting defect. Directly tests better basin discovery. |
| 2 | Topology-disjoint role/graph retrieval + Adam versus random+Adam; 10 fresh topologies x 20 min; positive controls kept separate. | >=7/10 wins, mean <=`-0.20`, worst harm <=`+0.75`; stop if retrieval coverage/mapping is invalid or first 5 have <=1 win. Tests learned initialization without combining a new explorer. |
| 3 | Same-prefix Adam versus safeguarded L-BFGS-B/trust refiner; 8 topologies x 40-min tails. | >=5/8 wins, mean <=`-0.15`, no feasibility loss, compile+solver overhead <15% clock; stop at 0/4. Tests local refinement. |
| 4 | SCBO constrained trust-region screen; 3 topologies x 20 min, incumbent control, then 8-topology confirmation only after pass. | Initial overhead <25%, >=2/3 wins and mean <=`-0.25`; confirmation uses EXP-070 breadth gates. Tests surrogate-guided local global search. |
| 5 | Selector/ActFlow-like controller only after >=20 valid fresh labels and >=5 wins for each minority action. | Frozen topology-disjoint selector must beat best uniform arm with bootstrap upper <0 and worst-harm gate. Otherwise stop; do not tune another threshold. |

### Recommended next single experiment

Run **EXP-070 exactly as rank 1**, after rank-0 CPU and transfer checks. It is the
smallest experiment that asks a frontier-level question while reusing a public,
license-compatible implementation and the proven Adam refiner: did Round 1 lose
because it stayed in one basin? Do not launch it from this report. Preregister the
eight topology seeds, optimizer seeds, base/source fingerprints, 25/75 clock,
batch size selected by the matched memory profile, feasible-archive behavior,
cost ceiling, and stop/promotion gates above.

## Final decision

Retain submission 48 as an organizer-reported evaluated Round 1 artifact, not as the
Round 2 default. Stop tuning reset timing. First validate the public optimizer
surface and hardware transfer, then test one restart-population explorer with the
same local refiner. Only after a whole-family win should Round 2 spend compute on
retrieval, curvature, SCBO, or learned action selection.
