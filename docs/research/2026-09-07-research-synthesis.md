# Research synthesis: search, learning and the four-hour deadline

Research block: September 7, 2026, starting 20:25:28 CEST. Research and local
analysis only; no new Objective evaluations or GPU launches. This document
combines primary literature, source inspection and already validated traces.
It does not establish a new leaderboard result or promote a submission.

## What changed in our understanding

The useful architecture is a **good proposal prior, several local searches,
selective replacement, and enough late refinement**. Full rank-4 is our strongest
measured development foundation. Its wins do not identify one responsible
ingredient, and our earlier branching experiments did not reproduce that whole
architecture.

The user's capture-the-flag intuition has a precise name: **target hitting time**
or **first-passage time**. Choosing actions to improve that time is a budgeted
search/control problem. The destination is an unknown set of sufficiently good,
physically feasible designs, rather than a known coordinate in parameter space.

The meta-learning layer should estimate **which action improves the final result
given the time left**. It needs useful alternative actions and evidence of their
different outcomes. A neural network alone cannot supply missing counterfactuals.

## The mechanism gap is larger than parallelism

| Ingredient | Our measured control | Effective full rank-4 recipe |
| --- | --- | --- |
| Starting points | One seeded random start | Donor-based screen of 1,024 candidates; select 16 |
| Local search | One chain | Two groups of eight chains |
| Adam second-moment memory | beta2 = 0.999 | beta2 = 0.99 |
| Learning rate | Fixed 0.2 | Wall-clock schedule from 0.2 to 0.02 |
| Global moves | Restore own archive at 20%/60% | Elite selection at 50%/80%, plus donor injections |
| State after moves | Reset moments and counter | Reset moments; retain global counter |

The native donor builder logs up to 96 donors but truncates to 16 before its
jittered screen. Optional L-BFGS and other dormant code are off. The comparison
is against an inspected public recipe, not proof of the exact hidden submission
that earned rank four. Source details are in the [SOTA audit](2026-09-07-sota-optimization.md).

Our EXP088/089 branching diagnostics had one win and one loss, with reduced
per-chain update throughput. EXP091 compared local branches with wider random
starts on one topology and favored local branches. EXP090 rejected one specific
adaptive replacement rule. These experiments do not isolate the effect of
removing parallelism from the full donor-based rank-4 method. They therefore
cannot establish that rank-4's parallelism contributes nothing.

Conversely, more chains are not automatically better. All chains share one GPU;
the marginal basin opportunity must justify the refinement time displaced from
the existing population. A100 development throughput also need not select the
same optimal width as the official H100 environment.

A concrete topology380 window (105–120 scored minutes) contains approximately
2.75 control evaluations/second versus 5.91 rank-4 evaluations/second. Dividing
the latter across 16 positions gives about 0.37 updates/second per position:
roughly 7.5 times fewer local updates than the control per unit time. More total
evaluations and less depth per search happen together. This is a local throughput
observation, not an isolated estimate of parallelism's score effect.

## The mathematical connection

Let q(T) be the best accepted feasible loss by the four-hour deadline, with
q(T)=+infinity when no feasible candidate was found. For a
chosen target tau, define T_tau as the first evaluation time with feasible loss
at most tau. Then

`P(q(T) <= tau) = P(T_tau <= T)`.

This connects final quality to target attainment without replacing the official
objective with one arbitrarily chosen threshold. Zero is not a proven optimum;
negative sensitivity-derived losses are possible. For feasible runs, the score
uses final q(T), averaged across hidden topologies, not mean intermediate loss
or distance moved.
The official no-feasible case substitutes the organizers' baseline; the identity
above concerns the attained-incumbent process before that substitution. All rows
in the measured table have feasible results.

An optimizer can jump across parameter space cheaply. Evaluating whether the
destination is useful costs time. Thus Dijkstra or A* over a geometric grid
does not solve the expensive unknown landscape. A useful conceptual edge is
instead “continue this search for a minute” or “replace this slot and refine it.”
Its cost is measured seconds and its outcome is uncertain.

