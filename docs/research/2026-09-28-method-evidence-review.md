# Method and evidence review after the completed night campaign

September 28, 2026. Fresh local review of the submitted ZIP, current methods,
selected historical receipts and retained curves. No Objective evaluations,
cloud access or submission change. This report separates facts, interpretation
and proposed tests; it does not retroactively change any campaign verdict.

## Decision

Keep submission 213 while testing whether its mixed correction clocks still
beat the complete native reference on a broader panel. **S is the submitted
policy, not a demonstrated universal best.** Native N, submitted S and fixed
initial-refinement R are executable comparators; choosing the historical best
method separately on every topology is an unavailable oracle.

The completed Sunday and night results reduce the priority of another power
variant. Their local physical moves work, but their complete tested policies
lose. EXP121's adaptive initial refinement remains an unanswered four-hour
question with weak short-run evidence. It merits a bounded exploratory test,
not most of the remaining pre-deadline budget by default.

## What the optimizer actually does

For each fixed optical topology, we choose roughly 200 continuous parameters.
The Objective returns a sensitivity-derived loss and physical feasibility.
The score is the **lowest feasible loss ever logged during four hours**; the
competition averages ten topology scores. A search can temporarily get worse
without losing an earlier feasible record. That does not make spending time on
a branch free: it removes time from other possible continuations.

The exact [submitted ZIP](../../run_data/exp112/draft-package-87cacf80.zip)
contains the attributed public `assets/rank4_compatible.py`. Its baked settings
screen 1,024 donor-based candidates, shortlist 64, and select 16 starts using
parameter diversity. The 16 Adam trajectories run in sigmoid/logit coordinates,
with clipped gradients, learning rate .2 decreasing to .02, two eight-slot
groups, scheduled or stagnation-triggered donor restarts, and population
selection at half and four-fifths of the elapsed budget. The main-loop noise
is disabled in this recipe. These are method choices, not competition rules.

N uses a global Adam bias-correction age, including after moments are cleared.
S uses the age since the last clear for alternating slots, retaining the global
age for the other half. See [mixed.py](../../lab/reset_age/mixed.py),
[state.py](../../lab/reset_age/state.py) and the source patches in
[patch.py](../../lab/reset_age/patch.py). Thus N already contains donors,
diverse admission and dynamic restarts. Calling N an uninformed baseline, or
calling S a completely different initializer, would misdescribe the code.

Why can age matter? Immediately after clearing moments, their magnitude and
bias correction interact. With betas .9/.99, the first global-age update late
in a run happens to have approximately the same scalar size as the locally
corrected first update. Later updates need not: for a constant gradient, at
age 10 the uncorrected ratio is about 2.11 times the corrected one. Real gradients
change, so this is an explanatory calculation, not a measured endpoint cause.
Choosing a mathematically conventional age does not establish the best finite
budget search policy.

## What improved, and where the evidence stops

| Evidence | Measured improvement or failure | Scope |
|---|---|---|
| EXP051 archive/restart policy | Mean 1.577190 versus Adam 2.492913; six of ten wins | Ten development cases, **20-minute** horizon; quarter-budget mean delta +.601357 reversed to final −.915723 |
| EXP092–095 complete public recipe | Native mean .275398 versus old submission 48 at 1.358453; six of six wins | Six complete four-hour cases; adoption of attributed public work was the largest clean gain in this selected history |
| EXP109 mixed correction ages | S-like mixed policy minus native: −.053990 and −.007770; mean −.030880 | Two complete development pairs, matching selected starts; no broad superiority established |
| EXP112 exact submission package | Mixed candidate mean −.030679 versus old submission 48 at .501898 | Two fresh full-budget cases; comparator was old submission 48, **not native N** |
| Official Round 2 | Submitted score .178576, rank 10/60, all ten cases feasible | Actual H100 evaluation; organizer-repaired source is unavailable, so exact official-byte reproduction is unresolved |

