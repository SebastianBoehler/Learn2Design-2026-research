# NAAdam baseline history and reproduction gate

Date: 2026-09-02  
Scope: primary-source repository, organizer, participant-source, and frozen local
evidence only; no provider or submission action

## Bottom line

The public NAAdam implementation was available before our campaign, but the
stronger `0.590 +/- 0.057` organizer result was not the public baseline signal we
used at the start. At competition opening, the official repository table ranked
plain `AdamGD` first at `1.1 +/- 0.3` and `NAAdamGD` second at `1.2 +/- 0.4`.
Selecting Adam as the first comparator was therefore consistent with the published
table. The process failure was narrower: we did not reproduce every runnable
official baseline before developing many Adam/reset variants.

The later Round-1 graphic proves that our submitted `0.885837` mean was worse than
the organizer's displayed `NAAdamGD` mean on the same ten hidden UIFOs. It does
not publish the source fingerprint, invocation, initialization, seeds, ten raw
rows, or evaluator/runtime identity behind `0.590`. EXP-076R reproduced selected
public-recipe mechanics for 270 seconds; it was deliberately not an exact
reproduction of that organizer point.

## Claim ledger

| Claim | Classification | Primary evidence |
|---|---|---|
| `na_adam_gd.py` was public before competition start | **Proven** | Added 2026-07-04 in upstream commit [`6bab0ba`](https://github.com/artificial-scientist-lab/Learn2Design-2026/commit/6bab0ba582af486004b57ca363e4eda562475ca4); competition start is 2026-07-09 in the official timeline. |
| The runnable UIFO NAAdam recipe predated competition start | **Proven** | Exact path added 2026-07-08 in [`f2c791d`](https://github.com/artificial-scientist-lab/Learn2Design-2026/commit/f2c791d5a1741b0db9127c96ba86b809e178f564). |
| It predated our first campaign and submission 48 | **Proven** | Local EXP-000/001 record begins 2026-08-11 in [`2026-08-11-weco-validation.md`](../../../.weco/overnight_a100/journal/2026-08-11-weco-validation.md); submission 48 identity was recorded 2026-08-18 in the [manifest](../../../submissions/current/manifest.json). |
| NAAdam was the stronger public baseline when our campaign began | **Disproven** | The official table in `f2c791d` ranked Adam `1.1 +/- 0.3` and NAAdam `1.2 +/- 0.4`; the local 2026-08-13 synthesis explicitly selected Adam from that table ([source](../../../.weco/overnight_a100/journal/2026-08-13-evidence-synthesis.md)). |
| The Round-1 organizer point is `NAAdamGD 0.590 +/- 0.057` | **Proven** | The organizer's [Round-1 post and graphic](https://www.linkedin.com/feed/update/urn:li:activity:7500275218477830146/) say the image contains all teams that beat the strongest baseline and label the point on the same ten hidden UIFOs. |
| The public UIFO script produced the `0.590` point | **Unknown** | Neither the post nor official repository supplies a source/ZIP hash, invocation record, raw rows, or run manifest for the plotted baseline. |
| EXP-076R reproduced the `0.590` baseline | **Disproven** | Its runner records `organizer_0590_reproduction_claimed: false`; its [terminal report](exp076r_terminal_result_2026-09-01.md) states the same boundary. |

## What the public recipe actually fixes

The current source byte pinned by EXP-076R is the public
[`NAAdamGD`](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/f2c791d5a1741b0db9127c96ba86b809e178f564/learn2design/example_algorithms/na_adam_gd.py):
clipped Adam, learning rate `0.1`, update-space Gaussian noise starting at `0.3`,
exponential annealing, a `0.25` relative noise cap after iteration 500, and no
archive reset or population.

The public
[`uifo_na_adam_gd.py`](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/f2c791d5a1741b0db9127c96ba86b809e178f564/learn2design/scripts/uifo_na_adam_gd.py)
adds topology seed `42`, optimizer/random seed `42`, a four-hour Objective, and
`noise_anneal_budget_fraction=0.5`. Its only later change was `print_every=1` to
`5` in [`e5c43d5`](https://github.com/artificial-scientist-lab/Learn2Design-2026/commit/e5c43d547627740b80ae85064ca0d70faa165490).

These facts prove one public example invocation. They do **not** prove:

- that the repository table's `1.2 +/- 0.4` used this exact invocation;
- that the later `0.590 +/- 0.057` used it;
- the topology seeds, optimizer seeds, initialization states, sample count behind
  the older repository table, or the ten individual Round-1 baseline rows;
- the exact Round-1 baseline duration. Four hours is consistent with both the
  public recipe and official scoring contract, but the organizer post does not
  separately bind that duration to its baseline row.

## EXP-076R fidelity audit

| Dimension | Public script | EXP-076R | Match? |
|---|---|---|---|
| NAAdam class byte | upstream `f2c791d` byte | SHA-256 `4e999e7a...2599` | **Yes** |
| Main hyperparameters | lr `0.1`, exponential noise, half-budget anneal | same explicit invocation | **Yes** |
| Scored duration | `14,400 s` | `270 s` | **No** |
| Topologies | script seed `42`; organizer ten hidden unknown | public seeds 328 and 329 | **No** |
| Optimizer seed | script seed `42`; organizer unknown | 76101 and 76102 | **No** |
| Initialization path | class generates its own start when `init_params=None` | externally materialized, hashed common fork passed as `init_params` | **No, by design** |
| Host | organizer exact run record unavailable | H100/CUDA/OS matched; CPU model/count and RAM differed from advertised host | **Not exact** |
| Aggregation | ten-topology arithmetic mean | two primary states plus one exact repeat | **No** |

The exact invocation is visible in
[`authority.py`](../../../lab/experiments/exp076/authority.py) and the call path in
[`runner.py`](../../../lab/experiments/exp076/runner.py). All nine raw rows are
source/runtime/evaluator/fork bound, so EXP-076R is strong evidence for its
short matched question. It cannot answer whether full-clock public NAAdam reaches
the organizer's ballpark. At 270 seconds, the official arm performed only
`1,017--1,085` evaluations per primary state; the public four-hour path has more
than 53 times the wall-clock depth.

**Plausible, not proven:** late full-clock refinement, a different topology set,
different starts, and runtime effects could explain why EXP-076R's losses were
far above `0.590`. The exact-repeat reversal also proves that one 270-second row
is an unstable estimator. No available provenance isolates one cause.

## Saved meta-learning direction

The 2026-09-01 research note is already committed in:

- [`problem.md`](../../logic/problem.md): formalizes the nested objective
  `s(pi,G)` inside one topology and generalization of one policy across unseen
  topologies;
- [`related_work.md`](../../logic/related_work.md#r11--learning-to-optimize-over-a-problem-distribution):
  connects learning-to-optimize, learned population updates, learned multiple
  starts, per-instance selection, coordinated multistart, and MetaBBO evaluation;
- [`next_research_steps.md`](../../logic/next_research_steps.md): freezes the
  conceptual order—measurement, causal role ablations, a heterogeneous portfolio,
  then topology-grouped learned allocation;
- [`meta-search.js`](../../../docs/concept-lab/chapters/meta-search.js): explains
  the same framing visually. These files entered Git in commit
  [`b070f8d`](https://github.com/SebastianBoehler/Learn2Design-2026-research/commit/b070f8db4aee4f699a720e03e3cd686c04331fb8).

Round-One evidence fits this direction, but does not yet train a meta-optimizer:

1. topology is the outer train/test unit, not optimizer-seed replicates;
2. the public strong systems suggest candidate **roles**—dataset-conditioned
   starts, stable Adam exploitation, diverse basin search, stagnation-triggered
   restart, and survivor allocation;
3. EXP-075/076R show that homogeneous parallelism and fixed resets are not robust;
4. first build and validate a fixed, independently implemented portfolio; only
   after topology-disjoint role-outcome labels exist should a learned allocator
   choose starts, roles, or budget shares.

The target is low expected best-feasible loss across unseen topology landscapes,
not a guarantee of finding every landscape's true global minimum.

## Public participant source: exact boundary

The locally documented second public implementation is **rank 14**, not rank 13.
Rank 13 in the organizer graphic is `exirifard`; no primary-source repository has
been bound locally to that handle. Relabeling the rank-14 repository as rank 13
would be unsupported.

### Rank 4 association

The public Bohan Lyu fork contains
[`parallel_adam_submission.py` at commit `851dfd0`](https://github.com/Imbernoulli/Learn2Design-2026/blob/851dfd03c41b3853b5095031c106116bc9793b41/submission/parallel_adam_submission.py),
dated 2026-08-22 and SHA-256
`0e4c2eb39e60c3e1082b68064469c1b9af8527616f6fbe7048ede7c7dc94fc56`.
Its baked configuration includes 16 chains, learning rate `0.2`, 96 transplants,
a 1,024-candidate screen, diversity selection, half-population demes, kicks
through 60% of the budget, and selection at 50% and 80%.

**Proven:** those bytes and pre-deadline commit history are public.  
**Plausible:** the distinctive handle, commit messages, evaluation-count regime,
and timing associate them with rank 4.  
**Unknown:** no organizer ZIP hash binds those bytes to the scored submission.
The fork's root [MIT file](https://github.com/Imbernoulli/Learn2Design-2026/blob/851dfd03c41b3853b5095031c106116bc9793b41/LICENSE)
retains only the Artificial Scientist Lab notice; it does not separately state
copyright or licensing for participant additions.

### Rank 14 association

The YesterdaysLemon repository's pre-upload candidate at
[`cde6cd6`](https://github.com/YesterdaysLemon/learn2design/blob/cde6cd6f1ee3276ea8d297d7f0344e20e6473a31/submission/submission.py)
is an eight-member `BatchedRestartAdam` with geometrically spaced learning rates
`0.03--0.15`, patience 600, and member-local moment resets. Its SHA-256 is
`45f18e17f3e9e0855629079c311a4c01318a3d2e6700db4719e2a54d61ffea76`.
The repository owner later recorded a 2026-08-24 Round-1 upload in
[`70a8e2f`](https://github.com/YesterdaysLemon/learn2design/commit/70a8e2f34ec524077aa94cfd1a57591ae2ac41e4),
but that same later commit also changed `submission.py`.

**Proven:** the pre-upload implementation and owner's upload statement exist;
the repository has a YesterdaysLemon [MIT license](https://github.com/YesterdaysLemon/learn2design/blob/cde6cd6f1ee3276ea8d297d7f0344e20e6473a31/LICENSE).  
**Plausible:** the handle and implementation fingerprint associate it with the
rank-14 `alirezaafshan` row.  
**Unknown:** the uploaded ZIP bytes and their equality to any Git revision.

The safe use is hypothesis extraction plus independent implementation and
attribution. The official [submission rules](../../../docs/submission.md) forbid
submitting work that is not one's own without attribution; an open repository or
license is not an organizer ruling on competition originality.

## Apples-to-apples gate before new method development

No short screen may be compared numerically with `0.590`. Freeze a distinct
baseline-reproduction campaign first:

1. **Identity:** pin the exact official NAAdam class and public four-hour
   invocation, evaluator packages/sources, H100 image, runtime, and every seed;
   persist raw rows and source/runtime/evaluator/base/start/RNG fingerprints.
2. **Aggregation:** predeclare ten untouched public topology seeds and compute the
   arithmetic mean and SEM exactly as official scoring does. The resulting mean
   is a public-topology proxy, not the hidden Round-1 score.
3. **Clock:** run `14,400` scored seconds per topology. Treat compilation exactly
   as the current rules specify. Do not extrapolate 270-second losses.
4. **Variability:** exact-repeat at least two predeclared topology/start states.
   Report within-state spread separately; do not count repeats as new topologies.
5. **Comparator:** on the identical ten topologies, runtime, starts, and order,
   run the exact submission-48 control. Counterbalance arm order and keep the
   topology as the statistical unit.
6. **Gate:** call the public recipe reproduced only if all rows are valid and
   exact-hash complete. Call `<=0.60` reached only if its ten-topology mean is at
   most `0.60`; call a new method competitive only if it beats this reproduced
   recipe on paired mean, wins a majority of topologies, has bounded worst harm,
   and does not contradict the exact repeats.

This is a full-clock campaign of at least 20 four-hour topology runs plus repeats,
so it requires a separate costed preregistration and explicit launch approval.
Until it exists, `0.590` is a valid strategic target and proof that our Round-1
submission was behind the organizer baseline—not a locally reproduced reference
curve.
