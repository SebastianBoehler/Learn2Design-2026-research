# Meta-control for Learn2Design: research review, September 7, 2026

Research/design only. No implementation, GPU launch, or promotion follows from
this note. Current operational facts come from STATUS.md; source-backed findings
below are separated from our proposed application. Read with `meta_action_screen.md`
and the completed experiment reports, not the older PAPER snapshot alone.

## Main conclusion

The relevant field is **dynamic algorithm configuration** (DAC): a small outer
controller chooses how an inner optimizer spends its remaining compute. One
initial choice is algorithm selection; repeated state-dependent decisions form
a finite-horizon sequential control problem. Learned parameter updates are a
separate, more intrusive version of learning to optimize.

The immediate missing ingredient is a **useful choice**, not a bigger learner.
Across completed development topologies 377–380, full rank-4 beats both other
methods. Consequently, the empirical oracle that selects among those three
methods has zero advantage over always selecting rank-4 on these four cases.
This says nothing about unseen topologies, but it supplies no training evidence
that a selector among those methods would help.

First identify complementary interventions through matched experiments. Then
ask whether observable state predicts their four-hour benefit. The queued
fixed-LR ablation addresses the first question. It does not yet train a policy.

The native rank-4 recipe already implements a small handcrafted meta-layer:
`select_rule='extrap'` ranks chains using a clipped prediction from median
adjacent slopes of best merit against log(budget progress). Selection at50%/80%
uses it; the two demes also have different replacement policies. The source
comment calls the slope Theil-Sen, but it does not compute all pairwise slopes.
A particularly small later ablation is `select_rule='current'` versus native
`'extrap'`, preserving every other component. That directly tests the existing
forecast-based allocation mechanism before replacing it with a learned model.
Here "current" means each chain's best-so-far merit, not latest raw loss.
Extrapolation clips worsening slopes to zero and credit to one loss unit, and
leaves nonfinite/merit>=1000 scores unextrapolated. The flag preserves cadence,
deme/protection rules, replacement recipe and moment policy; changed rankings
can change replacement identities/counts. It also skips history collection,
so small overhead differences must be retained in a wall-clock comparison.

## Exact objective and the two levels of decision making

For topology z and policy pi, let q_z(T) be the best logged feasible loss by
T = 14,400 seconds. The competition minimizes E_z[q_z(T)], estimated by an
arithmetic mean on hidden topologies. Runtime costs include adaptation,
feature extraction, proposals, rejected scouts, and changed-shape compilation.

An outer controller sees a state s containing remaining time, current parameters,
feasible archive, optimizer state, chain ages and evidence of recent progress.
It chooses an action such as continue, lower LR, or replace a weak chain.
Conceptually V(s,b) = min_pi E[q_terminal | s, remaining budget b]. This is our
formalization; it is not a claim that we can estimate V reliably today.

After a finite feasible incumbent exists, reward r_k = q_k - q_(k+1) telescopes:
sum_k r_k = q_start - q_terminal. Undiscounted complete episodes therefore match
the final-best objective. Discounting, averaging intermediate loss, or rewarding
evaluation count changes that objective. Before the first feasible incumbent,
use an explicit terminal/feasibility convention rather than infinity arithmetic.

There is a second outer problem: choosing research experiments before candidate
freeze. That seeks information likely to improve the final submission. A run
with mediocre own score may be valuable because it distinguishes mechanisms.
Do not confuse that research information value with the submission's score.

## Literature that changes the design

