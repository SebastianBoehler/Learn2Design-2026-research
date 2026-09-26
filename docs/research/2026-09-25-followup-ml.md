# September 25 ML and optimization review: delayed return, lineage, and allocation

Independent read-only review of NEXT-WAVE-001, its three mechanics pilots, the
earlier 423/425/426 panels, and primary optimization papers. The [frozen
protocol](../../lab/next_wave/preregistration.md), [deployment](../../run_data/next-wave/deployment.json),
[retained arms](../../run_data/next-wave/retained-20260925/arms), and per-arm
`run_data/next-wave/retention-arm-*.json` receipts identify the source, jobs and
validated raw. I read all six `result.json` and full `curve.json` files and
selected portfolio, telemetry, and auxiliary arrays. The source-bound validator
had already passed for all arms in the retention receipts. An independent local
rerun stopped before policy checks because this shell's Python lacks JAX; do not
describe this review as a new complete validator pass. No cloud or Objective
calls, frozen-source changes, or submission changes were made.

## Decision from complete four-hour arms

Loss is best physically feasible Objective loss by 14,400 scored seconds;
lower is better. Retained controls are full A100 runs on the same public cases,
not simultaneous repeats. The pilots reached only 2,400 seconds and establish
operator activation, not four-hour value.

| Case | New result | Strongest retained complete reference | Difference |
|---|---:|---:|---:|
| 426 C update cooling | 0.405152 | N 0.159484 | +0.245668 |
| 426 P contemporary portfolio | 0.375429 | N 0.159484 | +0.215945 |
| 426 U contemporary fixed | 0.277578 | N 0.159484 | +0.118094 |
| 425 C update cooling | 0.174532 | U -0.032796 | +0.207328 |
| 425 L Lookahead | 0.410890 | U -0.032796 | +0.443686 |
| 425 R routing | 0.181265 | U -0.032796 | +0.214061 |

C and R narrowly improve the historical N425 0.185342 by 0.010810 and
0.004077, but both lose materially to U425 and there is no contemporary N425
repeat. P426 0.375429 is its third observed endpoint after 0.154376 and
0.405114 on the same topology/base/seeds. That range alone defeats a promotion
claim based on the original 0.005108 lead over N. U426 improved from its
historical 0.404380 to 0.277578 without overtaking N; the repeat is evidence
of endpoint sensitivity, not a new-method gain. The older three-case complete
means remain P 0.155080, M 0.089729, T 0.345452, N 0.233836, and U
0.055025. S lacks a 423 result, so no S three-case mean exists. For 423,
P's -0.253365 versus U's -0.206510 is a real one-run 0.046855 gain, still
small beside the demonstrated P426 0.250738 repeat displacement.

## What the new raw resolves

**Acquisition.** C and P on 426 have array-identical 1,024 native screens,
8,192 proposals, and 16 admitted starts: eight native and eight from proposal
island 0. Both spend about 900 scored seconds on proposals before the main
population. Their different endpoints therefore do not come from proposal
generation or admission on this case. C425 admits eight native and eight
proposal starts (six island 3, one each islands 0 and 2). The earlier Q/U
comparison also had identical candidate pools but different admitted starts;
Q's quota lost to the best retained control on each of 423/425/426. Source
breadth is a costed intervention, not a free robustness mechanism.

**Lineage and continuation.** The latest P426 incumbent is **original native
lineage 4**, slot 4, first reaching its final 0.375429 at 7,954.7 scored
seconds. The earlier P426 0.154376 winner came from a donor restart in the
proposal partition near the deadline; the 0.405114 repeat selected a different
donor trajectory. C426's 0.405152 incumbent is proposal-partition lineage 41
at 14,000.9 seconds. C425's 0.174532 incumbent is native-partition lineage
31 at 14,142.2 seconds. The label of a protected partition is not the ancestry
of a late donor; follow parent IDs through restart and selection events before
assigning a gain to initial proposals.

The full curves retain late reversals. U426's incumbent at 1/2/3/4 hours was
0.413896/0.406891/0.307963/0.277578. C425 went from 0.417731 at two hours
to 0.174532 at four. Yet P426 was already at its final 0.375429 by 2h13m and
then stalled. M425's advantage over P425 predates the first moment-retention
event, and T's much earlier continuation did not win at four hours. An early
rank or raw update count is therefore a poor stand-in for the endpoint in
these observations. They do not prove that every late starter deserves equal
funding.

**Operator activation versus value.** The C426 pilot recorded 783 update-index
steps; L425's pilot recorded 4,256 interpolated slots; R425's pilot installed
four feasible children. Full C426 and C425 logged 7,475 and 7,778 evaluated
waves. Full L425 logged 26,400 interpolated slots and 8,258 waves, yet finished
0.443686 above U425. These traces establish execution, not an optimizer
benefit. A matched S425 Lookahead parent and an N425 routing parent would be
needed for local operator attribution; beating only a weaker historical parent
would still not beat the U425 frontier.