Sources: [EXP051 gate](../../.weco/overnight_a100/exp051_submission_vs_adam/results/gate_report.json),
[six-pair raw index](../../run_data/round2/six-pair-summary-20260908-0314.json),
[EXP109 terminal validation](../../run_data/exp109/terminal-validation-20260910-151253.json),
[EXP112 closure](../../research_artifact/evidence/reports/exp112_terminal_closure_2026-09-11.md),
[official release review](2026-09-20-round2-results-review.md).
The twelve old six-pair result files still match the raw hashes in their index.
Official rank 31/43 to 10/60 is progress across different rounds, panels and
entrants; subtracting those scores does not measure a controlled method gain.

## The strongest complete comparator inventory

| Comparator | Useful complete evidence | Limitation that matters now |
|---|---|---|
| S213, mixed ages | Exact submitted identity; EXP109/112; recent four-case S bank and four night S controls | A100 panels are small or filtered; official repaired bytes are missing; no guarantee S beats N broadly |
| N, complete native reference | Six-case improvement over submission 48; many later full runs; direct S comparisons below | Different campaigns have source/runtime qualifications; cannot pool every N row as one randomized study |
| R, top 64 each refined for 24 steps, then mixed-age search | Full EXP121 reference branch and later refinement studies | Same-seed topology 402 endpoints −.407114 and +.059767; significant execution variability and incomplete historical local raw closure |
| Fixed-proposal U and basin/portfolio variants | Some very large complete case wins, including U423 −.206510 and U425 −.032796 | Strong case sensitivity; later fresh U panel loses S by +.080685 mean; historical per-case frontier is not one deployable policy |

Direct N/S evidence does **not** point in one direction:

- EXP109: mixed S-like policy wins both cases by mean −.030880.
- EXP121: on topology 401 at optimizer seed 130101, N .177682 and S .177490
  are near equal; on 402, N .000920 beats S .162126. On public calibration
  topology 891065062, S .158665 beats N .211093. These are source-bound
  validated receipts, not newly closed full local raw archives.
- EXP122: on fresh 405/406, N mean −.002461 versus S .217032. Retained
  source-bound receipts support that two-case contrast; full local array closure
  remains incomplete. Do not turn those two cases into a universal native win.
- EXP123: averaging N repeats within each of 408/409 gives N −.174238 versus
  S −.161895. Its compact terminal record preserves the same closure limitation.
- The retained 425/426 panel has S mean .141641 versus N .172413: S wins 425
  by .184680 and loses 426 by .123136. Both curves were re-minimized here.

Sources: [EXP121 receipts](../../run_data/exp121/observation-20260915-122748.json),
[EXP122 receipts](../../run_data/exp122/observation-20260916-223452.json),
[EXP123 terminal record](../../run_data/exp123/compact-20260919-092652.json),
[425/426 raw paths](../../run_data/raw-synthesis-20260924/science-census.json).
Fresh 427's N −.003734 versus U .305777 strengthens the case against that U
policy; it is **not an N-versus-S pair**. Likewise official Round 2 does not
publish a controlled exact-N-versus-S comparison.

## Failed policies deserve their actual horizon

The following are genuine complete-budget negative observations, not short
screens that cleanup somehow invalidated:

| Tested policy | Four-hour result | Interpretation |
|---|---|---|
| Adaptive CMA proposal population | Mean +.039854 versus N and +.076174 versus fixed proposals on two cases | This acquisition policy lost; initial proposal quality was insufficient |
| Correlated proposals, EXP124 | Mean +.049835 versus N, +.059069 versus R, +.047007 versus S | Complete retained development failure; changed covariance did not earn its cost |
| Differential evolution | Worse than N on each of 423–426 | The tested full policies activated replacements but did not improve these endpoints |
| Projected spectral search | 423: 1.787041 versus N .356683; 424: .547804 versus N .151675 | This normalized-coordinate, one-trial policy lost badly; not a theorem against alternate coordinates |
| Fresh U/F | Mean deltas +.080685 / +.078319 versus S; remain harmful when worst case omitted | Complete acquisition policies lost, despite proposals and donor descendants being active |
| Sunday S-plus-power A | Provisional mean delta +.049872; both complete repeat-panel means lose | Eight endpoints recoverable; two still have original numerical-replay failures |
| Night P/Q, logged probes without live insertion | Mean deltas +.064457 / +.122529 versus S | All twelve arms valid; both stress and filtered-fresh subgroup means lose |

