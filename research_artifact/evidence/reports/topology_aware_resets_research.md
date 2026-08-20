# Topology-aware resets: benchmark semantics and research basis

Date: 2026-08-20  
Scope: primary-source review plus direct inspection of the released HDF5 corpus.  
Decision status: research direction only; this note does not authorize a submission change.

## Executive answer

Topology awareness and resets are conceptually complementary:

- a topology-conditioned model can choose a better initial point or a small
  initial portfolio for the fixed graph;
- an online controller can later decide whether the observed trajectory should
  continue, reset only optimizer state, or return to the best feasible archive
  and reset state.

This is now explicitly permitted by the competition interface. With `dfbench`
0.3.3, the documented `Objective.problem_spec` exposes the compact UIFO topology,
and the organizers explicitly allow documented public context to initialize
candidates or models before `objective.start_logging()` ([submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md#time-budget),
[organizer resolution of issue 5](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/5#issuecomment-5345720750)).

The evidence does **not** yet justify replacing the fixed reset policy with a
learned selector. In EXP-055, archive reanchoring beat continuation on 5/6 fresh
common-state forks, while the frozen one-feature descent-alignment selector was
correct on only 3/6 and underperformed always-archive ([local primary result](../../../.weco/overnight_a100/exp055_selector_fork/results/gate_report.json),
[evidence synthesis](../../logic/review_synthesis.md#new-quantitative-synthesis)).

## What zero, the human reference, and the ten topologies mean

For one hidden topology, the score is the minimum **physically feasible** loss
logged during four hours. The leaderboard score is the arithmetic mean of ten
such topology scores ([official scoring rule](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)).

Zero is not a human optimizer run, nor a mean measured over ten human-designed
topologies. The sensitivity loss is a log-scale comparison between the
candidate's broadband strain-sensitivity curve and the parameter-optimized LIGO
Voyager reference curve. Roughly, `0` means reference-level sensitivity,
negative means better, and positive means worse ([dfbench FAQ](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/FAQ.md#what-objective-function-is-optimized-for-uifo),
[loss construction](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/Problems.md#how-the-loss-works)).
The underlying physics paper likewise describes its comparison baseline as a
Voyager topology whose continuous parameters were extensively optimized; a new
UIFO solution surpassing it therefore needs a superior topology as well as good
parameters in that paper's topology-discovery setting ([Krenn, Drori, and
Adhikari, 2025](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.15.021012)).

The official `AdamGD` number, `1.1 +/- 0.3`, is a separate algorithmic baseline,
not the definition of zero ([official baseline table](https://github.com/artificial-scientist-lab/Learn2Design-2026#baselines)).
The accepted proposal says baseline optimizers were to be run for ten four-hour
trials across development topologies ([competition proposal](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/Learn2Design_details.pdf)).

The public and final evaluations each use ten held-out hidden topologies. The
published rules do not specify that these are an IID uniform sample from either
the released dataset rows or the full combinatorial topology space; they only
state that the evaluation uses ten new hidden topologies and that the final set
is private ([official scoring rule](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)).
Consequently, neither the corpus row distribution nor ten hand-selected public
rows estimates the official topology distribution.

## What the negative tail in the public corpus actually says

The released file contains 29,650 **optimized setups**. Each row stores one
topology string, one bounded parameter vector, and its saved loss; it is not a
table of IID random topologies and it is not a table of four-hour benchmark
runs ([dataset guide](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/dataset/README.md)).

Direct inspection of [`dataset.h5`](../../../dataset/dataset.h5) at SHA-256
`149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7`
gives:

| Quantity | Count | Fraction |
| --- | ---: | ---: |
| Saved designs with `loss < 0` | 823 / 29,650 | 2.7757% |
| Distinct topology strings with any saved negative design | 37 / 12,437 | 0.2975% |
| Negative rows belonging to the two most repeated negative topologies | 762 / 823 | 92.5881% |

These counts are reproducible from the primary corpus with:

```python
import h5py
import numpy as np

with h5py.File("dataset/dataset.h5") as h5:
    loss = np.asarray(h5["entries"]["loss"], dtype=float)
    topology = np.asarray(h5["entries"]["topology_string"]).astype("U")
    print((loss < 0).sum(), len(loss))
    print(len(np.unique(topology[loss < 0])), len(np.unique(topology)))
```

Therefore, `2.78%` is not “the chance that a random hidden topology permits a
negative score.” It is the fraction of saved rows below zero in a curated,
highly non-uniform archive. The data prove that some public UIFO topologies have
saved parameterizations below the Voyager reference. Because the HDF5 schema
does not store an `is_feasible` field, this count alone does not establish that
all 823 rows are valid competition scores; nor does it identify the lower bound
of a new hidden topology or the probability of a negative competition run
([dataset schema](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/dataset/README.md#hdf5-layout)).

Selecting ten already-negative corpus rows would produce a negative row mean by
construction, but it would answer a different, selection-biased question. Under
the competition score

\[
S = \frac{1}{10}\sum_{i=1}^{10}s_i,
\]

not every `s_i` must be negative for `S < 0`; the negative topology results only
need to outweigh the positive ones ([official aggregation equation](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md#per-month-score)).

“Hard topology” must also be defined relative to a frozen algorithm, seed, and
clock. A loss of 4 can mean a difficult topology, a poor basin, or an algorithm
failure; corpus loss alone cannot separate these. The local paired evidence is
suggestive but not universal: in EXP-051 the reset candidate won 5/6 cases where
paired Adam remained above 2, with a mean paired change of `-1.694960`. It won
only 1/4 cases below 2, where the mean paired change was `+0.253132` ([local
pair table](../tables/exp051_topology_pairs.csv), [local evidence
synthesis](../../logic/review_synthesis.md#new-quantitative-synthesis)). This is
a descriptive, post-hoc split, not a deployable hardness classifier.

The current normalized campaign catalog contains 315 persisted best-feasible
rows. None is negative; the minimum is `0.344858` ([run catalog](../tables/run_catalog.csv)).
The topology strings generated by public seeds 137--161 also have no exact match
among the 12,437 corpus topology strings. Exact-key lookup is therefore
insufficient for the topologies used in the latest local experiments; useful
transfer needs a structural similarity model and parameter-role alignment.

## What the optimization literature supports

### 1. Per-instance selection

SATzilla formalizes the relevant pattern: measure instance features, predict
which solver will perform best, and choose on a per-instance basis rather than
expecting one solver to dominate every instance ([Xu et al., 2008](https://new.aaai.org/Papers/JAIR/Vol32/JAIR-3214.pdf)).
For Learn2Design, the instance is the fixed optical topology `G`, and the actions
could be initialization choice, optimizer configuration, or reset action.

### 2. Instance-conditioned warm starts

Learning to warm-start fixed-point solvers maps problem parameters to an initial
state and trains that prediction through downstream solver iterations. The work
also emphasizes that equal-distance initializations can have very different
downstream convergence and provides unseen-instance generalization results for
the convex fixed-point setting ([Sambharya et al., 2024](https://jmlr.org/papers/volume25/23-1174/23-1174.pdf)).
This supports training for **post-Adam loss after a budget**, rather than merely
regressing to a saved parameter vector.

Graph-conditioned initialization has also been demonstrated directly in a graph
optimization setting: a GNN generated warm starts for QAOA and generalized
across graph instances and larger graph sizes ([Jain et al., 2022](https://quantum-journal.org/papers/q-2022-11-17-861/)).
That is an architectural precedent, not evidence that the same model will work
for UIFO physics.

### 3. Learned update rules

Learned optimizers cast the update rule itself as a learning problem and report
transfer to held-out tasks with similar structure ([Andrychowicz et al.,
2016](https://papers.neurips.cc/paper/6461-learning-to-learn-by-gradient-descent-by-gradient-descent.pdf)).
This supports the competition's meta-learning interpretation, but its key
qualification is “similar structure”: topology-disjoint validation is essential.

### 4. Conditional restarts

Adaptive restart research resets momentum when cheap online signals indicate
that momentum is counterproductive. O'Donoghue and Candes test a function
trigger, `f(x_k) > f(x_{k-1})`, and a gradient/motion trigger,
`grad f(y_{k-1})^T (x_k - x_{k-1}) > 0` ([primary paper](https://candes.su.domains/publications/downloads/adap_restart_paper.pdf)).
This is a principled precedent for online state-dependent reset timing.
However, its analysis concerns accelerated methods on smooth convex or locally
quadratic problems. It does not prove that a full Adam reset plus archive
reanchor is optimal on constrained, nonconvex UIFO landscapes.

## Recommended combined policy and experiment

A clean combined model is:

\[
e_G = \mathrm{GNN}_{\phi}(G),\qquad
x_0 \sim q_{\phi}(x\mid e_G),\qquad
a_k = \pi_{\psi}(e_G,z_k),
\]

where `e_G` is a topology embedding, `q` proposes one or several initial points,
and `z_k` contains only information available at the decision time: scored-clock
fraction, best feasible loss, recent improvement slope, feasibility rate,
archive gap, update norm, gradient norm, and alignment. The action set should
remain small: continue; reset Adam at the current point; or reanchor to the best
feasible archive and reset Adam.

The next valid comparison is topology-disjoint and factorial:

| Initialization | Reset controller |
| --- | --- |
| current random/base initialization | no reset; frozen 20%/60% reset |
| topology-conditioned warm start | no reset; frozen 20%/60% reset |
| topology-conditioned warm start | learned conditional reset |

Use identical hidden-from-training topologies, optimizer seeds, bases where
applicable, and clocks. Oversample known hard cases only for mechanism discovery;
report the promotion gate on an untouched topology sample. Train the warm-start
model against downstream budgeted optimizer loss, preserve several modes or
multiple starts when the parameter target is multimodal, and require the
conditional controller to beat the simpler always-archive/fixed-reset policy,
not merely continuation.

The immediate practical order is therefore:

1. update and pin `dfbench>=0.3.3` so `problem_spec` is public and legal;
2. build topology-disjoint train/validation/test splits from the public corpus;
3. test a topology-conditioned **initial portfolio** with the existing reset
   policy held fixed;
4. only then fit a multi-feature reset selector from prospective common-state
   fork labels;
5. leave the current submitted policy unchanged until that selector clears a
   fresh paired, long-horizon gate.