This also resembles **extreme bandits**, where the objective is the best single
outcome, rather than the average reward. The best choice can depend on both the
current incumbent and remaining horizon. Our evolving, interacting chains do
not meet a simple independent-arm model, so this is a modeling connection, not
an imported guarantee.
[Nishihara et al., AISTATS 2016](https://proceedings.mlr.press/v51/nishihara16.html).

The geometry/control note develops the finite-horizon formulation, restart
assumptions, sigmoid saturation and physical symmetries:
[search geometry](2026-09-07-search-geometry.md).
The [target-to-value supplement](2026-09-07-target-value.md) shows how target
attainment probabilities combine into expected final improvement, and checks
two simple continuation forecasts against the retained traces.

## Existing measurements make the horizon issue concrete

First feasible crossing times, minutes after logging begins. Thresholds were
chosen post hoc for explanation; these are not new selection gates.

| Topology | Control reaches 0.5 | Rank-4 reaches 0.5 | Rank-4 reaches 0.2 |
| --- | ---: | ---: | ---: |
| 377 | 26.3 | 27.7 | 143.8 |
| 378 | 40.8 | 22.9 | Not within 240 min |
| 379 | Not within 240 min | 105.8 | Not within 240 min |
| 380 | Not within 240 min | 43.1 | 220.7 |

The control briefly reaches the easier flag sooner on 377; rank-4 eventually
reaches a much harder target. Topology380 requires roughly 3h41min to reach 0.2.
At one hour its final future improvement is still 0.260807. These observations
support retaining full four-hour endpoints. They do not identify LR decay as
the cause; EXP096 supplies that intervention.

All twelve source rows were matched to retained raw SHA256 manifests; accepted
feasible endpoint minima and evaluation counts agree with prior validation.
The topology378 rank-4 recovery retains its separate-allocation/NumPy RECORD
caveat. Reproducible extractor and full provenance are retained locally in
`run_data/research_20260907/target_attainment.py` and `target_attainment.json`.

## New directions from the literature

| Direction | What is useful here | What remains unproved |
| --- | --- | --- |
| Urania, PRX 2025 | Domain-specific pool of starts, parallel local optimization, perturbation and replacement | Its broad topology discovery and approximately 1.5 million CPU-hours are unlike one fixed four-hour task |
| BONNI, 2026 preprint | Learn proposals from both simulator values and gradients | Nanophotonic simulation-count gains do not establish wall-clock gains here; proposal overhead matters |
| Celo2, ICLR 2026 | Learned updates can be meta-trained on a single GPU in hours | Neural-task transfer does not establish optical-vector transfer or terminal-feasible quality |
| Convex electromagnetic preoptimization, accepted 2026 | Use a physics relaxation to construct promising initial designs | Requires a valid field-level formulation; the relaxed optimum is not our original feasible optimum |

Primary sources: [Urania](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.15.021012),
[BONNI, March25 revision](https://arxiv.org/html/2602.18148v2),
[Celo2 implementation](https://github.com/amoudgl/celo2),
[convex preoptimization accepted abstract](https://journals.aps.org/prapplied/accepted/10.1103/lh46-y9hy).
The last entry was checked against its accepted abstract, not a full manuscript.

BONNI is the most directly relevant new learned-proposal paper in this block.
It fits a neural ensemble to values and gradients and searches an acquisition
function. A later occasional proposal mechanism is more plausible than assuming
its roughly five-second proposal cost is free at every native evaluation.
The revised paper recommends it mainly below approximately 75 dimensions,
whereas topology377 has 187. Its mostly default local-optimizer comparisons
also do not reproduce our tuned donor portfolio.

Celo2 corrects the assumption that all learned optimization needs enormous
meta-training compute. Its official implementation supplies pretrained base
weights. But its default one-dimensional parameter path uses AdamW: an optical
vector needs an explicit learned-vector comparison. Treating a 16-by-d array of
chains as a neural weight matrix would introduce cross-chain coupling, not
silently preserve sixteen independent optimizers.

## A concrete, previously hidden geometry assumption

Rank-4's initial diversity screen receives unbounded logits z but divides their
differences by the physical parameter ranges. Its distance is effectively
`sum((delta_z / physical_range)^2)`. On topology377, equal logit changes in a
length coordinate receive roughly sixteen million times less squared weight
than equal logit changes in a reflectivity coordinate.

This is source-verified and depends on the physical unit convention. It is not
evidence of worse scores: emphasizing reflectivity could be a useful prior.
The cleaner first diagnostic would remove only physical-range weighting, using
unweighted logit distance. Mapping to sigmoid coordinates would additionally
change boundary geometry and belongs to a separate hypothesis.

For this comparison, the screen input should match while the selected 16 starts
are expected to differ. The current first-batch hash alone does not identify all
screen inputs. Historical CPU reconstruction did not reproduce the GPU screen
bytes, so no historical losses were attached to reconstructed vectors.

## Meta-learning: three different products

Rank-4 already has a handcrafted meta-layer: `select_rule="extrap"` forecasts
end-of-budget merit to choose survivors. It uses median adjacent slopes of
per-slot archive merit against log(progress), with capped improvement credit.
This is a heuristic forecast, not a trained or calibrated value model.

1. **Proposal prior:** use the public corpus to suggest starting designs. Rank-4
   already uses a donor prior; learned proposals are an incremental research path.
2. **Continuation/controller model:** predict future payoff and choose among
   justified LR or replacement actions using remaining time and optimizer state.
3. **Learned local update:** replace the inner Adam rule, as in learning to
   optimize. This is more intrusive and needs a suitable physical training task.

Current evidence supports preparing data for the second product, not claiming
that a trained policy exists. We extracted 15 continuation rows at 1h/2h/3h from
five completed rank-4 arms, preserving past-only features and source fingerprints.
The action is continuation of the entire native policy, including future kicks
and selections. There are five independent topology groups, not fifteen.

At two hours, topology378 had no improvement in the preceding fifteen minutes
but still improved by 0.025371 before four hours. Topology379 had greater recent
improvement than 380 but much less remaining gain. A plateau or recent slope
alone is not an established allocation rule.

These data can test continuation forecasting. They cannot label an unobserved
restart. For action learning, matched forks must preserve parameters, moments,
counters, donor/RNG/archive state and the original remaining clock. Current trace
snapshots do not contain those forks. Full-method selection among control,
rank14 and rank4 also has zero empirical oracle advantage over always rank4 on
377–380: a selector needs complementary alternatives before it has anything to learn.

See [meta-control review](2026-09-07-meta-control.md),
[derived continuation data](2026-09-07-meta-continuation-data.json), and
[telemetry limitations](2026-09-07-telemetry-limits.md).
The [domain transfer supplement](2026-09-07-domain-meta-transfer.md) adds a
direct photonic optimizer comparison and evidence that learned initializations
can depend on which optimizer subsequently refines them.

## Decision for the next experiment cycle

**Keep EXP096 first:** native rank-4 with fixed LR versus its stored full decay
references on existing topologies377/379. Preserve the full horizon. A positive
decay effect inside rank-4 does not prove that transplanting decay alone into
the old control reproduces the full gain.

After those endpoints, choose at most one additional development intervention:
unweighted-logit screen diversity is the strongest new source-backed question
from this block; suppressing donor kicks is the more direct test of the user's
replacement hypothesis. For the meta hypothesis, `select_rule="current"` instead
ranks per-slot best-so-far merit, preserving the selection cadence and replacement
recipe. It also omits history collection, so the policy comparison includes that
small, unmeasured overhead difference. Survivor-moment preservation is another narrow option,
but should not restart an endless family of reset variants. Do not combine them.

Each four-hour variant on two reused topologies costs eight science GPU-hours,
plus setup, when historical references are compatible. Compare endpoint deltas,
worst regression, throughput and actual event counts. Early checkpoints give
signal while the same full-length runs continue. Reused topologies support
development decisions; untouched confirmation remains protected.

If no justified intervention wins, retain the verified recipe. A top-three
forecast cannot be inferred from these development scores or unrelated papers.
The September9 18:00 CEST candidate freeze and five untouched four-hour
candidate/reference pairs take priority over opening a broad new method family.
