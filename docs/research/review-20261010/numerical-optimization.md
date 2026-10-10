# Elias Voss — numerical optimization, October 10

Independent fictional disciplinary lens; no claimed affiliation. **Proposed:**
complete the missing MAL5-with-old-library comparison before replacing MAL4.
The numerical bottleneck is not yet identified as audition breadth. Candidate
coverage, pruning, repeated local optimization and charged refinement interact.

## Evidence and reproducibility

**Measured:** [local analysis](../../../.journal/day-review-20261010/elias/analysis.json)
independently hash-checks all 88 four-hour result files, reconstructs their feasible
curve minima, matches paired topology/optimizer seeds and recomputes primary deltas.
[Read-only script](../../../.journal/day-review-20261010/elias/analyze.py) makes no
Objective calls. It also checks all member hashes of six MAL3–MAL5X packages.
Raw paths, job identities, recovery scope, audition logs, curves and per-case
comparisons remain in that analysis. Original failures are not assigned endpoints;
the registered replacement is used once, with its failed-parent lineage preserved.

| Complete contrast | Contexts | Mean candidate minus control | Supported interpretation |
|---|---:|---:|---|
| MAL3-v4 minus MAL3-v3 | 8 | −0.054601 | Asset-policy improvement on this panel; strongly concentrated |
| MAL4-v4 minus MAL4 | 8 | +0.098213 | Asset-policy regression on this panel |
| MAL5-v4 minus MAL4-v4 | 16 | −0.062883 | Adaptive whole-policy gain against this reference |
| MAL5-v4 minus MAL4, panel 8 | 8 | −0.020665 | Small direct gain; omission means −0.074405 to +0.015637 |
| MAL5-v4 minus exact 449 | 16 | −0.269617 | Substantial complete-policy gain against submitted reference |

The direct panel-8 absolute means are MAL5 −0.144868 and MAL4 −0.124204.
These A100 observations do not predict hidden-topology scores or H100 execution.
All eight MAL4 best times exceed 14,102 seconds; one lies 2.576 seconds before
the horizon. No short-screen result substitutes for a four-hour endpoint.

## What the frozen source actually changes

**Measured:** MAL3-v3/v4 have identical optimizer source `923fabd3…`; MAL4
old/v4 have identical optimizer source `5377ee6f…`. The asset comparison is
therefore cleaner than a changed-solver comparison, but does not isolate size.
Old C4 library contains 145 exact topology/value designs; v4 contains 166.
Only 95 are retained: 50 old designs disappear and 71 new designs enter.
This is replacement plus augmentation, rather than nested enlargement.
The rotation eligibility threshold also changes; coverage removal matters.

