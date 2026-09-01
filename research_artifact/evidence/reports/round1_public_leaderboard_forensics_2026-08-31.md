# Round 1 public-leaderboard forensics

Date: 2026-08-31  
Scope: public, read-only evidence only; no provider, Codabench, W&B, or
submission mutation

## Bottom line

The published [Round 1 leaderboard](https://submit.learn2design2026.com/competitions/4/#/results-tab)
reveals two clear execution regimes but does not reveal exact algorithms. Roughly
`54k--59k` mean evaluations is consistent with a sequential gradient path, while
`133k--155k` is consistent with batched or population evaluation through JAX
`vmap`. The official repository explicitly encourages this for CMA-ES, PSO,
evolution strategies, and other population methods. Evaluation count is therefore
an execution fingerprint, not an optimizer identity.

Two participants make the interpretation much stronger because they published
competition code. Rank 4 used a dataset-warm-started, screened, multi-chain Adam
portfolio with adaptive basin replacement. Rank 14 used eight batched Adam chains
with automatic stagnation restarts. These are direct evidence that broader basin
coverage inside the four-hour window can beat our fixed single-chain 20/60 reset
schedule. They do **not** show that merely adding more fixed resets is sufficient.

The leader's exact method remains unknown. No hidden per-topology values or
participant technical reports are public, so this report does not manufacture
them.

## What the public metrics establish

The official contract is four wall-clock hours after `start_logging()`, with the
minimum finite feasible logged loss taken separately on each of ten hidden
topologies and then averaged. Batched candidates count individually even when
computed in one vmapped forward pass. See the official
[competition repository](https://github.com/artificial-scientist-lab/Learn2Design-2026)
and [FAQ](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/FAQ.md).

The organizer's supplied plot places ranks 1--23 ahead of the strongest displayed
`NAAdamGD` baseline, `0.590 +/- 0.057`. All 43 leaderboard rows report zero failed
runs, so rank differences are not failure-penalty artifacts.

| Slice | Count | Mean rank | Mean score | Interpretation |
|---|---:|---:|---:|---|
| At least 120k evaluations | 17 | 14.47 | 0.741 | Batched/population-like execution is associated with stronger results, but includes poor ranks 39 and 42. |
| Below 80k evaluations | 26 | 26.92 | 1.236 | Mostly sequential-like execution; still includes rank 3 at 0.171. |
| Top 23, at least 120k | 13 | 8.77 | 0.305 | Thirteen of the 23 baseline beaters are in the batched regime. |
| Top 23, below 80k | 10 | 16.20 | 0.467 | Ten baseline beaters show batching is not required. |

Within the top 23, score versus evaluation count has Pearson correlation about
`-0.52`; score versus time-to-best is about `+0.08`. Those are descriptive
associations over 23 submissions, not causal estimates.

Selected signatures:

| Rank | Handle | Score | Mean time to best | Mean evals | Defensible reading |
|---:|---|---:|---:|---:|---|
| 1 | `jagarwal` | 0.019674 | 4,762.53 s (33.1%) | 140,135.2 | Batched regime; early basin hit followed by no better mean minimum. Exact method unknown. |
| 3 | `seament` | 0.171413 | 12,450.87 s (86.5%) | 59,393.3 | Sequential regime can be frontier-adjacent; likely long refinement, exact method unknown. |
| 4 | `bohanlyu` | 0.179759 | 14,228.27 s (98.8%) | 140,144.0 | Batched portfolio that kept producing late improvements; public code below. |
| 9 | `bamba` | 0.351114 | 4,978.36 s (34.6%) | 140,595.2 | Batched regime with early best and long plateau; family unknown. |
| 11 | `anasjn` | 0.365991 | 4,304.44 s (29.9%) | 56,409.2 | Sequential regime with early best; family unknown. |
| 14 | `alirezaafshan` | 0.444293 | 12,879.34 s (89.4%) | 139,048.0 | Batched restart Adam; public code below. |
| 31 | `s_boehler` | 0.885837 | 9,886.05 s (68.7%) | 56,433.1 | Sequential regime, structurally narrower basin coverage than the two disclosed portfolios. |

The leaderboard leader is `0.866163` lower than our mean score, but both are
averages of minima on ten hidden instances. Because this is a signed log-loss,
their ratio has no useful interpretation. Without the ten rows, the gap cannot be
decomposed into a uniform advantage, a few exceptional topology wins, or a
variance profile. The organizer plot's SEM also makes adjacent exact ranks less
meaningful than the table alone suggests.

## Public implementation 1: rank 4

The `bohanlyu` handle is a strong exact-name match to Bohan Lyu. His
[personal page](https://bohanlyu.com/) identifies him as a UC Berkeley EECS PhD
student working on AI for research and self-improving systems, and his
[`Imbernoulli` GitHub profile](https://github.com/Imbernoulli) links the same name
and site. His public Learn2Design fork contains
[`parallel_adam_submission.py`](https://github.com/Imbernoulli/Learn2Design-2026/blob/main/submission/parallel_adam_submission.py)
and pre-deadline commits explicitly describing the submission.

The public baked configuration is materially different from our submission:

- 16 simultaneous Adam chains evaluated through vmapped chunks;
- 96 nearest-topology dataset transplants and a 1,024-candidate value-only screen;
- diversity-preserving shortlist selection;
- two search demes, repeated donor/elite basin kicks through 60% of the clock;
- freeze-thaw extrapolated selection at 50% and 80%, protecting late bloomers;
- incumbent preservation throughout.

This directly explains the rank-4 row's high evaluation count and best-at-98.8%
signature. It is a screen-then-refine portfolio with adaptive recycling, not
"Adam plus two resets." The public fork is compelling attribution evidence, but
there is no public Codabench ZIP checksum proving byte identity with submission
124.

## Public implementation 2: rank 14

The `alirezaafshan` handle is a strong exact-name match to Alireza Afshan's
[`YesterdaysLemon` repository](https://github.com/YesterdaysLemon/learn2design).
Its README states that the Round 1 ZIP was uploaded on 2026-08-24 and that the
current submission retained patience 600. The public
[`submission.py`](https://github.com/YesterdaysLemon/learn2design/blob/main/submission/submission.py)
defines `BatchedRestartAdam`:

- eight parallel Adam members with geometrically spaced learning rates;
- a feasibility anchor plus otherwise random initialization;
- per-member stagnation patience of 600 evaluated generations;
- restarts alternating between fresh random points and perturbations around the
  shared best feasible incumbent;
- a perturbation radius that contracts with remaining wall-clock progress;
- complete moment and age reset for only the restarted members.

This is almost exactly the user's proposed principle—fit repeated basin attempts
inside a real four-hour window—but implemented asynchronously per member rather
than at two global timestamps. Its `139,048` mean evaluations and late
time-to-best are consistent with that code. Again, the public repository is
strong attribution evidence, not an organizer-provided ZIP hash.

## Identity and background audit

Public Codabench biographies were blank for nearly all inspected top handles.
Matching a generic username to a web profile is unsafe, so only distinctive
cross-source matches are retained:

| Rank | Handle | Confidence | Public background | Algorithm evidence |
|---:|---|---|---|---|
| 4 | `bohanlyu` | Strong | Bohan Lyu, Berkeley EECS PhD; AI-for-research and self-improving systems | Strong public competition fork and submission source |
| 5 | `rishivg` | Probable | The exact LinkedIn handle belongs to [Rishi Gupta](https://cs.stanford.edu/~rishig/), Stanford algorithms PhD advised by Tim Roughgarden; research included algorithm selection | None; background must not be converted into a method claim |
| 7 | `littlestronomer` | Strong account fact | Codabench profile belongs to organization `ITU AYAG Takimi Grad Proj Team` | None |
| 14 | `alirezaafshan` | Strong | Alireza Afshan; public reproducible Learn2Design research repository | Strong public candidate source and upload statement |
| 17 | `aekovalenko` | Probable | A public iMak AI Lab deck uses the exact handle for Aleksandr Kovalenko, an ML researcher | None |
| 21 | `jannatsamadov` | Probable | A [public CV](https://khazar.org/uploads/centers/Center_for_Theoretical_Physics/cv/Students/Jannat_Samadov-cv.pdf) uses the exact handle for astrophysicist Jannat Samadov | None |

The remaining handles, including ranks 1--3, are unresolved. Searches produced
same-handle GitHub or social accounts for several, but no self-link to Codabench,
distinctive cross-source identity, or Learn2Design code. Those coincidences are
not evidence.

Background is at most a hypothesis generator. The two disclosed implementations
are more informative than credentials: both use engineering-heavy population
management around gradients, and neither is a pure off-the-shelf optimizer.

## Consequences for our Round 2 plan

1. **The fixed-reset hypothesis remains worth measuring, but is too narrow.**
   EXP-071's approved 20/40/60/80 versus 20/60 four-hour pair answers whether
   more global resets help our exact family. It does not test the stronger public
   pattern of simultaneous chains, asynchronous patience, warm-start screening,
   and survivor selection.
2. **Do not abandon gradients.** Rank 3 reaches `0.171` in the low-evaluation
   regime, and both disclosed high-evaluation methods are still Adam-centered.
   The frontier signal is basin allocation plus local refinement, not simply
   "replace Adam with CMA-ES."
3. **Throughput is enabling, not sufficient.** Ranks 39 and 42 exceed 150k
   evaluations and score poorly. Candidate quality, feasibility handling,
   warm starts, and allocation across basins matter more than raw count alone.
4. **Time-to-best should be a diagnostic, not a target.** Strong entries finish
   anywhere from 30% to 99% of the clock. Early best can mean a good initial hit
   followed by stagnation; late best can mean healthy continuing search.
5. **Highest-value next matched test after the active approved campaigns:**
   compare our exact archive-reset control against a clean, license-compatible
   eight-chain patience-restart Adam on one full four-hour topology, holding
   initialization, seed, objective wrapper, GPU, and archive policy fixed. Gate
   promotion on final paired loss, distinct feasible basins visited, restart
   yield, and no catastrophic feasibility regression—not evaluation count.

The rank-4 corpus-transplant portfolio is the more powerful public reference,
but it changes several mechanisms at once. Reproducing the simpler rank-14
restart controller first gives the cheapest causal test of the user's basin
coverage idea. Only after that should dataset screening and freeze-thaw survivor
selection be added one mechanism at a time.

## Evidence boundary

- Public leaderboard metrics are aggregate means over ten hidden topologies.
- No hidden topology identity, individual loss, trace, or participant report was
  accessed or inferred.
- Timing and counts cannot uniquely distinguish CMA-ES, PSO, random search,
  batched Adam, or a hybrid.
- Public repositories can change after submission and are not organizer-verified
  submission archives.
- No live provider, Codabench submission, W&B project, or latenttrace state was
  queried or changed for this audit.