| Primary source | Relevant result | Application and limit here |
|---|---|---|
| [DACBench, Eimer et al., IJCAI 2021](https://www.ijcai.org/proceedings/2021/0230.pdf), [official code](https://github.com/automl/DACBench) | Standardizes state, actions and interaction points for controlling algorithm hyperparameters dynamically. | Define this small contract before introducing RL. Benchmark success does not establish optical transfer. |
| [LHOPT, Almeida et al., 2021](https://arxiv.org/html/2106.00958v1) | Controls hyperparameters intermittently using unitless features and relative actions; optimizes final reward. Includes checkpoint restarts. Default training used roughly 512 GPU-days. | Reuse the architecture principle: preserve a strong inner optimizer and learn a few interventions. Its neural-network experiments are not a trained policy for our domain. |
| [Celo2, Moudgil et al., ICLR 2026](https://arxiv.org/html/2602.19142v1), [official code](https://github.com/amoudgl/celo2) | Reports meta-training a normalized learned update in 4.5 GPU-hours on small image tasks, with transfer to larger neural workloads. It deliberately leaves LR tunable; evaluations generally sweep seven LRs and use a schedule. | Cheap meta-training is now plausible; claiming all learned optimization requires huge compute is outdated. However, default matrix/1-D separation uses AdamW on 1-D parameters. Our optical vector is not a neural weight matrix. Celo2-base is the relevant learned-vector variant, still untested here. |
| [Understanding Short-Horizon Bias, Wu et al., ICLR 2018](https://arxiv.org/abs/1803.02021) | Studies how short meta-optimization horizons can favor excessively small learning rates and hurt long-term outcomes. | A short profitable intervention is a screening signal, not a four-hour action label. This mechanism is relevant by analogy, not a theorem about our simulator. |
| [Freeze-Thaw Bayesian Optimization, Swersky et al., 2014](https://arxiv.org/abs/1406.3896) | Uses partial learning curves to decide which runs to pause or resume. | Curve forecasting can inform budgets, but abrupt donor/selection events and plateau escapes make smooth extrapolation risky. Check prediction calibration on complete held-out trajectories first. |
| [Non-stochastic Best Arm Identification, Jamieson and Talwalkar, AISTATS 2016](https://proceedings.mlr.press/v51/jamieson16.html) | Successive halving allocates more resources to promising iterative runs; guarantees depend on convergence quantities and budget. | Useful screening framework; it does not make short rankings reliable at our fixed four-hour horizon. Retain full-horizon comparison for finalists. |
| [HAMLET, Schmidt et al., 2020](https://arxiv.org/abs/2001.11261) | Combines learning-curve extrapolation, computation time and exploration for finite-budget algorithm selection. | Better conceptual fit than choosing by historical average improvement alone. Its forecast model is an assumption to validate, not available evidence. |
| [Rising Bandits with Known Horizons, 2026](https://arxiv.org/html/2602.10727v1) | Explicit remaining-horizon allocation; analysis targets cumulative reward in concave rising environments. | Keep horizon awareness. Do not import its guarantee: our objective is terminal best feasible loss, and resets/branch interaction need not satisfy those assumptions. |
| [Repeated Optimizer Resampling, 2026 preprint](https://arxiv.org/html/2608.18810v1) | Repeatedly scouts optimizers from incumbent weights and distinguishes cold-start versus preserved state. | Supports separating parameter and optimizer-state interventions. Its comparison includes exhaustive-search costs; a gain against searching nine optimizers is not proof of beating one strong known optimizer within four hours. |
| [Selecting Computations, Hay et al., UAI 2012](https://arxiv.org/html/1207.5879v1) | Frames computation selection through expected decision improvement and computation cost. | The right question is which next computation changes achievable final quality enough to justify its time. Myopic gain-per-second remains a heuristic. |

Celo2 also trains against average unroll loss; a strong result on its benchmarks
does not resolve our terminal-feasible objective. Its reported 4.5 hours is
meta-training compute, not the entire research, tuning and evaluation cost. The
[official README](https://github.com/amoudgl/celo2) estimates under six hours on
one A100 and supplies pretrained base weights, making a future bounded adapter
probe plausible. It also documents choosing checkpoints on a larger validation
task; the best small-task training loss is not necessarily the best transfer.
There is no verified optical result from any of these papers.

## What our data can and cannot teach

- Four full-method wins justify considering the whole rank-4 recipe as the next
  foundation. They cannot identify which ingredient caused the difference.
- EXP-065's five topology groups and its posthoc cosine separator do not supply
  a trained-controller validation set. Many trace rows from one run remain
  correlated observations, not new independent topology groups.
- EXP-090's adaptive allocation lost both tested pairs. That rejects its exact
  rule under that experiment, not every form of adaptive compute allocation.
- EXP-082's full-horizon relay lost all three pairs. Do not resurrect it solely
  because a generic meta-learning paper makes switching sound attractive.
- A static corpus of good configurations can train proposal priors. It does not
  directly provide labels for "restart now versus continue for another hour".
- Historical traces contain outcomes under the actions actually taken. They do
  not reveal what an unchosen restart would have achieved from the same state.
  Offline bandit estimators require assumptions about action support and logging;
  they cannot manufacture a missing counterfactual. See
  [Dudik et al., ICML 2011](https://icml.cc/2011/papers/554_icmlpaper.pdf).

## Minimal causal action-label design

This is a proposed design, not a frozen allocation. First obtain evidence that
the intervention merits testing at all.

1. Freeze one prefix policy, one decision time, and two precisely defined actions.
   Example: continue the verified schedule versus one justified LR intervention.
   Do not simultaneously change chain count, donor distribution and reset type.
2. Save the complete shared fork: x, m, v, step counters, all chain slots/ages,
   feasible incumbent, PRNG state, topology/base hash, source and clock state.
3. Run both actions from independent copies of that fork. Keep the original
   deadline: prefix duration plus tail duration equals four hours. Never grant
   each tail another four hours or restart the LR schedule accidentally.
4. Persist an unchanged continuation branch. Compare it with any available
   original continuation to quantify replay/instrumentation drift. Historical
   execution variation means seed equality alone is not exact counterfactuality.
5. Use features available before the decision and score final inherited-plus-tail
   feasible archives. Both actions pay their own feature/action/evaluation costs.
6. Label paired terminal delta, not just winner. A selector that wins many tiny
   gains but causes one large regression can worsen the arithmetic-mean score.
7. Group splits by canonical topology/base identity; hold all forks, seeds and
   configurations of that topology in one partition. Freeze thresholds and
   preprocessing using training groups only. Confirm on untouched topologies.

A single decision gives a tractable contextual selection problem. A sequence of
choices changes which states are visited; labels from one prefix do not establish
a multi-decision policy. That requires sequential evaluation and additional data.

## Controller shape worth considering after useful labels exist

Prefer one action boundary over an unrestricted action grammar. Candidate input
features should be inexpensive and normalized: remaining budget fraction, age
since replacement, recent feasible-improvement rate, fraction of feasible
candidates, update/gradient alignment, and normalized population diversity.
Choose a small subset prospectively; listing features is not permission to fit
all of them on a handful of topologies.

Raw loss can have meaning here because the official mean preserves comparable
loss magnitudes, but a policy can overfit recognizable topology difficulty.
Use raw-loss features only with a specific hypothesis and grouped validation;
do not discard magnitude from the evaluation objective merely to normalize inputs.

Near-term model capacity: a fixed schedule, or at most a one-feature threshold
with predeclared candidate thresholds if enough complementary labels exist.
The baseline is the best fixed policy selected on training data. Compare against
both constant actions, and report the oracle gap as diagnostic headroom.
Zero oracle gap means no selector has anything to exploit on that sample.

Dynamic chain count adds a systems problem: measured throughput G(n) need not
scale with n, and each chain receives approximately G(n)/n updates per second.
Changing n can trigger shape compilation or change the schedule's accounting.
A replacement rule within a fixed, warmed-up population is a smaller first
intervention. Matrix-aware update rules must not mistake an array of independent
chains for one matrix of model parameters; applying a vector update with vmap
preserves independence, while cross-chain orthogonalization is a new mechanism. Reducing n later is sensible only if extra per-chain refinement
and saved overhead compensate for discarded basin opportunities.

## Deadline recommendation

Keep EXP-096 and existing reservations unchanged. Use its full endpoints to
separate "decay contributes inside rank-4" from "decay transfers to our control".
These are different experiments; one does not imply the other.

If decay consistently helps, a transplanted fixed schedule is a lower-complexity
next candidate than learning a scheduler. If effects reverse across topology,
that motivates action-label work, but two labels cannot support a selector.
If decay is unimportant, inspect a single replacement/donor intervention while
retaining the successful other components; do not enlarge the meta-controller.

Before the September 9 freeze, favor a verified primitive plus one understood
change. Keep the five untouched four-hour candidate/reference pairs protected.
A neural controller or learned update can be a later research branch with
physics-specific meta-training and genuine grouped confirmation; neither is a
shortcut around that evidence requirement.

## Concrete zero-GPU dataset prepared from current telemetry

`2026-09-07-meta-continuation-data.json` contains 15 rows from the five completed
rank-4 arms on topologies 377–381: one row at 1h, 2h and 3h per topology.
Each source binds raw-file SHA256, campaign source, base hash and existing
validation-file SHA256. Recomputed four-hour endpoints equal those validations.
Extractor: `run_data/research_20260907/meta_continuation.py` (byte-identical rerun).
This is local derived-data verification, not a new remote scientific validation.

Action = `continue_native_rank4_policy`: continue the actual unchanged policy,
including its scheduled selection, decay and state-triggered kicks. This is not
"do nothing to the optimizer". Features are remaining fraction, current feasible
incumbent, improvement over the preceding 900 seconds, physical-feasibility
fraction in that window, and evaluations per second in that window. Targets are
q(4h) and q(cutoff)-q(4h). Every feature filters seconds <= cutoff; every target
filters seconds <=14,400. Source/seed/base identifiers are grouping/provenance,
never model features. No model was fitted and no train/test split was consumed.

The valid next learning task is **continuation-value prediction under this fixed
policy**. A small predictor can later be assessed against constant/no-future-gain
and simple curve baselines using topology-held-out errors. It cannot decide that
an unobserved restart is better; that needs paired action data. Existing traces
can provide this forecasting dataset now without buying additional GPU labels.

At the two-hour cutoff, the retained rows already illustrate a trap:

| Topology | Improvement in previous 15min | Further improvement by 4h |
|---|---:|---:|
| 377 | 0.004651 | 0.029995 |
| 378 | 0.000000 | 0.025371 |
| 379 | 0.072324 | 0.014166 |
| 380 | 0.031121 | 0.097342 |
| 381 | 0.106330 | 0.137766 |

A plateau did not imply zero continuation value (378); greater recent slope did
not imply greater remaining gain (379 versus 380). These are observed examples,
not a calibrated prediction rule. Fifteen rows still mean only five independent
topology groups. Pooling other methods as if they had the same continuation law
would add an untested modeling assumption.

## State and clock audit relevant to any future meta-layer

Source inspected: `run_data/exp092/reference/rank4_compatible.py` and
`lab/public_reference/worker.py`. These observations do not change running jobs.

- Actual native betas are **(0.9, 0.99)**, not Adam's common (0.9, 0.999).
  Selection zeros all first/second moments by default; donor kicks zero replaced
  slots. Both retain the global step for bias correction. That is a distinct
  intervention from resetting the full optimizer state and its counter.
- With those actual betas and a large retained global step, the ratio of the
  bias-correction factors after k new updates to a freshly reset counter is
  approximately (1-0.9^k)/sqrt(1-0.99^k), ignoring epsilon. It equals1 at k=1,
  about2.106 at k=10, and approaches1 later. Amplification develops over several
  updates; its first-update limit is one. Different betas are another separate
  variable when comparing our control with the public method.
- LR is scheduled in global wall-clock progress, while selection/kicks and
  moments have their own histories. A fork must preserve both elapsed budget and
  chain age; replacing a chain does not automatically restart its LR schedule.
- Native phase logs round progress to two decimal places. At four hours this is
  a 144-second bin (roughly +/-72 seconds). They do not provide exact event times
  for causal attribution. Raw per-evaluation clocks are much more precise.
- Current worker snapshots retain loss/feasibility traces, not x/m/v/PRNG forks;
  it does not enable the native checkpoint facility. Repeated-resampling or
  freeze/thaw execution cannot be reconstructed from those trace snapshots.
- Native checkpoint save/restore omits some state, including `_chain_hist` and
  per-deme stagnation history. Before using it for causal forks, establish a full
  continuation-equivalence contract rather than assuming "checkpoint" means
  exact optimizer state.
- Native `optimize()` resets many fields, but fields initialized in `__init__`
  such as `_deme1`, `_gb_prev_d`, `_last_improve_prog_d`, and the second-deme
  schedule index are not all reset there. Local workers construct fresh instances
  per arm, so this observation does not invalidate their results. A packaged
  candidate must test the evaluator's actual instance lifecycle across topologies.

## Practical priority versus remaining research time

A general learned optimizer is not categorically infeasible: Celo2 is evidence
against that claim. What is not currently demonstrated is a suitable physical
meta-training distribution, low-cost stable transfer, or selection benefit from
our tiny action dataset. The cost of integration and confirmation matters more
than the number of neural-network parameters.

A defensible fast path has three products: (1) extract continuation labels now,
(2) complete the already queued full-horizon causal LR comparisons, and
(3) choose one small intervention only if those results or source diagnostics
support it. A one-step supervised selector can be inexpensive once complementary
paired labels exist; the bottleneck is the labels and their horizon validity.
The proposed older 28-group, 14-GPU-hour action screen remains a possible way to
collect short-horizon labels, but cannot by itself settle four-hour decisions.
It competes with direct endpoint ablations and must leave confirmation intact.

## Broader recent MetaBBO check

[MetaBox-v2, NeurIPS 2025](https://arxiv.org/html/2505.17745v2) and its
[official implementation](https://github.com/MetaEvo/MetaBox) provide a more
relevant benchmark map than neural-training optimizers alone. The study reports
substantial cross-domain variation: strong in-distribution learned methods can
lose out of distribution; no tested approach dominates all efficiency and
robustness measures. RLDAS is efficient in its comparison but its architecture
limits cross-dimensional transfer. Our implication: benchmark a controller on
held-out topology groups and parameter dimensions, not just nearby trajectories.
Importing the whole platform is unnecessary for a two-action experiment.

[B2Opt, AAAI 2025](https://ojs.aaai.org/index.php/AAAI/article/download/34036/36191)
learns population operators on inexpensive surrogate tasks to reduce expensive
real-objective queries. This is a plausible longer-term way around costly
physical meta-training. The unresolved prerequisite is a surrogate that preserves
which action/basin pays off after refinement; a pointwise loss predictor alone
does not demonstrate that property. It is a research option, not an established
shortcut from the existing donor corpus to a successful four-hour controller.

[When does learning pay off?, June 2026 revision](https://arxiv.org/abs/2604.01886)
reports a DRL controller trained on small scheduling problems transferring to
larger unseen ones and outperforming static tuning there. This supports testing
small-to-large meta-training rather than dismissing it. Scheduling-domain gains
do not certify the same invariants or transfer in optical optimization.