Sources: [MAL4 old manifest](../../../run_data/structgen-20261008/mal4-v3c4/build-manifest-MAL4.json),
[MAL4 v4 manifest](../../../run_data/structgen-20261009/mal4-v4c4/build-manifest-MAL4.json),
and commit `81636f2`. The full asset hashes are respectively
`23dc809717e1d1e475b4818de46ca09104e6eaddefeee7ebcf2094e5085c24f7`
and `5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.

MAL4 auditions all 16 native starts, 32 near starts, 64 screened corpus starts
and available library starts. Its rungs use 20/30/40 Adam updates, retaining
96 then 32 starts while preserving natives. Full old/v4 pools contain 257/278
starts, giving nominal 9,300/9,720 chain updates when all rungs complete.
The docstring's older 238-candidate estimate is not the executed pool size.
The v4 asset adds only 85.75 audition seconds on average in panel 8.
**Inference:** selection/coverage change is a serious alternative to a cost-only
explanation of the +0.098213 endpoint regression; these data do not isolate either.

[MAL5 source](../../../run_data/structgen-20261009/mal5-v4c4/package/submission.py)
has SHA `c9ed5fc8d0711efab589ecd9fe09bd16c0eb8c490119d6c8d4a48d2e2bb03129`.
It keeps the first audition, then tests more starts if its retained merit is
at least 0.35 and at least one initial rung completed. The total audition cap
is 3,600 seconds, including first-round work. Extra batches use 15/30/40
updates and prune to 48 then 16. Their best 16 may enter final admission.
The extra pool begins with 64 unused near starts, then lower initial-merit
corpus starts. Those are different origins from the endpoint library.

## Correlation, intervention and numerical variation

**Measured:** ten MAL5 cases buy extra batches; seven improve against v4.
Their post-selected mean delta is −0.083556, with 1,779.8 extra audition
seconds on average. Six cases buy no extra batches; five improve, with mean
−0.028427 and −9 seconds average cost difference. These groups were selected
by policy outcomes; their difference does not identify the value of extra search.

| Case / optimizer seed | Observable intervention and endpoint |
|---|---|
| T375474331 / 20261014 | One extra batch; rounded merit 0.426→−0.011; MAL5−v4 −0.420981, but MAL5−MAL4 only −0.027792 |
| T1171731913 / 20261014 | Five batches; MAL5−v4 −0.136138, but MAL5−MAL4 +0.355518 |
| T1649665822 / 20261014 | Five batches; no extra candidate admitted into main starts; MAL5−v4 −0.058200 |
| T1760850142 / 20261015 | No extra batch; both initial auditions use 90 steps/1,687 seconds, but best merits 0.015 versus 0.241 |
| T1562310386 / 20261014 | No extra batch; MAL5 completes 90 steps/3 rungs; v4 hits cap after 49 steps/1 rung |

T375's best audition slot 307 is initial pool 278 plus extra index 29. Source
places that slot among unused near starts. This identifies a candidate class,
not its donor bytes or the final endpoint's ancestor. T164's result rules out
the simple story that its additional admitted main-loop candidate caused its gain.
Search can still affect the logged incumbent, charged clock and later trajectory.

No-extra cases show different merits and slot lists despite shared nominal
seeds/library/rungs. This is measured; its numerical/runtime cause is unresolved.
Do not count these differences as adaptive-breadth evidence. Record exact
pre-burst arrays and returned loss/gradient batches to locate first divergence.

The Claude transcript at `2026-10-09T11:14:57.323Z` identifies 22/22 exposed
audition hits below 0.35 as deep endpoints and concludes breadth is the bottleneck.
**Inference:** the threshold is prognostic evidence. Poor starts can jointly
cause weak audition and weak final outcomes; extra search is a separate intervention.
The transcript's assertion that the optimizer is not the bottleneck is stronger
than the observation. Its full 98-row derivation was not independently rebuilt here.

## State, clocks and actual local refinement

**Measured source behavior:** every audition starts Adam moments at zero. Rung
survivors keep their current moments, but final admission transfers `best_z`
only. Main refinement again zeros all moments and starts a new correction clock.
Main learning rate is `0.2 × (1 − 0.9 × scored_progress)` at default decay onset.
Extra search therefore leaves fewer main updates and begins refinement at a
lower rate. It also changes when progress-triggered kicks and selection occur.
MAL5 is a coupled allocation/admission/refinement policy, not a pure donor selector.

All moment resets in the inherited main policy keep global bias correction
(`CorrectionAge(corrected=False)`). Selection may clear every slot's moments;
kicks clear replaced slots. A later cleared trajectory therefore does not
necessarily receive the same update scale as an ordinary fresh Adam trajectory.
This is a method choice and a measurable interaction, not a universal bug claim.

**Proposed state test:** compare point-only admission with continuation of the
exact productive best state, holding candidates and main-clock policy fixed.
Save moments, iteration age and cached gradient associated with each evaluated
best point. Do not attach moments from the latest iterate to an earlier `best_z`.
Qualify actual finite displacement and continued feasible improvement before
spending a whole performance panel. This test is secondary to the missing cell.

## Adverse history that changes this proposal

- **Measured, four-hour:** archive20/archive60 EXP-051 improves mean −0.915723
  over ten paired cases, six wins; 10%-prefix sign agreement is only 0.5.
  [Raw gate](../../../.weco/overnight_a100/exp051_submission_vs_adam/results/gate_report.json).
  It supports complete-policy and late-horizon checks, not today's archive causality.
- **Measured, four-hour:** EXP-082 guarded curvature relay loses all three full
  pairs, mean +0.482575. Nine other comparisons are short and remain short.
  [Closure with exact source/raw receipt](../../../research_artifact/evidence/reports/exp082_terminal_2026-09-06.md).
- **Measured, four-hour:** PBS makes 32,267/27,302 merit improvements yet loses
  both selected endpoints against N. Its zero-gradient polling, physical chart
  and absence of donor renewal differ from the proposed role-selective test.
  [Raw-linked closure](../review-20261003/block-basin-results-20261005.md).
- **Measured, four-hour:** GADE S2/S3 end at the exact initial donor; roughly
  84% update-gradient entries are nonfinite. Initial gradients were finite;
  its first direct physical/log-chart Adam steps project many coordinates onto
  bounds. Zeroing gradients does not restore productive trajectories.
  [Hash-bound diagnosis](../../../run_data/gade-20261005/diagnosis-20261006T0938/diagnosis.json).
  This tests one chart/update/recovery policy, not all differential evolution.
- **Measured, one-hour screens:** G2 uses compressed 15-minute N schedules and
  reset moments, followed by different local methods; gains do not exceed its
  Adam reference. It does not reject native four-hour phase-relock strategies.
  [Source/horizon interpretation](../2026-10-07-geometry-findings.md).
- MTB has local implementation evidence but no indexed full endpoint in the
  October 8 overview. Curvature memory working in a fixture is not optical progress.

## Proposed daytime source-bound comparison

**First wave:** package the unchanged MAL5 source `c9ed5fc8…` with the exact
old C4 asset `23dc8097…`; keep dataset, canonical index, requirements and all
optimizer constants unchanged. Freeze the new ZIP/member manifest; this precise
package is prepared only after checks, not an already executed method.

Run four exposed topologies with optimizer seed **20261014**: T375474331
(extra-search recovery), T1171731913 (direct regression), T1733771593
(library gain without extra search), T1562310386 (cap/late-refinement sensitivity).
Reuse all three matching existing cells: MAL4-old, MAL4-v4 and MAL5-v4.
The selection is deliberately mechanistic and outcome-exposed, not a fresh mean.
Each new arm gets 14,400 scored seconds; total science is 16 GPU hours.
Allow setup, source qualification, own validation and retention separately.

**Expected observation:** if breadth helps the stronger library, MAL5-old improves
against MAL4-old and useful extra candidates survive into productive refinement.
**Alternative:** new-library removal/pruning caused the original losses; breadth
mostly repairs those rather than improving the older library. **Falsifier for
this four-case proposal:** no negative mean delta versus old MAL4, or apparent
gains arising wholly in no-extra branches without supporting candidate lineage.
Report the per-case factorial interaction `(M5-v4−M4-v4)−(M5-old−M4-old)`;
historical timing differences mean it is an interaction observation, not pure causality.

**Second wave:** contemporaneous direct repeats on T375474331 and T1171731913,
MAL4-old versus MAL5-old, optimizer seed **21261017** (=20261014+1000003).
Four arms add 16 GPU science hours. Average seeds within topology for the repeat
question; keep four-case first-wave and two-case repeated means separate.
This checks numerical/seed sensitivity; new seeds do not make these fresh topologies.

Four usable lanes need two waves, roughly eight hours of science plus setup and
closure. Finish by 21:00 Berlin requires wave 1 actual starts around 12:15 or
earlier if reserving ~45 minutes total for setup/validation/retention. This is a
planning allowance, not measured runtime or capacity. Queue delay beyond the
bound moves wave 2 to an explicitly approved overnight decision; do not truncate
arms or compress schedules to fit the evening review.

## Structurally different next test: role-selective phase re-lock

**Proposed mechanism:** keep a transplanted donor's reflectivity/length/mass
structure fixed while searching only its tuning roles before ordinary audition.
For 16 predetermined library candidates, score ±1-degree tuning probes through
the public Objective; choose two finite, feasible sensitivity directions per
candidate. Scan each over 17 points within ±2 degrees, retain best feasible
points, then release all coordinates to unchanged MAL4-old. Cap new charged work
at 300 seconds. Record skipped invalid directions; do not invent derivatives.
These grids are an explicit first implementation, not assumed linewidth bounds.

**Bottleneck hypothesis:** whole-coordinate first steps destroy a transplanted
operating point before local refinement can recover it. **Expected:** the selected
tuning work improves audition merit and descendants reach better four-hour loss.
**Alternative:** it merely purchases extra ordinary local work, or narrow grids
miss coupled resonances. Compare with MAL4-old and an equal-300-second ordinary
Adam burst on the same 16 candidates. Qualification must show real feasible
displacement and continued improvement. A short successful lock is mechanics only.
**Falsifier:** merit improves but four-hour endpoints do not beat both controls,
or no candidate re-locks within its charged cap. Two predeclared exposed miss
topologies × three full arms require 24 GPU science hours; this is later work,
not an additional daytime commitment or a rejected entire method family.

The [official submission rules](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/submission.md)
and [Objective API](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/dfbench/Objective-API-Reference.md)
were read live October 10. Public donors and coordinate methods remain available;
all result-producing work and custom evaluation compilation must be charged.
No simulator bypass or early evaluations are part of these proposals.

## Trace, failure and decision contract

Future research must retain complete candidate IDs, donor/library hashes,
transplant coverage, coordinates, origin/order, per-rung values/feasibility,
returned gradients, best-state moments/age, pruning/admission reasons and charged
offsets. Store all main-start state hashes and final-best evaluation/lineage,
plus kicks, replacements, reset ages, RNG state and source/runtime identity.
Retained aggregate curves and final 80 phase entries cannot reconstruct these
missing fields. Diagnostics and logging also consume scored time; measure that cost.

Mechanics qualification, full policy quality and eventual submission approval are
separate. Preserve failed parents; retry only with separately authorized exact
lineage and never best-of-retry selection. Eight/twelve-hour diagnostics retain
their own horizon: altered learning-rate clocks make their four-hour prefixes
different policies. A miss within a finite candidate pool cannot establish that
no fitting physical design exists. No cloud action, upload, cleanup or push occurred.
