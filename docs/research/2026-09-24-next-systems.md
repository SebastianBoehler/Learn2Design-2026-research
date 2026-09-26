# Next systems review: preserve useful proposal origins, measure the real tradeoff

September 24, 2026. Research only; no simulator calls, cloud access, frozen-source
edits or new launch authority. Read current STATUS, contracts, research guide,
flight results and [full-retention receipt](evidence/2026-09-24-full-retention.json).
Inspected every evaluation shard from all12 DE/COUPLING/JOINT science arms, their
selection/birth snapshots, and U's retained proposal/handoff/selected-start arrays.
Independent calculations and analysis code are under ignored
`run_data/next-systems-20260924/`. These are array analyses, not new GPU timings.
All retained arrays are verified; strict Mac transition replay remains qualified
by the receipt. No absent U refinement-coordinate history is reconstructed.

## Main finding: selection destroys proposal ancestry, but concentration can also win

U evaluates8,192 fixed Gaussian proposals around four fixed centers chosen from
the native screen. Its sigma is .4 in the stored search coordinates. It globally
keeps the best1,024 raw-merit points from9,216, then selects16 starts by the native
farthest-point procedure inside the top64. Thus8,192 proposals do not imply eight
thousand meaningfully represented basins. Raw source/array evidence:

| Case | Native points in1,024 handoff | Proposal counts by center0–3 | Selected center counts | Four-hour U |
|---|---:|---|---|---:|
| 423 | 3 | 935,0,0,86 | 16,0,0,0 | -.206510 |
| 424 | 34 | 954,0,6,30 | 16,0,0,0 | .187245 |
| 425 | 24 | 350,21,29,600 | 6,0,1,9 | -.032796 |
| 426 | 5 | 1019,0,0,0 | 16,0,0,0 | .404380 |

No original native-screen point survives into any of these four16-start sets.
This concentration is measured. Its causal responsibility for426's failure is
not: the excellent423 result has the same selected-center concentration. A useful
next test asks whether preserving origins reduces harm while retaining enough
refinement capacity in the lucky basin. A quota is a hypothesis, not a theorem
that more diversity improves finite-budget optimization.

U425 spends886.32s proposing; U426 spends904.55s. Their best feasible raw screen
losses improve4.293562→3.989347 and2.752207→2.264864 respectively. The better absolute
426 starting loss and larger raw improvement still lead to a worse endpoint.
Ranking initial merit cannot establish downstream refinement value.

The current controls matter: on425 S=.000662, N=.185342 and U=-.032796; on426
S=.282620, N=.159484 and U=.404380. S wins the two-case mean, while N wins426.
A new method must be reported against both S and U, with N retained as a strong
alternative. These four cases are now development cases, not fresh confirmation.

## What the failed policies actually tested

**DE:** Across423–426,42/48/47/46 generations repeatedly create zero-memory children,
relax for128 updates, and select evaluated child states. Median archived parent
coordinate ages across these selections are105/109/110/102.5 updates. The first
10 generations replace94/87/81/88 of160 possible slots; the last10 replace only
21/14/22/24. This is repeated short refinement followed by one protected final
hour, not four hours of maturation for each retained lineage. Parameter inheritance
can accumulate useful progress despite reset age; the age statistic is not proof
that all learning was discarded.

The10th/50th/90th percentiles of birth displacement RMS are all1.0 on every case:
the hard cap is active almost everywhere. Median fraction of displacement squared
norm on coordinates with absolute logit above10 is59%/50%/39%/44%. The median actual
normalized-coordinate RMS move is only .052/.060/.063/.066. Raw logit displacement
is a poor proxy for physical movement near sigmoid saturation. These observations
motivate a chart/scale control before interpreting this as a verdict on general DE.
They do not prove those saturated coordinates should move or that larger moves help.

**COUPLING:** Hourly feasible fractions on423 are .727/.736/.841/.893; the best
feasible points within those hours improve2.3396→1.3755→.1912→.1625. On426 the
analogous within-hour minima are2.0867→1.3952→.4269→.4147. Constraint satisfaction
and successful widening occur without sufficient endpoint quality. Both continue
improving late; the policy's poor first half is not a legitimate short-run kill.
The retained native-logit gradients are not its transformed internal gradients;
do not call their norms evidence that the transformed optimizer is mis-scaled.

**JOINT:** On425 the feasible fraction is only .517/.549 in hours2/3, but on424
it remains about .76 late while the endpoint stays .4064. A feasibility-only
explanation cannot cover both. JOINT changed donor representation, initial selection,
beta2 to .999, clipping and management together. Its failure does not isolate the
joint prior. Its hour4 minimum can exceed its hour3 minimum; this is an instantaneous
window statistic, not a worsening best-so-far score.