Raw sources: [CMA closure](../../run_data/cma-population-repair/terminal-20260921/closure.json),
[EXP124 verification](../../run_data/exp124/terminal-20260921/local-verification.json),
[DE/SPG census with raw paths](../../run_data/raw-synthesis-20260924/science-census.json),
[F/U results](2026-09-27-fresh-panel-fu-results.md),
[Sunday raw-bound review](../../run_data/sunday-power/diagnostics/final-review.json),
[night final results](2026-09-28-night-refine-final-results.md).
This review independently recomputed the four DE and two SPG endpoints from
their timely feasible curve rows, plus all eight Sunday endpoints and hashes.

By contrast, EXP062's confidence-gated role prior had a favorable short-horizon
mean −.236713 but failed its original wins/harm gate. That is weak and variable
early evidence, not a four-hour rejection of learned initialization. Preserve
the [original gate](../../run_data/exp062_confident_role_prior/results/gate_report.json).

## EXP121: an available experiment, not a proven lead

[Actual refinement code](../../lab/probe_allocation/variants.py) starts with the
best 64 of the native screen. R spends 24 gradient evaluations on each. C spends
12 on all 64, then 24 more on the best 32 by best-visited merit. U performs the
same split but chooses 32 using a fixed independent random seed. All spend
1,536 point evaluations; C/U preserve current coordinates, moments and age at
the rung, and all 64 best-visited candidates remain eligible for final selection.
This is **initial refinement allocation**, not an ongoing learned controller.

At 2,700 seconds the source-bound two-case means are R .367040, C .371209,
U .374383: C−R **+.004169**, C−U **−.003174**. The old short gate required C to
beat R and beat U by .01, so it switched to R; no C four-hour arm ran. Equal
evaluation count did not guarantee exact equal time: refinement consumed
167.38–170.91 seconds across these six runs. The proper next question is whether
the altered starts produce a better **four-hour** policy, not whether this
near-tie demonstrates good long-term selection. Retain
[old gate semantics](../../lab/probe_allocation/gates.py) and
[source-bound receipts](../../run_data/exp121/observation-20260915-122748.json).

## What the failed diagnostics still tell us

H3's retained curve has 15,788 rows, last timestamp 14,399.900596 seconds, and
timely feasible minimum .225556952. Its missing final result is a serializer
failure, not a missing optimization trajectory. Combining it provisionally with
the other H arms yields mean .150196 versus S .159086; omitting H's largest
win reverses the comparison. The exact in-memory result cannot be reconstructed
byte-for-byte, so this remains supplemental endpoint evidence, not a repaired
campaign. [H failure analysis](2026-09-27-fresh-panel-h-results.md).

Sunday's two 1–2 ULP reconstruction disagreements concern proposed coordinates;
their raw curve minima are intact and match the retained review exactly. Across
all eight runs the provisional repeat-panel means .183326/.234589 both exceed
S .159086. A future justified numerical validator can clarify method replay;
it cannot change those recorded endpoints. [Original review](2026-09-27-sunday-final-review.md).

## Reconciled bottleneck diagnosis

**Measured:** the search still improves late; night N2's P lead at two hours
reverses by four. P/Q used only 11–19/114–122 seconds of 100/240 allowances.
Neither allowance was exhausted. Their zero live insertions mean probe children
did not become future native trajectories. H and Sunday *did* insert children,
yet their mixed or negative complete results remain. Therefore neither “just
give probes more time” nor “just let children continue” is a new enough test.

**Physics interpretation:** real feasibility is not the parameter box. Sigmoid
saturation changes physical motion, and local derivatives need a scale at which
their predictions hold. Measured COUPLING projection and power-probe failures
support specific conditioning problems; they do not establish a universal
coordinate bottleneck. A joint active-constraint step still needs measured
derivative cost and local-model accuracy before it deserves deadline compute.