**Coverage.** The new aux capture includes evaluated `x`, gradient, loss,
feasibility, penalty, sensitivity, grouped powers, signed headroom and
thresholds, at the first/every hundredth gradient call and feasible
improvements. The P/C telemetry adds sampled 16-slot states, optimizer moments,
ages, lineage, decision events, and the actual incumbent; full Objective
curves preserve every scored loss/feasibility observation. This suffices to
verify admitted starts, winner lineage, broad physical co-variation, and
whole-policy endpoints. It does not reveal the unchosen four-hour futures of
rejected candidates, nor reconstruct every update between sparse snapshots.
If a new allocation policy is tested, add a *future-only* compact per-event
ticket with parent lineage, chosen/rejected action, matching state hash, scored
time and subsequent measured return. Keep it within already charged calls;
do not infer a counterfactual return from a trace of only chosen actions.

## Primary papers and the limits of transfer

- Li et al., [*Hyperband*, published JMLR 18 (2018), 52-page full text](https://www.jmlr.org/papers/volume18/16-558/16-558.pdf),
  Sections 3.1–3.2 read September 25. Its exact mechanism varies the initial
  number of candidates and resource per candidate across brackets, then uses
  successive halving within each bracket. This is relevant to allocating scarce
  continuation, not evidence that early feasible loss is a reliable elimination
  signal here. A competing explanation for our late gains is a rare donor
  arrival or optimizer-state branch, not a slow version of one fixed trajectory.
  A tested allocation policy should report the fraction of final winning
  lineages it would have discarded at each proposed cutoff, plus a genuine
  full-budget endpoint against U425/N426. The paper's own guarantees and
  empirical speedups concern its stated configuration and resource model,
  not our timed, interacting 16-chain optical search.
- Zhang et al., [*Lookahead Optimizer*, NeurIPS 2019 proceedings full text](https://papers.nips.cc/paper_files/paper/2019/file/90fd4f88f588ae64038134f1eeaa023f-Paper.pdf),
  Algorithm 1 and Section 2 read September 25. The slow point interpolates
  toward the fast point every `k` inner updates, then resets the fast point;
  the paper analyzes smoothing in its optimization setting. L425 did execute
  this style of interpolation, but the endpoint loss rejects this particular
  `k=5`, `alpha=0.5` full policy on 425. A competing explanation is altered
  restart/constraint interaction rather than insufficient smoothing. The raw
  signature for a useful variant would be lower within-lineage oscillation
  **and** earlier feasible improvements that survive to a better four-hour
  result than both a matched S425 run and retained U425. Neither follows from
  the paper or from interpolation count alone.

## Candidate contrasts for the coordinating campaign

1. **Strong anchor and variability:** repeat the strongest relevant complete
   reference under the new capture schedule, prioritizing N426 when testing a
   426 candidate or U425 for a 425 candidate. Keep its full 14,400-second
   clock. A small apparent gain against only the old run, or one smaller than
   contemporary run spread, changes no promotion decision. This is a full
   endpoint anchor, not a new algorithm.
2. **Faithful donor tickets:** in the existing P family, preregister every
   other donor insertion as an exact retrieved donor rather than the usual
   0.7-scale perturbed transplant, keyed by insertion ordinal. Consume the
   same random draw to avoid shifting all later RNG by construction. Existing
   donor 723 had very different birth coordinates and outcomes across P/M/T;
   this tests whether large birth perturbations destroy some useful transfer.
   Preserve P's slots, clocks, capture, and 14,400-second budget; compare to a
   contemporary P parent on 423 plus an adverse case such as 425 or 426.
   Record exact birth coordinates, donor ID, slot/age, first 1/32/256-update
   feasible returns and final lineage. The mechanism fails if faithful births
   do not improve those measured returns; the *policy* fails if its full
   endpoint does not beat U423/U425 or N426 as applicable. Selection and clock
   divergence can still confound a single paired run.
3. **Delayed-return allocation, only with a matched information control:**
   choose candidates by a preregistered number of actual Objective gradient
   updates, restore matching optimizer state, then fund the same 16 slots to
   four hours. The earlier 32-update REFINE426 changed six of the top-16
   initial-merit admissions but finished 0.287717, above N426 0.159484;
   simply repeating 32 updates has weak support. A useful new version must
   change the delayed-return question (for example, preserve a few long-tail
   tickets through a predeclared later selection) and compare with a control
   that spends identical acquisition updates but ranks by initial merit.
   Its raw falsifier is that protected late tickets show different initial
   ranking but fail to supply four-hour feasible gains after acquisition cost.
   Do not claim learned continuation value from observational selected paths.

Use 423/425/426 only for development. A positive development contrast should
be repeated before freezing one policy for untouched 427/428; H100 transfer and
ten hidden topologies remain unmeasured. Neither a three-case mean, a pilot,
nor a striking lineage picture is a substitute for that gate.