DE/COUPLING used .9/.99 NumPy Adam with added noise. The actual N/U/S baked source
and retained phase logs show zero additive noise. JOINT is quiet but uses unclipped
gradients and .999. These are legitimate complete-policy comparisons but not matched
optimizer-component experiments. Keep the proven native executor in the next proposal
experiment to avoid repeating that attribution ambiguity.

For the new cases, candidates perform roughly4–4.4% fewer evaluations than N.
This cannot uniquely explain their large endpoint deficits; there is no HLO,
occupancy or bandwidth profile demonstrating a kernel bottleneck. A higher count
is not a useful-progress guarantee. All candidate batching remains fixed gradient4.

## Candidate A — origin-stratified fixed proposals (priority)

**Question.** Does raw-merit truncation discard necessary alternatives? Competing
explanations: center0 is truly best and quota wastes trajectories; the proposal
clock delays useful refinement; or native kicks/selection later erase protection.

**Exact complete recipe.** Preserve native1,024 screening candidates, exact four
center identities, sigma .4, four64×32 proposal streams, proposal seed separation,
public evaluation calls and all8,192 U proposals. Do not adapt proposal centers or
scales from the target's results. All these calls remain scored.

Construct a1,024-point reserve with256 native-screen points and192 from each of
four proposal origins, ranked by the existing finite merit with stable index ties.
Select initial16 as four native starts plus three per proposal origin. Within each
origin use the existing native selector: top64 by merit, best point first, then
greedy farthest-point until that origin's quota is filled. Source inspection confirms
baked `screen_fp=''`: its actual metric divides C differences by public physical
bound widths although C stores native logits. Preserve that existing metric here;
silently changing to sigmoid-space or fingerprints would add another intervention. Preserve provenance through deduplication by exact vector; insufficient
unique finite candidates is an explicit mechanics failure, never a silent quota
transfer. Interleave selected origins by a fixed round-robin order; do not tune
slot assignment to the case.

Continue the exact native U local executor through14,400 scored seconds: same
clipping, .9/.99 moments, zero additive noise, global correction clock, learning-rate
schedule, kick times and within-deme selection. Its later candidate reservoir is
the stratified1,024 pool. Do not claim that this initial quota permanently protects
four origins after kicks or cloning. Instrument lineage/source IDs and inheritance
so later loss of origins is observable, with evaluated-state memories retained.

**Cost.** Same initial9,216 evaluations and ordinary warmups as U; slightly more
host-side selection over fixed subsets. No extra derivative transform or custom
compilation. Retain exact timing of screening, selection, refinement and persistence.
Record all refinement vectors/gradients here: U's earlier missing paths prevent
causal recovery from final loss alone.

**Signature.** At initialization the measured quota must hold; afterward inspect
source survival, each source's best feasible continuation, and incumbent origin.
The desired result is less426 harm while retaining substantial423/425 gains.
If recovered sources are quickly erased by native management, the start quota
activated but its intended persistence mechanism did not. If they persist and the
four-hour mean/harm worsen, the actual allocation tradeoff loses on these cases.

**Causal follow-up.** A2×2 contrast separately toggles start quotas and stratified
kick reservoir while keeping generated points/executor fixed. The combined policy
comparison alone cannot identify which contributed. Compare to S afterward, rather
than silently changing correction clocks in this first contrast. Learn origin
quotas later only from randomized full-horizon continuation outcomes, not raw loss
or four topology labels.

## Candidate B — fixed proposals selected after measured local continuation

**Question.** Raw merit may rank starts oppositely to refinement value. Replace the
selection target, not the online proposal distribution. DE's short lifetime and
COUPLING's late recovery warn that a short continuation is an imperfect predictor;
this policy is an explicit finite-budget gamble, evaluated only at four hours.

**Exact complete recipe.** Generate/evaluate the same U9,216 points and preserve
all provenance. Nominate64 candidates:16 native,12 per proposal origin, using the
same within-origin top64/farthest-point selector as A. Give every nominee64 exact,
clipped, quiet .9/.99 Adam updates, in deterministic round-robin gradient4 batches;
never prune before its allotted updates. Score its initial and last updated states
and archive the full best evaluated state. These4,160 gradient evaluations are
additional scored work, not free pretraining or warmup. Rates use the same global
14,400-second clock throughout.

