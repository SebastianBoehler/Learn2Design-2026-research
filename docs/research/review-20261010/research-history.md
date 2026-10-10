# Research history and epistemic audit

October 10, 2026. Leonie Weber is a fictional disciplinary reviewer.
Independent local review; no Objective evaluation, cloud inspection or launch.
Evidence cutoff: handoff receipts at 08:03 Berlin; official refresh at 08:15.

## Decision-changing finding

**MAL4-v4 is a library replacement, not a nested enlargement.** Its executable
source is byte-identical to MAL4. Its asset changes both donor membership and
which donors receive rotations. Of 145 old candidate designs, only 95 remain
identical: 50 disappear and 71 are added, producing 166. The old library has
67 original designs plus 78 rotations; the new library has 109 plus 57 rotations.
Commit `81636f2` changes rotation eligibility to donor loss ≤−0.25; old rotations
include donors with loss −0.056541. All 48 removed rotations have donor losses
above −0.25; the other two removed entries are originals.

Consequently x14's +0.098213 regression does **not** show that adding candidates
itself harms MAL4. Removing transferable rotations, changed donor values,
selection competition and charged audition time are unresolved explanations.
An exact union with the missing old candidates is a concrete falsification test
for lost coverage. It is more informative than another unspecified harvest.

The MAL3 x13 change is also not strictly nested: 67→101 retains 65 exact designs,
removes two and adds 36. Both changes remove original receipts
`x1-clean-796244237-21261010/result.json` and
`x9-clean-500702941-20261010/result.json`.

Identity comparison hashes sorted JSON of `{topology, kv}` with compact
separators. It deliberately ignores filename, rounded donor loss and rotation
labels. Exact removed design lineage, asset hashes and reproducible extraction:
`.journal/day-review-20261010/leonie/library-changes.json` and
`audit_history.py`. A donor's own source loss does not establish target transfer.

## What was supplied, rather than inferred from the model name

The retained original conversation is `c04418f2-7a12-4669-be9e-00241ed021f9.jsonl`
at the path in the handoff. Record numbers below are zero-based physical lines.
Read selected project records only; no authentication content is reproduced.

| Input or contribution | Exact dated evidence | Attribution limit |
|---|---|---|
| Public donor-initialized parallel Adam | `lab/public_reference/preregistration.md`, Imbernoulli commit `8a9fa0f4`, patched source hash `54feb6fd…` | Attributed public recipe; associated rank is not proof of the ranked ZIP |
| MA and structure-generation handoff | Git `b6bc6aa`, October 8 02:09 Berlin; `58dd1a6`, 08:58; both Claude coauthor trailers | These precede this retained conversation; its first prompt cannot prove who first suggested them |
| Goal: generate structures, review literature, use matched fresh controls | Human record 2, October 8 08:59 Berlin, supplies the existing handoff and MA campaigns | This session inherited the goal and MA, rather than discovering them from nothing |
| MAL library and light-mass implementations | Claude Write records 523/533 at 09:28; Git `1a8ef78`, October 8 | Transcript plus changed source supports concrete implementation attribution |
| Interdisciplinary first-principles pass | Human record 1555, October 8 21:38; Claude Write 1608 at 21:42; Git `c96600d` | Skeleton/operating-point description is an interpretation supported by limited interventions |
| MAL3, C4 and three-rung MAL4 | Git `1fd6935`, October 9 01:03; actual additions in `variants.py` and `symmetry.py` | Several components change together; authorship does not identify their performance effects |
| Expanded library and adaptive breadth | Human record 2879 at 13:08 asks about growth/generalization; Git `b8c1148` at 13:36 implements MAL5 | Human direction plus Claude implementation; threshold-based breadth explanation remains a hypothesis |
| Long diagnostics | Human records 3039/3084 at 13:33/13:40 propose longer runs, few jobs, normal queue; Git `9450e6c` | User supplied the diagnostic horizon and allocation preference; this review makes no live job claim |

Git was inspected beyond those landmarks, including early public reproduction,
September hypothesis repairs, September 30 selection, October 7 geometry/start
probes and October 8 PT/PTC/MA changes. Commit names are evidence pointers, not
an independent experiment count. Git coauthor trailers alone do not prove ideation.

## Evolution in the question being asked

| Stage and measured horizon | What changed | What the evidence establishes |
|---|---|---|
| Early proxy/update search; seconds to minutes | Adam/Adan schedules, archive resets, coordinate priors | Several proxy leads reversed at longer horizons; these were not four-hour family tests |
| September public recipe reproduction; six four-hour development cases | Complete donor initialization, diverse screen, native selection/kicks and Adam replaced the weaker own recipe | EXP092–095 means 0.275398 versus 1.358453, six wins; most of the gain belongs to the public recipe |
| Round 2 own derivative | Submission213 mixed native/reset correction clocks | EXP109 gained −0.030880 on two native pairs; EXP112 used a weaker old-submission comparator on two other cases |
| September 30 candidate selection; full fresh cases | Native N replaced mixed S213; submission366, later regular module449 | N−S −0.131108 on F1/F2; a measured whole-policy comparison, with F1 much more influential |
| October 7 geometry and start probes | Asked whether the plateau lacks useful local motion or useful starting designs | Tested endpoint moves bought ≤0.005; donor burst potential differed greatly from initial merit |
| PT/PTC/MA; complete four-hour panels | Broader short auditions and native protection precede the same main optimizer | PTC2 gain on exposed Round3 did not transfer to fresh panel1; MA's fresh mean improved |
| MAL onward | Own solved designs enter the same charged audition, then C4/rung and breadth changes | Stronger complete policies improve fresh A100 means; rotations and breadth are not separately identified |

