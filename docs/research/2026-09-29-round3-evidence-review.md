# Round 3: independent empirical and adversarial review

**Scope revision, September 29:** the user subsequently approved Galvani A100,
three lanes. The [current campaign plan](2026-09-29-round3-decision-and-schedule.md)
supersedes this review's H100 proposal and authorization state. This dated review
retains its original evidence; A100 confirmation leaves H100 transfer unverified.

September 29, 2026. Local evidence review; no scored Objective calls, cloud
access, resource changes or upload. This review recommends a proposed experiment,
not expenditure. The combined parent review owns repository-wide audit.

## Decision-changing question

**Does R or N earn the stronger complete-policy result on the same two new
contexts, on the intended deployment runtime?** Recommend S/N/R on two
outcome-blind contexts before Round 3, if separately authorized and qualified.
R remains the provisional changed-method nominee pending that evidence. N is a
credible rival, not an uninformed baseline or an already defeated control.

Six full runs can either compare R/S on three contexts or S/N/R on two. The
third method is more valuable for the immediate decision: R/S alone cannot
resolve the serious R/N ambiguity. Three R/S contexts would be preferable if
the user had already committed to R and only wanted confirmation against S.
Neither panel estimates hidden-topology performance accurately.

## What survived independent checking

Read the [current status](../../STATUS.md), submitted identity, research guide,
small harness and actual refinement implementation. Recomputed every one of
the twelve deadline-panel endpoints from the admitted raw trace. Every endpoint
equals its retained result, horizon and summary score exactly. For every arm,
the result/horizon/trace SHA-256 values match its process receipt; process source
is `ecf18801de6fdf56fea2e3689d7174c083f0851d97c0948b961ac81146b5688c`.
Topology and optimizer identities match the summary. This was a selective raw
integrity check, not another full archive audit.

| Paired effect, candidate minus S | G1 | G2 | G3 | Matched mean |
|---|---:|---:|---:|---:|
| R | +.028944 | −.072437 | unmeasured | −.021746 over G1/G2 |
| N | +.020270 | +.124281 | −.406078 | −.087176 over G1/G2/G3 |

R's gain disappears when G2 is omitted. N's gain disappears when G3 is omitted:
its remaining mean is +.072275. These are influence diagnostics, not grounds
for throwing out valid large gains. Both methods have plausible upside and
fragile generalization evidence. R was selected among C/R/U on these same two
cases; the resulting winner has selection bias. N was not tested against R on
G3. Comparing their different-panel means would be invalid.

The retained runtime is float64 A100-PCIE-40GB, Python 3.11.13,
dfbench 0.3.3, JAX/JAXlib 0.9.0.1 and NumPy 2.4.6. One optimizer seed per
case confounds topology sensitivity with stochastic/execution sensitivity.
No claim of a repeatable population-level gain follows.

Sources: [raw-linked final summary](../../run_data/deadline-panel/proposed-20260928-1000/derived/final-summary.json),
[immutable nomination](../../run_data/deadline-panel/proposed-20260928-1000/selection.json),
[final validation checkpoint](../../run_data/deadline-panel/proposed-20260928-1000/monitoring/final-checkpoint-20260929.json).

## Curves constrain the next experiment

| Case / method | 1 hour | 3 hours | 4 hours |
|---|---:|---:|---:|
| G2 S | .409604 | .155051 | .153853 |
| G2 R | .410868 | .244354 | .081416 |
| G3 S | .416539 | .411766 | .411347 |
| G3 N | .416568 | .081993 | .005269 |

These values were re-minimized from the corresponding raw traces. R's apparent
G2 disadvantage at three hours reverses by four. N/S are nearly equal on G3 at
one hour, then diverge strongly. A short performance gate could have discarded
a later winner. Preserve full nominal schedules and all 14,400 scored seconds.
Mechanics prefixes can establish execution readiness but cannot choose a winner.

The curves do not identify why a lineage escaped, whether a displaced lineage
would have escaped, or whether early candidate rank predicts final rank.
R/C/U change starting points, subsequent gradients and wall-clock events; equal
refinement evaluation counts do not isolate a causal allocation mechanism.
R's uniform 24-step refinement is a useful complete policy, not evidence that
all late trajectories should always be preserved.

## Proposed exact panel

Freeze the first two entries from
`numpy.random.default_rng(2026092901).integers(0, 2**31-1, size=3)`.
The third is described only for the alternative three-context R/S design;
it is not an authorized reserve or automatic replacement.

| Context | Topology seed | Optimizer seed | Parameters | Source powers |
|---|---:|---:|---:|---:|
| F1 | 1447428338 | 929101 | 188 | 5 |
| F2 | 1759889150 | 929102 | 201 | 5 |
| F3, alternative only | 538265998 | 929103 | 195 | 5 |

Physical base hashes, constructed locally with `experiment_context.prepare`:

- F1: `23fe1c916394c64d803d27bb99efa8a7ac37f8efaa19a077312af8719ff1a5df`
- F2: `4cf823838d86c27cd19de26ae8eb0a7e586d87c9f06a9f19887e4533f76d06db`
- F3: `30b00e6682280419658dddc89b5fcf7bc98a53c6a06b10ec8083c66bc8c995f1`

The [context receipt](evidence/2026-09-29-round3-contexts.json) retains the original
three-integer draw and exact zero-evaluation F1/F2 identities. Its actual panel
contains only F1/F2; the third draw is unused, with no automatic reserve role.

Every context had zero Objective evaluations. None matches an exact topology
string in submitted213's hash-verified donor dataset, the September 27 prior
base/topology inventory, the four current `lab/**/bases.json` files or the
deadline-panel plan. This is scoped local evidence, not exhaustive historical
or graph-equivalence novelty. No source-count, corpus-overlap, history or
performance filter changed the draw. Coincidentally all three have five source
powers; do not redraw to improve apparent coverage. The hidden sampling law is
not established by these local draws.

Proposed arms are `(F1,S)`, `(F1,N)`, `(F1,R)`, `(F2,S)`, `(F2,N)`, `(F2,R)`,
with matched topology/base/optimizer identities. Use exactly the frozen complete
policies, including identical donor assets. Each arm receives 14,400 scored
seconds and a 16,200-second process/allocation cap. Six runs cost at most
97,200 allocated GPU-seconds (27 GPU-hours), before separately capped mechanics.
Three concurrent GPUs require two 4h30 batches, plus queue/validation time.

Prefer qualified H100 SXM 80GB on an official-compatible runtime, with the exact
candidate ZIP as the executed payload. This connects evidence to deployment;
it is not booked capacity. A100-only confirmation remains useful but leaves
H100 transfer unresolved. Never mix A100 and H100 arms within a paired primary
comparison. A runtime switch is a new declared panel, not silent substitution.

## Frozen analysis and decision rules

1. Require all six declared policies to finish, all endpoint/source/base/seed
   identities to validate, and the intended hardware/package to qualify.
   Preserve failed cells. Missing outcomes block a complete-panel claim; do not
   replace, omit or impute them. No early-loss pruning or adaptive extra arms.
2. Primary evidence is each signed F1/F2 delta and the equal-case mean on the
   common new runtime. Choose between the changed methods by lower mean, with
   exact ties resolved R then N. S measures expected performance cost or gain;
   it is not a hidden eligibility gate for the user's development checkpoint.
   Choosing between R/N introduces new winner-selection bias: the chosen winner
   is nominated by this panel, not independently confirmed by it. Because R was
   nominated beforehand, its prospective R/S contrast remains a confirmation
   measurement regardless of the subsequent R/N selection.
3. Report the two individual deltas, maximum harm, leave-one-out direction and
   whether the R/N ordering reverses between contexts. These expose influence;
   they do not create new win-count or harm vetoes. Avoid a bootstrap confidence
   interval or rank forecast from two cases.
4. If the chosen changed method beats S's mean, recommend it with the limited
   confirmation claim. If its mean loses, explicitly state that and separate
   the information-value case for Round 3 from expected performance. If both
   changed methods lose both cases, that is affirmative unfavorable evidence,
   stronger than simple uncertainty; do not describe the panel as confirmation.
   The final review must expose that tradeoff before upload approval, rather
   than silently reverting to S or claiming novelty itself is an improvement.
   If both changed methods lose S's mean, require a human checkpoint choice
   between measured performance cost and development information value.
5. Keep the old selected G1/G2 evidence separate from fresh evidence. If runtime
   is genuinely comparable, a four-case matched S/N/R mean may be supplemental,
   labeled partly used for selection. Keep G3's S/N contrast separate. Do not
   pool different runtimes, impute R's G3 or choose weights after seeing losses.

The [official scoring rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)
were rechecked September 29: arithmetic mean on ten new hidden topologies;
the last final-deadline entry determines the final score. The
[official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md)
retain four scored hours, a 4h30 container limit and H100 deployment. These
facts support full-horizon matched testing; they supply no rank prediction.

## What to defer to the final-deadline campaign

Do not spend the Round 3 window on another unqualified search architecture.
A focused later intervention can compare complete native continuation with a
policy that changes one scheduled replacement/selection decision, charging all
branch time and retaining full state/fork lineage. Common-state counterfactual
continuations would answer a causal question that existing observational logs
cannot. Replicate across optimizer seeds and broader outcome-blind contexts.

A seventh R-on-G3 A100 run could fill the current comparison hole, but G3 is
already selected for N's large win. It is a stress/bridge test, not fresh
confirmation, and provides less immediate deployment evidence than the proposed
matched H100 panel. Neither this nor a new learned router is an automatic add-on.