Select16 survivors with four native and three per proposal origin by their best
feasible continuation loss (finite penalty when infeasible), stable origin/index
ties. Restore the parameters and moments from the same evaluated state. Continue
quiet .9/.99 Adam with proper per-lineage ages and the native global rate schedule
through14,400s; no later pruning, cloning or kicks. This complete policy intentionally
trades proposal screening and management for persistent maturation. It is not the
native U policy with only one component changed.

**Cost/signature.** The incremental4,160 gradient points would cost roughly several
minutes at observed overall point rates; measure it, rather than treating values
and gradients as equally costly. No dense Hessian, GP fit, compilation of custom
Objective wrappers or repeated fitting is needed. Record how often continuation
ranking differs from raw ranking, winner ancestry and each survivor's entire curve.
Useful ranking changes without improved full-budget endpoints do not count as a win.
Full-budget failure with lost423/425 advantages would reject this configuration,
not all delayed selection or learned value estimators.

**Decisive ablation.** Keep the64 continuations and survivor quotas, but select by
original raw merit; this isolates whether the new ranking repays its cost. A second
comparison must restore the native executor to isolate the management change.
Continuation data from every nominee, including rejected ones, is an initial
training set for a continuation-value model;64-step labels still do not identify
four-hour counterfactual outcomes. Randomly retained long continuations are needed.

## Concrete three-lane window

My first scheduling suggestion was paired U/A replications on423/425/426 to
measure retention of known strong wins. The coordinator instead selected the
stronger prospective comparison Q/S/U on untouched427/428, with A named Q.
This improves the generalization evidence but does not directly test whether Q
preserves the423 win; retain that as an unanswered robustness question.

Six full arms fit two4h35 allocations per lane:9h10 plus setup/probes/queue margin,
realistically10–12h. They cannot fit an8h wall-clock promise with overhead.
The selected future protocol uses rotated lane order:

| Lane | First full arm | Second full arm |
|---|---|---|
| 1 | Q427 | U428 |
| 2 | S427 | Q428 |
| 3 | U427 | S428 |

Match per-case base, optimizer/proposal seeds, runtime and horizon. Do not cancel
second-wave arms based on a short prefix. Preflight may fail for wrong quotas,
illegal lifecycle calls, nonfinite state, incorrect memory restoration, OOM or
excessive setup; retain every invalid attempt. Report exact-topology/declared-lineage
exclusion without claiming certified graph-equivalence closure.

Prospective continuation thresholds I recommend are mean Q−U and Q−S both ≤−.01,
with worst harm against either comparator ≤.03; freeze the coordinator's actual
rule before results. These are engineering thresholds, not confidence intervals.
The six-arm `protocol.compare` reports effects and explicitly leaves promotion
unauthorized. Passing two cases motivates wider replication; it is neither a
submission replacement nor a rank prediction. Candidate B remains a separately
approved experiment, not automatic schedule expansion.

Local implementation is now `lab/next_search/{selection,policy}.py`. Q's
`quota-selection.npz` preserves source row indices, selected/reserve origin labels,
actual merits and selected positions inside the reserve. Admission checks the
native C/merit/fingerprint arrays unchanged before accepting those positions.
Q/U acquisition-equivalence tests confirm identical8,192 proposed vectors and
scored arrays. N/U/S retain the existing control builder. Every method now records
actual evaluated coordinates, gradients and aux at wave1 and every50 waves, with
counter/timestamp checks and measured recording cost. These sparse snapshots aid
trajectory diagnosis but cannot reconstruct every intervening replacement lineage.
15 local tests pass; no new simulator or GPU performance measurement was made.

## Challenge hints and literature scope

The live [organizer README](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/README.md)
was checked September24. It explicitly frames hidden-topology, compute-budget
performance, encourages population batching and use of the public design corpus,
and makes gradients/Hessians available. These support efficient proposal learning
and batching, not a requirement to learn a surrogate or replace the simulator.
The local submission contract also permits public-context initialization before
logging; target scoring and custom raw-callable compilation remain timed. H10080GB
may permit different batch tradeoffs than A10040GB; no transfer gain is established.

Read the original authenticated19-page [Storn–Price1997 paper](https://doi.org/10.1023/A:1008202821328),
sections2 and4, retained in `run_data/literature-next-20260924/`. Its basic rule uses
population differences, crossover and direct greedy target–trial comparison.
The flight arm adds hard RMS clipping,128-step local refinement, noisy updates,
and a final phase. The paper's empirical population-size guidance is5D–10D,
whereas ours uses16 for194-dimensional cases. This neither licenses a1,000-agent
GPU launch nor proves why our hybrid failed. It makes clear that the experiment
was one small-population capped memetic variant, not a reproduction or rejection
of the original algorithm family. Literature depth here is those methods/control
sections, not a new validation of every benchmark claim or supplement.