Source-bound historical evidence is in
[EXP092–105](../2026-09-09-retrospective-092-105.md),
[through123](../2026-09-19-all-history-synthesis.md),
[Round2 audit](../2026-09-20-round2-results-review.md),
[original fresh panel](../2026-09-30-round3-original-results.md), and
[October8 full overview](../overview-20261008-full.md).
Historical endpoint numbers above are original report/receipt observations;
this review did not independently replay all historical evaluation arrays.

## Gains that survive the comparator correction

All recent differences below are candidate minus control, 14,400 scored seconds,
same topology and optimizer seed, equal topology weights. Negative is better.

| Comparison | Observed mean | Scope and limitation |
|---|---:|---|
| MA−449, panels1–3 | −0.073244 | 12 topologies, two seeds; the identical MAL single-seed contexts give −0.084533 |
| MAL−449, panels1–3 | −0.197432 | 12 one-seed contexts; panel1 already exposed; newly drawn panels2–3 give −0.232615 |
| MAL4−MAL3 | −0.070326 | 16 matching contexts; library rotation and rung schedule bundled |
| MAL3-v4−MAL3-v3 | −0.054601 | x13 8/8; about 92% net gain from T981693574; omission leaves −0.005248 |
| MAL4-v4−MAL4 | +0.098213 | x14 panel8 8/8; every one-case omission favors MAL4; nonnested assets |
| MAL5−MAL4-v4 | −0.062883 | x15 16/16, 12 better; panel8 −0.118878, panel9 −0.006888 |
| MAL5−MAL4 | −0.020665 | Shared panel8 8/8, six better; omission sign can reverse |
| MAL5−449 | −0.269617 | 16/16, 14 better; does not replace the direct comparison against MAL4 |

These are complete-policy gains, not incremental component credits. Subtracting
means from different panels or seed weighting gives a fictitious causal ladder.
MAL4 remains a defensible current choice; this is revisable evidence, not a veto.

Fresh local checks rehashed all 88 indexed four-hour result files and recomputed
their retained timely feasible-curve minima: 88/88 match the reported endpoints.
This does not independently replay every underlying evaluation or scheduler row.
All five MAL3/MAL4/MAL5 package member sets checked match build manifests.
The checked manifest/member list is `leonie/package-checks.json` in the day journal.
MAL4 sources match exactly at `5377ee6f…`; only assets differ. MAL5 source is
`c9ed5fc8…`; its library equals MAL4-v4's `5636975e…`.
Endpoint receipts and audit: `.journal/day-review-20261010/leonie/endpoint-checks.csv`.

Failed parents remain observations: 14 original GPU failures, 14 registered
replacements, no selection among successful retries. Nineteen controller timeouts
are separate from worker outcomes. Their recovery explains missingness and closure;
it is not evidence of a method win. Long x16/x17 data are outside these means.

## Explanations that outran the evidence

1. **"Library size is the main lever."** Partial x9 first supported this, then a
   large loss appeared (Claude records 1741/1771, October8 23:50/October9 00:15).
   The source also changes donor eligibility and rotations. Growth alone is untested.
2. **"Audition breadth is the bottleneck."** Claude record2989, October9 13:14,
   uses the 22/22 association below merit0.35 as proof that misses lacked fitting
   designs. That is prognostic evidence from selected outcomes. Poor re-lock,
   candidate culling and insufficient maturation can produce the same association.
3. **"MAL5 isolates extra search."** Same library helps, but changed execution and
   charged time alter the main trajectory. Six zero-extra runs have endpoint
   differences too. T1733771593 gains −0.274777 against MAL4 while executing no extra
   batch; −0.261479 of that contrast is already present in MAL4-v4.
4. **"Each ingredient added something."** Claude record2869, October9 13:01,
   presents MA→MAL→MAL3→MAL4 as additive credit. The source and panels do not form a
   component factorial. Re-locking is plausible, not separately measured.
5. **"Only light masses can reach top five" or a −0.6…−0.8 floor.** Records1234
   and3035 give these forecasts. Neither is a computed physical bound. Light-mass
   failure subsequently contradicted the first; library transfer remained productive.
6. **"Endpoint curvature/restarts are exhausted."** G2 is 60 minutes after a
   compressed 15-minute schedule, with changed state; one-coordinate grids omit
   coupled and unsampled narrow moves. Its unfavorable result applies to that recipe.

MAL5's existing aggregate phases cannot reconstruct every candidate's identity,
full burst path, elimination decision or winning-state lineage. Missing history
cannot be supplied by a later story. Future source should retain those fields.