**Mathematical interpretation:** the resource is continuation time as well as
proposal count. Endpoints depend on points, Adam moments, ages, surviving
lineages and elapsed-time schedules. Extra probes can change the trajectory
without replacing a chain. Same seed and identical starts do not preserve an
unobserved no-intervention path; raw logging alone cannot identify that cause.

**ML interpretation:** the corpus contains useful donor endpoints, not returns
for unchosen actions. A trained dynamic allocator needs controlled branch
outcomes conditioned on state and remaining time. The existing sixteen-chain
policy is already dynamic; adding a learned router from a few observed winners
would be an unvalidated modeling choice. No such model is deadline-ready.

The September 27 personas correctly separated local mechanism from endpoint
effect and recommended S-plus-power as an interaction test. Sunday and night
now answer several of those variants negatively. Repeating that recommendation
unchanged would fail to learn from the intervening experiments.

## Priorities for the next three lanes

1. **Broader complete N/S comparison.** Freeze outcome-blind public topology
   draws, optimizer seeds and runtime before scoring. Do not filter by the old
   1–8 power implementation limit or donor-history novelty. Report structural
   overlap and coverage separately. This most directly changes which existing
   complete policy deserves H100 qualification and the submission decision.
2. **One full C/R/U allocation experiment.** Use the exact definitions above,
   one prechosen context and nominal four-hour schedules. No short loss veto.
   This answers the missing horizon question; a one-case winner cannot earn
   submission promotion. Wider C/R/U work is an explicit exploration preference,
   not justified by the tiny old early advantage over random allocation.
3. **Mechanism-led continuation work after a specific profile finding.** A
   common-state parent/child continuation contrast could separate immediate
   power gain from earned downstream benefit; a population/depth intervention
   could test whether early elimination removes late improvers. Both require
   faithful state and charged-time definitions. Do not launch another optimizer
   name or raise an unused cap simply because cleanup now permits it.

The user subsequently preferred maximizing the chance of a submission improvement,
accepting narrower evidence. Under that preference, fifteen full arms can cover
S/N on three contexts, C/R/U on the first two, and S/N plus the chosen allocation
policy on the first context with a second optimizer seed: 60 scored GPU-hours,
three lanes. This supplies eight baseline arms and seven allocation-policy arms.
The alternative of twelve S/N arms on six contexts plus one C/R/U triplet would
give broader baseline evidence but much less opportunity to qualify a new policy.

A predeclared dynamic choice lets the final challenger W be the best complete
C/R/U mean on the first two contexts, with exact ties resolved R, then C, then U.
The campaign-local [selector](../../lab/deadline_panel/selection.py) implements
this rule and rejects missing, failed, mismatched or short-prefix records. It
requires all six arms before choosing W, leaves raw evidence unchanged and
does not inspect an intermediate loss. Its completion check applies to these
continuous full-budget policies, not to generic validity of an early-returning
optimizer. Retention must verify executed source and raw endpoint reconstruction
before invoking the selector; this small decision function does not replay raw
curves or verify source archives. Freeze the decision before the repeat. This tests an executable
policy; it creates selection bias that the
repeat on a reused topology does not erase. Compare allocation candidates with
S/N on their **common two contexts**; report the broader three-context S/N
contrast separately. Average repeats within topology before averaging topologies.
Do not compare a two-context candidate mean with a three-context baseline mean,
drop its losing repeat or infer its unmeasured third-context score.

No universal .01, win-count or maximum-harm veto follows from the scoring rule.
Report signed mean effects, influential-case sensitivity and repeat behavior;
any practical margin is an explicit decision preference. An R/U win over C can
change the selected complete policy without proving why its allocator won.
H100 qualification of the selected candidate and S/N on two contexts adds
transfer evidence, not reliable hidden-score prediction. Queue, warmup,
finalization and package checks need separate time; this recommendation grants
no resource or upload authority.

Cleanup makes alternate coordinates, populations, initializers and precision
easier to express without inheriting unrelated campaign gates. It changes the
cost of asking a question, not the expected performance of its answer. Current
evidence supports using that freedom first to repair comparator coverage and
test a clearly defined missing horizon. No cloud or simulator run was needed
for this review. All local Markdown targets resolve; the parent review owns the
required repository audit for the combined changes.