## Adverse alternatives and the legal search space

The [September28 restriction audit](../2026-09-28-self-imposed-constraints-audit.md)
separates historical wrapper caps from actual competition rules. Source count,
batch eight, float64-only campaigns, novel-topology filters and omission-sign
advancement gates were method/evidence choices. They are not general eligibility.

Preserve unfavorable evidence without converting implementations into bans:
EXP082 BFGS lost three full comparisons; QN423/424 lost full endpoints despite
Armijo safeguards; donor-correlated proposals lost the tested full policy; tested
geometry additions, flight/quota allocation and noise often lost. GADE's three
full bad endpoints and gradient collapse do not reject all evolutionary search.
EXP099/100 regressors improved prediction after scaling, without demonstrated
downstream benefit. EXP103 joint-value scrambling was never executed. Light-mass
x8 interventions were unfavorable at their local horizon; they do not rule out
coupled lock acquisition or staged reflectivity/mass continuation from other starts.

Simple alternatives remain credible: retain productive native basins; restore
missing rotated donors; give a fixed pool longer maturation; test a topology-aware
re-lock procedure; compare a safeguarded gradient direction to costly curvature.
Offline learned initialization and different populations are legal candidates,
subject to real qualification, charged cost and full endpoint comparisons.

Current official docs were reopened on October10; complete public Round3
verification is `.journal/day-review-20261010/official/verification.json`.
The official target is mean timely feasible loss; all post-logging work is charged.
[Submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/docs/submission.md),
[scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/docs/scoring.md).

Public Round3 rank1 is −0.540301, ours +0.179214: observed gap0.719515 on that
official ten-case cohort. Round2 ours is +0.178576, rank10/60; Round3 rank17/67.
Different cases prevent a causal round-to-round regression estimate. Competitor
curves cannot identify a library, generator or simulator bypass. Rank1 is a target,
not a proven lower bound, and a per-case best-of-our-runs envelope is not one
executable policy or a physical limit.
[Official leaderboard](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/1dc4d6e7d0ff656555f48bcf3c22a4d284779386/competition_data/round3/leaderboard.csv).

## Proposed discriminating tests, before launch permission

**H1: restoring lost transfer coverage.** Freeze MAL4 code `5377ee6f…` with three
assets: old v3c4, current v4c4 and exact union of both. On two fixed exposed contexts
T1171731913/T321114008, optimizer20261014, run each for14,400s (24 science GPUh).
These development cases were chosen for harmful v4 changes, so this tests mechanism,
not generalization. Use the exact matched old controls only if runtime/observer
compatibility passes; contemporary reruns are preferable for clock-sensitive claims.
Observe restored donor admission, productive continuation and total audition cost.
Coverage predicts union rescue through restored candidates; timing/diversity is
the strongest alternative. No restored admission or no later gain falsifies that
specific rescue explanation on these cases. A loss against old MAL4 also reveals
selection/cost harm. Decision: restore coverage before spending lanes on harvesting.

**H2: direct test of adaptive breadth with the retained strong library.** Freeze a
future MAL5 build using the old v3c4 asset, compare to exact MAL4-v3c4 on two newly
drawn, outcome-blind topologies and a fixed common optimizer seed (16 science GPUh).
Record both seeds separately; freeze IDs, source closure and assets before scoring.
Prediction: additional fitting candidates produce better four-hour endpoints.
Alternative: added candidates consume maturation time without changing the basin.
No added admission/productive continuation, or a worse paired mean, weakens this
policy rationale. This is a complete-policy test; two cases cannot establish broad
superiority. Decision: whether breadth deserves fresh confirmation against MAL4.

**H3: admission versus search cost, later attribution.** Future same-state fork:
both arms perform the same extra auditions; only one admits their new finalists.
The control resumes saved original finalists with identical moments/clocks at the
same charged elapsed time. Every feasible audition sample still counts in both
official minima, even if not admitted. Save state/source hashes and complete event
history. Later divergence measures continuation value conditional on the searched
pool; it does not measure search's net cost. Pair with an unchanged MAL4 arm for
that question. Four hours per arm, one matched topology/seed first; label selected
case attribution. Do not claim existing JSON endpoints can support this exact fork.

Preparation update: the parent has built MAL5 with the old library and MAL4 with
the 216-entry union under `run_data/day-review-20261010/prepared/`. Both pass the
official static validator with zero warnings; runtime and performance are untested.

For all tests: prepare future-only source, qualify public Objective lifecycle and
memory path, use normal priority and durable CPU supervisors with queue-inclusive
lifetimes, retain failed parents without automatic retry, validate terminal/hash
and timed curves, and keep one resource/source owner. Four possible lanes are a
planning assumption. H1 is two waves plus setup/queue; H2 is one wave plus setup.
Choose within the parent's daytime schedule; overnight admission needs a separate
human decision. Long diagnostics inform hypotheses only after separate8/12-hour
validation; changed horizons do not provide interchangeable four-hour controls.

Strongest insight: inspect exact candidate identity, rather than treating the word
"larger" as an intervention. Strongest objection: a predictive audition threshold
cannot establish which causal repair will improve the remaining charged budget.
