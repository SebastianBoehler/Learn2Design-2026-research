# A global search that needs no donor library: reads, literature map and a proposal (Dec 12, 2026; tag `transfer`)

Scope: the first donor-free 4-h runs (b173 r4-c1, r4-c2; b178 h7-c1 to h7-c3, 192 uniform starts each), the matching
donor runs (b163 r4-c1, r4-c2), the [theory note](2026-12-12-valley-theory-fable.md), a literature pass, and the
exchange on the [board](2026-12-12-global-search-board.md). Code: `lab/valley_next/transfer/`. Data (`D/` below):
`.journal/day-review-20261011/fused2/valley-20261212/transfer/`. Nothing here used a cluster. One CPU evaluation of
288 saved designs was run (`ports.py`); everything else reads saved logs. Every number is labelled **measured**
(with its file), **cited** or **estimated**. Five uniform runs on five topologies are a small sample; the reads
below are effect sizes from that sample, not population estimates.

![Staircase, radius cut and inherited level](../../.journal/day-review-20261011/fused2/valley-20261212/transfer/fig-staircase.png)

## Summary

1. **Donor-free lanes descend a staircase.** The uniform lanes funded to 2,000 queries sit on a shelf near +0.4.
   Some step later to about +0.1, to about 0 and below. Steps are sudden and rare (Fig. a).
2. **The trust radius says whether a lane can still step.** After a 2,000-query window with a median radius below
   1e-4, no lane in seven runs gained 0.02 again. Such windows take 26–69 % of a uniform run's queries (Fig. b).
3. **The level a lane has reached is inherited** (Fig. c), so the budget should follow live, low lanes.
4. **What a donor hands over is mostly a pattern of box faces.** About 80 % of a donor start's reflectivities,
   masses and lengths sit on a bound, and 71–91 % of the coordinates on a bound in the lane's best design were on
   that bound in the donor. Donor lanes release bounds. Uniform lanes have to acquire them and do so slowly.
5. **Proposal: boundary-first search.** Start lanes on faces of the box, with the side of each coordinate taken
   from the run's own first-cut rejects, and let VALLEY release them; retire lanes on a frozen radius; split live
   low lanes if a sibling test supports it. The first part can be read after 30–32 GPU minutes per case (estimated).
   Alternates: continuation in the power limits, and a 10-frequency first stage.
6. **"Nature finds the minimum" holds for funnelled landscapes, and we find no common funnel in ours** (§3).
   Deeper uniform lanes are not closer to each other or to a donor optimum. The physical mechanisms that fit are
   those that get past arrest: nucleation on a boundary, growth from a seed, branching populations. The proposal
   is their sum.

## 1. What the logs show

All **measured**. Loss means best feasible loss of a lane. Levels: "+0.4 shelf" is +0.25 to +0.5, "+0.1 shelf"
+0.05 to +0.25, "low" −0.3 to +0.05, "deep" below −0.3. These bins describe the shelves seen in Fig. a; they are
not thresholds of the method.

**Staircase** (`staircase.py`, `D/staircase.json`). At 2,000 queries the 48 funded uniform lanes have a median of
+0.37 to +0.42 in all five runs, and 0, 0, 0, 1, 0 of them are below 0. The donor runs have 48 and 48 below 0 at
the same point, and 25 and 28 already at 500 queries, when all 192 lanes are still funded: the gap exists before
the first cut. Later, 21 windows of 2,000 queries show a gain of 0.1 or more in the uniform runs: 14 start at
4,000–6,000 queries and 6 after 16,000. The largest is 0.45 (b173 r4-c2, lane 16, at 18k–20k queries).

**Radius** (`staircase.py`, `retire.py`, `D/retire.json`). Windows of 2,000 queries from query 4,000 on, grouped
by the lane's median radius in the window before, uniform runs: at 1e-2 and above, 25 % of 279 windows gain 0.02
or more; between 1e-3 and 1e-2, 2.4 % of 413; between 1e-4 and 1e-3, 0.4 % of 567; below 1e-4, 0 of 2,035 (72
lanes). Counting lanes instead of windows: a rule that retires a lane after its first window below 1e-4
retires 72 uniform lanes and 33 donor lanes. None gains 0.02 afterwards (largest later gain 0.015). The run's
best would move by 0.0001 to 0.014. The rule frees 31–74 % of a uniform run's queries and 54–57 % of a donor
run's. With lane age and level held fixed the cut remains (for example low lanes at 16k–32k queries: 0 of 63 frozen
windows gain 0.02 against 6 of 91 live ones). Live lanes also slow with age: 17–50 % of live windows gain 0.02 at
4k–8k queries and 0–7 % after 16k. The 72 uniform lanes that froze did so after a median of 20k queries (quartiles
12k and 32k).

**Inheritance** (`D/staircase.json`). Of the lanes funded to 16k queries, those on the +0.4 shelf at 4,000 queries
end below 0 in 1 of 19 cases, those on the +0.1 shelf in 12 of 39, those already low in 12 of 14.

**Ports** (`ports.py`, `D/ports-*.json`, CPU difo). Over the 96 lanes with 1,000 or more queries the loss has a
rank correlation of −0.74 (b173 r4-c1) and −0.79 (r4-c2) with the number of ports at their power limit. Lanes above
+0.5 hold a median of 0 ports at the limit, lanes on the +0.4 shelf 5–8, deep lanes 10–13. The first shelf is
where a lane first meets the power limits. Below it the count does not separate the levels.

**Faces** (`boxfaces.py`, `inherit.py`, `D/boxfaces.json`, `D/inherit.json`). A coordinate is on a face when its
normalised value (log scale for mass and length) is within 0.01 of 0 or 1. Donor starts, rebuilt from lib-v6 with
lineage and hash checked: 80 % of reflectivities (32 % at 0, 48 % at 1), 78–80 % of masses (12 % at 10 g, 66 % at
200 kg) and 84–87 % of lengths on a face. A uniform start has 1.9 % of reflectivities, 9.4 % of masses and 10.0 %
of lengths there ([gpt], **measured**, board). In the best designs of the 24 donor lanes funded past 4,000
queries, 86–87 % of the masses on a face, 90–91 % of the lengths and 71–72 % of the reflectivities were on that
face at the start. The lanes release almost every reflectivity at 0 (32 % to 2–3 %) and keep those at 1 (48 % to
46–47 %). Uniform lanes on the +0.4 shelf reach 28–35 % of masses at 200 kg and 30–35 % of reflectivities above
0.99; the few deep uniform lanes 35–53 % and 37–50 %; deep donor lanes 66–69 % and 45–46 %.

**Reading.** The donor's contribution is largely discrete: which mirrors are closed, which masses are heavy, which
arms are long. VALLEY releases a wrong face easily, because a face is a stationary point of the sin² chart and a
wrong one is a saddle that the |Λ| step leaves. Acquiring a face from the interior is the slow part, and the lane
meets the power limits and stalls on a shelf before it gets there. The phases are not the slow part: donor starts
arrive with a median loss of +8.5, worse than uniform starts (+7.2 to +7.5; first logged query of each lane), and
25–28 of 192 are below 0 after 500 queries (**measured**). The physical prior worth learning online is therefore the face pattern, not the resonance
conditions, which VALLEY finds within hundreds of queries once the faces are right.

## 2. Literature map

One line per family: the idea, and how it fits a landscape with stiffness above 15 decades whose optima sit on
box faces and power limits. "T5" is the test table (§5) of the theory note. Citations are in §9.

| Method | Idea | Fit here |
|---|---|---|
| Random multistart with a local solver [Kre25, Rau13, Vil19] | many starts, keep the best | The organisers' method and our baseline; reference practice on stiff kinetic models. 0–1 of 48 lanes below 0 at 2,000 queries. |
| MLSL, GLOBAL, APOSMM [Rin87, Cse08, Lar18] | cluster samples so each basin is searched once | Saves repeats. No two of 96 lanes reach the same optimum (T5), so there is nothing to save. |
| Scatter search eSS [Ege10], cut-and-splice genetic algorithm [Dea95] | recombine elite optima or substructures, then relax | Best hybrid on stiff kinetic benchmarks [Vil19]. Needs a splice; recombining face patterns is the generic form (§4, generation 2). |
| Basin hopping, MC-minimisation, monotonic and population variants, minima hopping [Li87, Wal97, Lea00, Add11, Gro07, Goe04] | kick a minimum, relax, accept if lower | Needs a funnel (§3). Kicks of 0.1–1 chart units destroy a design and flat kicks return (T5). A relaxation costs a lane's life, about 20k queries. The dissimilarity rule of [Gro07] is our family cap. |
| Double funnel of LJ38, disconnectivity graphs [Doy99, Bec97, Wal03] | wide funnel to the wrong minimum | The picture of our shelves: wide catchment at +0.4, narrow deep class. Use the graphs for reporting. |
| Eigenvector following, dimer, ART; nudged elastic band, string, mode connectivity [Cer81, Hen99, Bar96, Hen00, E02, Gar18, Dra18] | leave a minimum through a saddle; path between two states | Tested: loss rises along every negative-curvature arc on the active limits (T5); the optima are kinks. Paths are a diagnostic of barriers, not a search. |
| Tunnelling, filled functions, stochastic tunnelling, metadynamics [Lev85, Ge90, Wen99, Lai02] | deform the objective to remove or fill found minima | Poles on a stiff objective corrupt the curvature model, and found minima are not near better ones (§3). Metadynamics needs a low-dimensional variable; the face pattern could serve later. |
| Deflation, deflated barrier [Far15, Pap21] | find further KKT solutions from the same start | Built for bound-constrained design, but our lanes never repeat a solution, and it needs Newton on a nonsmooth KKT system. |
| Gaussian homotopy, graduated optimisation, diffusion-equation method, local entropy [Mob15, Haz16, Iwa22, Pie89, Cha17] | smooth the objective (heat equation), track the minimiser | A smoothing width that spans shelves is far wider than a valley, so the smoothed function is the penalty. The smoothed minimum follows wide basins and need not lead back to the deep one [Wal99]. |
| Penalisation and projection continuation [Sig98, Sto01, Mol18]; interior methods [For02] | relax the constraint that forces a design to its bounds, then tighten; approach the active set from inside | The standard global heuristic of topology and photonic design. Our analogue is alternate A1; the release path of §1 is the interior idea applied to the box. The path can jump [Sto01]. |
| MG/OPT, recursive trust region, model management [Nas00, Gra08, Ale98] | step on the coarse model after a first-order correction | The legitimate way to use the 10-frequency grid inside a lane: the correction removes the offset optimum. Valid over a valley width only, so early stage. |
| Hyperband, ASHA, multi-fidelity BO [Li18, Li20, Kan17, Peh18] | spend cheap fidelity on many arms | The probe stage (alternate A2). Rank at 2,000 queries separates few lanes (§1). |
| DIRECT, MCS; TuRBO, SCBO, high-dimensional BO, BO with gradients [Jon93, Huy99, Eri19, Eri21, Hva24, Wu17] | partition the box; Gaussian-process surrogate in trust regions | 2^191 corners. Surrogates are built for thousands of evaluations; we have two million with gradients, and start-space surrogates fail (T5). |
| MAP-Elites, CVT, differentiable QD, novelty [Mou15, Vas18, Fon21, Leh11] | keep the best design per behaviour niche | Diversity is not what is missing: no two lanes share an active-limit pattern. Useful as a family cap. |
| Simulated annealing, parallel tempering, annealed Langevin [Kir83, Swe86, Huk96, Ear05, Son19, Rag17] | cross barriers by temperature | Explicit Langevin is unstable at curvature 1e10 for the reason Adam is (theory note §2). Mixing time grows exponentially with barrier over temperature [Haj88]. |
| SVGD, consensus-based optimisation [Liu16, Pin17] | interacting particles | Kernels degenerate with 40 flat directions. Consensus pulls particles to one point; the optima are many distinct vertices. |
| Go with the winners, multilevel splitting, forward flux sampling, population annealing, SMC, nested sampling, PBT [Ald94, Cer07, All05, All09, Huk03, Mac10, Mac11, Del06, Ski06, Par10, Jad17] | clone trajectories that progress, drop those that do not | Needs random trajectories (lanes separate after 40 queries) and an inherited level (§1). Part 3 of §4. |
| Restart theory [Lub93, Gom00] | cut off heavy-tailed runs | Supports the retire rule. |
| Needle optimisation [Tik96] | coatings sit on faces (zero layers); a first-order test picks the face to release | Direct optical precedent for searching from the faces. |
| Manifold boundaries of sloppy models [Tra11, Tra14] | best fits of sloppy models lie on boundaries where parameters reach limits | Predicts optima on faces for any problem with our kind of spectrum. Supports transfer of part 1. |
| CMA-ES, cross-entropy [Han01, Rub99, Kro06] | learn a search distribution | Fails on start coordinates (T5). On face bits it is the natural second generation. |
| GLOnet; Boltzmann generators, learned optimisers [Jia19, Noe19, Met22] | train a generator online with adjoint gradients; amortise over a problem family | GLOnet is library-free but trains by Adam through the device and inherits Adam's limit here. The others need training data per family. |
| Digital discovery of detectors [Kre25, Kli26] | UIFO, random starts, gradient descent, a large campaign | The source of the public designs that the donor library refines. Donors are amortised multistart. |

## 3. Does nature find the minimum? Other fields, and a funnel test

The owner's hypothesis: nature relaxes to its lowest-energy state, so the best global search should follow the
physical laws of how energy behaves. We set what each field reports against our endpoints.

| Field | When the lowest state is reached | When it is not | What it corresponds to here |
|---|---|---|---|
| Statistical mechanics | cooling slower than the barriers allow [Kir83, Gem84] | glasses: the number of minima grows exponentially with size [Sti82, Deb01]; the annealing time grows exponentially with barrier depth [Haj88]; spin-glass ground states are NP-hard [Bar82, Aar05] | a lane is a relaxation; a frozen radius is the glass |
| Protein folding | evolved sequences have a funnel: a small bias per residue toward the native state removes Levinthal's search [Bry87, Zwa92, Bry95] | random heteropolymers are glassy; without a funnel, prediction borrows fragments, templates or a learned prior [Sim97, Jum21] | donors are templates |
| Crystallisation | a nucleus forms where the barrier is lowest, usually on a wall, and grows; a seed removes the barrier [Tur50] | Ostwald's rule: the system passes through metastable phases in turn [Ost97] | the staircase; donors are seeds; box faces are the wall |
| Quantum ground states | walkers diffuse and branch in imaginary time and the population decays onto the lowest state [And75, Fou01]; used as an optimiser [Fin94, Kad98, San02] | exponentially small gaps [Alt10]; the lowest state favours wide wells | branching is splitting; our "diffusion" is the lane's chaos |
| Evolution | populations climb in epochs: drift at one fitness level, then a rare portal to the next, with selection holding the population at the frontier [Huy96, Nim97, Nim00]; recombination [Hol92] | single adaptive walks stall on local peaks of rugged landscapes [Kau87] | the staircase; splitting; face-bit recombination |
| Optimisation, statistics | landscapes with a big valley: deeper optima lie closer together [Boe94, Mer00] | no method wins on all landscapes [Wol97] | the test below |

History runs the same way. Annealing came from metallurgy by way of the Metropolis sampler [Mtr53, Kir83], genetic
algorithms from evolution [Hol92], basin hopping from protein folding [Li87, Wal97], quantum annealing from
diffusion Monte Carlo [Fin94]. Each borrowed a mechanism together with its source system's kind of landscape.

**Funnel test** (`funnel.py`, `D/funnel.json`, **measured**, the 48 lanes funded to 2,000 queries of each run). In
normalised box coordinates the uniform runs show no funnel: the rank correlation of loss with distance to the
run's best lane is −0.10, −0.43, −0.13, −0.29, −0.45 (a funnel would be positive), and the deepest quarter of lanes
is 5–10 % farther apart than lanes on average (ratio 1.05–1.10; shuffled losses give 1.00 ± 0.02). Port-power
patterns agree (+0.14, +0.11; ratio 1.03, 1.00). In the pattern of box faces the correlation is +0.53, +0.15,
+0.06, +0.04, −0.14, and against the best donor lane on the same topology +0.49 and +0.41: uniform lanes are
deeper where their faces resemble the donor optimum's, which may reflect only how many faces they hold. Donor
lanes show a weak funnel in faces (+0.23, +0.36; deepest quarter 7–11 % closer together). This repeats the theory
note's result for donors (−0.02 in chart coordinates) on donor-free runs. [gpt] measured the same on lanes funded
to 16k against a separate donor run's winner (box −0.26 ± 0.08 over 7 runs) and showed that the negative sign is
radial: deep lanes sit farther from the centre of the box, and with that distance removed the correlation is
+0.01 ± 0.08. The supported statement is no evidence of a common funnel; many local funnels are not excluded.

**Entropy.** A uniform start puts one mass within 1 % of 200 kg with probability 0.094 and one reflectivity above
0.99 with 0.0095 (from the occupancies in §1). A design with 36 heavy masses and 24 closed mirrors, as the deep
donor designs have, then
occupies of order 1e-85 of the box (**estimated**, sites independent, one pattern; the set of starts from which
descent reaches a deep design is far larger and is not estimated by this). Relaxation does far better: 3–7 of 192
uniform lanes end below 0 (**measured**). A Gibbs sampler cold enough would favour the deep region; the open
question is whether anything mixes at that temperature within 2.2 million queries, and we have not measured
barrier heights (stiffness is a local curvature, not a barrier).

**Verdict.** The hypothesis holds where landscapes are funnelled, and we see no common funnel in the continuous
coordinates: many distinct optima, the deep ones no closer together, relaxations that arrest. Within our budget
this behaves like the regime in which nature makes glasses. The laws that help are the ones by which nature gets past arrest: nucleation on a boundary
and growth from a seed, and populations that branch and select. They give one algorithm: **nucleate, relax,
branch.** Start lanes on the faces of the box (the wall), with sides learned from the run's own first relaxations;
relax with the VALLEY step, a stable integrator for stiff systems; recognise arrest by the radius and stop paying
for it; branch the lanes still in motion at the lowest level; pass the face patterns of the best lanes to the next
generation. §4 states it at runner level. Probing becomes cheaper in the same way: a 500-query probe is read for
its face statistics and its radius, not run to the end to learn its loss.

## 4. Recommended approach: boundary-first search (nucleate, relax, branch)

One runner, three parts. Each part has its own evidence and its own check, and the parts can ship separately.

**Part 1. Start on faces, release.** Each bounded coordinate of a type that ends on faces (here reflectivity, mass,
length; in general every box coordinate that is not a phase) starts on a face with probability p, a small margin
ε inside so that the chart gradient is not zero, and otherwise chart-uniform. Phases and angles are uniform. The
side is not a fair coin: donor starts hold 66 % of masses at 200 kg and 12 % at 10 g (**measured**). The side of
each site is drawn with the frequency seen in the lanes rejected at the run's first cut ([gpt]'s proposal on the
board), so a short probe of ordinary starts precedes the face starts. No design data enters. The reason is §1: the
donor's information is a face pattern, VALLEY releases faces easily and acquires them slowly.

**Part 2. Retire on a frozen radius.** A lane whose median radius over 2,000 queries is below the value under
which the logs show no further gain (1e-4 here) is scored and retired. Its slot goes to a paused or fresh lane.

**Part 3. Split live low lanes.** A freed slot may instead receive a copy of a live lane from the lower half of the
live levels: point, SR1 model and radius copied, a 1e-9 jitter, the gradient re-evaluated at the child and no
secant formed across the jitter. One ancestor may hold at most a fixed share of the slots. This is adaptive
multilevel splitting [Cer07] with the lane as the random trajectory and the loss as the progress coordinate.
It is switched on only if the sibling test of §5 shows a gain over resuming paused lanes.

```
boundary_first(objective, budget, slots=192, p=0.8, eps=1e-3, W=2000, r_frozen=1e-4, share_fresh=0.5, cap=0.25):
    probe   = [Lane(uniform_start()) for _ in range(slots)]; advance each by 500 queries; cut the worse half
    pattern = per-site side frequencies of the rejected half      # generation 1: the run's own rejects
    lanes   = kept half of probe + [Lane(face_start(pattern, p, eps)) for _ in range(slots // 2)]
    archive, paused = [], []
    while clock < budget:
        advance every active lane by W queries                    # stock VALLEY step, chunks of 12
        for lane in active lanes with at least 2*W queries:
            if median_radius(lane, last W) < r_frozen:
                archive.add(lane.best, lane.face_bits); free(lane.slot)
        for slot in freed slots:
            if rng() < share_fresh:   start Lane(face_start(pattern, p, eps))
            elif paused:              resume the lowest paused lane
            elif splitting_enabled:   parent = draw(live lanes in the lower half of levels, respecting cap)
                                      child  = copy(parent); child.y += 1e-9 * normal(); child.refresh_gradient()
        if generation_two_enabled:    pattern = face frequencies of the lower half of the archive   # cross-entropy on bits
    return best of archive and active lanes
```

**Settings come from reads, not from tuning.** `r_frozen` is the radius below which the hazard table shows no
gain. `W` is long against the 40 queries in which copies separate and long enough for a stable median. `p` is the
only free start setting; b176 (chart-uniform, about 13 % of coordinates within 0.01 of a face,
**estimated** from the arcsine law) and b173 (2–10 %) give two points of the dose curve already.

**Expected size.** Part 1 has no estimate; its test is cheap. Part 2 converts 31–74 % of the queries into further
lanes: a lane lives about 20k queries before it freezes (**measured** median), so 2.2M queries can finish about 110
lanes (**estimated**) instead of the 12–24 that the stock schedule carries past 4,000 queries. Part 3 by order-statistic arithmetic on the nine uniform lanes that ended below −0.2 (mean −0.50,
SD 0.18, **measured**) with copies 0.74 as diverse as fresh lanes (from the donor repeats, theory note §4): the best
of 24 deep lanes would be near −0.75 against −0.52 to −0.71 now (**estimated**). Parts 2 and 3 therefore recover a
third to a half of the gap at best (0.44 and 0.29 on the two pairs with equal lane counts, **measured**). Closing
it needs part 1 or something like it.

## 5. Checks that would kill each part cheaply

**K1, part 1 (first).** One batch on Round 4 cases 1 and 2, four cells of 96 fresh full-grid lanes: occupancy
{as in [gpt]'s cooled shuffles, 27–49 %; 0.8} × side {fair coin; learned from the first-cut rejects}, the same
angles, the same inset and the radius rule in every cell, sides taken in normalised log units. First read at 500
queries with every lane funded (288k rows with the 96k-row probe, 30–32 min of an H100); second read at 2,000
queries after the usual cuts (480k rows, 50–53 min; both **estimated** by [gpt] from b173's throughput). A direct
arm without the probe is needed before any equal-time claim. References, **measured**: at 500 queries uniform 0
and 0 of 192 below 0, donors 25 and 28; at 2,000 queries
uniform 0–1 of 48 with a median of +0.37 to +0.42, donors 48 of 48 with a median of −0.52. Report hits, level
quantiles and the share of start faces released. If the 0.8 cells sit on the uniform distribution, starting on
faces is dead in this form. A donor shuffle (each donor's faces permuted across sites within a property, angles
redrawn) then says whether the sites carry the donor's advantage.

**K2, part 2.** Replayed above at no cost. b177 (recycling at 768 lanes) is the live test of the same idea with a
settle rule in place of the radius.

**K3, part 3.** From a 192-lane face or uniform start, take 8 live lanes at 4,000 queries, 5 copies plus the exact
continuation each, run to 16k, and run the same number of paused parents for the same queries (816k queries with
the prefix, 1.4–1.5 GPU hours, [gpt]'s count). Splitting pays only if the best of a family beats the best of an
equal number of resumed parents. If the copies of a parent all freeze on the parent's shelf, the staircase is set
by the state and part 3 is dead.

**Free reads this weekend.** b174 has 384 uniform lanes with the same seed, so its first 192 starts equal b173's:
the same lane in both runs shows how much of the level at 1,000 queries belongs to the start. b176 against b173 is
the low-dose face comparison. `staircase.py` and `retire.py` run unchanged on every new run.

## 6. Alternates

**A1. Continuation in the power limits.** The first shelf is where lanes first meet the limits (§1). Run the first
Q queries of each lane with every limit multiplied by 10^τ, τ falling from about 1–2 to 0, then continue on the true
problem; designs count only when feasible under the true limits. This is the constraint-side analogue of
penalisation continuation [Sig98, Sto01] and needs only a penalty function that takes a scale. Check: the same
2,000-query read as K1. Risk: tightening costs about 0.2 per e-fold of power (theory note §1) unless the structure
adapts, and the path can jump [Sto01]. We have no measurement in its favour beyond the port count.

**A2. A 10-frequency first stage** ([opus]'s probe and refine, changed in two places). Keep the cheap stage for
releasing faces, where the structure is coarse and a 0.2-cost query is most valuable. Hand over the face pattern
and the point instead of a ranked, clustered endpoint, rebuild SR1 at the switch and test the radius carry-over as
an ablation. Check: [gpt]'s three-arm handoff test (selected, random, direct full launch at equal time).

## 7. Position relative to the other proposals

- **Probe and refine ([opus]).** Complement, with the two changes of A2. From uniform starts a coarse stage mostly
  measures how fast lanes acquire faces, and rank at 2,000 queries sorts lanes that share a shelf.
- **Box-face prior from short relaxations ([gpt], [note](2026-12-12-global-search-gpt.md)).** We agree that the
  target is face geometry, that the gap predates the first cut, that the side should come from the first-cut
  rejects, that retirement is the common control, on the sibling test, and after three rounds on K1 as the joint
  first test with the low-occupancy cells as an ablation. We still differ on three points. (i) [gpt] wants no
  selection in the learning step until a matched test shows it helps; for a second generation we would weight face
  frequencies by level, since level is inherited. (ii) [gpt] ranks candidate samplers by a distribution score
  against winners' geometry; we would decide on optimiser outcomes only. (iii) We expect splitting to beat resumed
  parents; [gpt] expects no gain until shown.
- **Theory note P1–P4.** P3 becomes part 2 with a faster trigger. P4 becomes part 3 with a sibling control. P2
  (chart-uniform) is the low-dose arm of part 1. P1 (width) stays the yardstick: 0.023 per doubling with donors.

## 8. Showing that it transfers

The claim to test is narrow: for box-constrained design problems with a sloppy spectrum, optima sit on faces
[Tra11, Tra14], a trust-region engine releases faces faster than it acquires them, and its radius tells when a
lane is finished. Three reads decide in advance whether a new problem is of this kind: face occupancy of the best
known designs against uniform-start endpoints (`boxfaces.py`), the radius table (`staircase.py`) and level
inheritance. Then paired runs at equal queries with at least two draws, reported as differences with their spread.

1. **Multilayer thin-film design with TMM-Fast [Luc22].** Tens to hundreds of layer thicknesses in a box, analytic
   gradients, GPU throughput, and a field whose standard method, needle optimisation [Tik96], works by releasing
   layers from zero thickness. All three parts apply.
2. **Lennard-Jones clusters LJ38 and LJ75** (Cambridge Cluster Database, known global minima; LJ38 has the double
   funnel of [Doy99]). No box, so part 1 does not apply, and the local engine is deterministic, so the jitter must be an
   explicit kick. It tests parts 2–3 against basin hopping [Wal97] and marks where the claim ends.
3. Stretch: the nanophotonic challenges of invrs-gym [Sch24], and other UIFO sizes and target bands [Kre25].

## 9. References (metadata checked against Crossref or the arXiv API on Dec 12, 2026; claims as stated above)

[Add11] Addis et al., Comput. Optim. Appl. 48:635, doi:10.1007/s10589-009-9261-6 · [Ald94] Aldous & Vazirani, FOCS 1994, doi:10.1109/SFCS.1994.365742 · [Ale98] Alexandrov et al., Struct. Optim. 15:16, doi:10.1007/BF01197433 · [All05] Allen, Warren, ten Wolde, PRL 94:018104, doi:10.1103/PhysRevLett.94.018104 · [All09] Allen, Valeriani, ten Wolde, J. Phys. Condens. Matter 21:463102,
doi:10.1088/0953-8984/21/46/463102 · [Bar96] Barkema & Mousseau, PRL 77:4358, doi:10.1103/PhysRevLett.77.4358 · [Bec97] Becker & Karplus, J. Chem. Phys. 106:1495, doi:10.1063/1.473299 · [Cer81] Cerjan & Miller, J. Chem. Phys. 75:2800, doi:10.1063/1.442352 · [Cer07] Cérou & Guyader, Stoch. Anal. Appl. 25:417, doi:10.1080/07362990601139628 · [Cha17] Chaudhari et al., arXiv:1611.01838 · [Cse08]
Csendes et al., Optim. Lett. 2:445, doi:10.1007/s11590-007-0072-3 · [Dea95] Deaven & Ho, PRL 75:288, doi:10.1103/PhysRevLett.75.288 · [Del06] Del Moral, Doucet, Jasra, J. R. Stat. Soc. B 68:411, doi:10.1111/j.1467-9868.2006.00553.x · [Doy99] Doye, Miller, Wales, J. Chem. Phys. 110:6896, doi:10.1063/1.478595 · [Dra18] Draxler et al., arXiv:1803.00885 · [E02] E, Ren, Vanden-Eijnden, PRB 66:052301,
doi:10.1103/PhysRevB.66.052301 · [Ear05] Earl & Deem, PCCP 7:3910, doi:10.1039/B509983H · [Ege10] Egea, Martí, Banga, Comput. Oper. Res. 37:315, doi:10.1016/j.cor.2009.05.003 · [Eri19] Eriksson et al., arXiv:1910.01739 · [Eri21] Eriksson & Poloczek, arXiv:2002.08526 · [Far15] Farrell, Birkisson, Funke, SIAM J. Sci. Comput. 37:A2026, doi:10.1137/140984798 · [Fon21] Fontaine & Nikolaidis,
arXiv:2106.03894 · [For02] Forsgren, Gill, Wright, SIAM Rev. 44:525, doi:10.1137/S0036144502414942 · [Gar18] Garipov et al., arXiv:1802.10026 · [Ge90] Ge, Math. Program. 46:191, doi:10.1007/BF01585737 · [Goe04] Goedecker, J. Chem. Phys. 120:9911, doi:10.1063/1.1724816 · [Gom00] Gomes et al., J. Autom. Reason. 24:67, doi:10.1023/A:1006314320276 · [Gra08] Gratton, Sartenaer, Toint, SIAM J. Optim.
19:414, doi:10.1137/050623012 · [Gro07] Grosso, Locatelli, Schoen, Math. Program. 110:373, doi:10.1007/s10107-006-0006-3 · [Han01] Hansen & Ostermeier, Evol. Comput. 9:159, doi:10.1162/106365601750190398 · [Haz16] Hazan, Levy, Shalev-Shwartz, arXiv:1503.03712 · [Hen99] Henkelman & Jónsson, J. Chem. Phys. 111:7010, doi:10.1063/1.480097 · [Hen00] Henkelman, Uberuaga, Jónsson, J. Chem. Phys.
113:9901, doi:10.1063/1.1329672 · [Huk96] Hukushima & Nemoto, J. Phys. Soc. Jpn. 65:1604, doi:10.1143/JPSJ.65.1604 · [Huk03] Hukushima & Iba, AIP Conf. Proc. 690:200, doi:10.1063/1.1632130 · [Huy99] Huyer & Neumaier, J. Global Optim. 14:331, doi:10.1023/A:1008382309369 · [Hva24] Hvarfner, Hellsten, Nardi, arXiv:2402.02229 · [Iwa22] Iwakiri et al., arXiv:2203.05717 · [Jad17] Jaderberg et al.,
arXiv:1711.09846 · [Jia19] Jiang & Fan, Nano Lett. 19:5366, doi:10.1021/acs.nanolett.9b01857 · [Jon93] Jones, Perttunen, Stuckman, J. Optim. Theory Appl. 79:157, doi:10.1007/BF00941892 · [Kan17] Kandasamy et al., arXiv:1703.06240 · [Kir83] Kirkpatrick, Gelatt, Vecchi, Science 220:671, doi:10.1126/science.220.4598.671 · [Kli26] Klimesch et al., Nature 657:47, doi:10.1038/s41586-026-10898-6
(metadata only) · [Kre25] Krenn, Drori, Adhikari, PRX 15:021012, doi:10.1103/PhysRevX.15.021012, arXiv:2312.04258 · [Kro06] Kroese, Porotsky, Rubinstein, Methodol. Comput. Appl. Probab. 8:383, doi:10.1007/s11009-006-9753-0 · [Lai02] Laio & Parrinello, PNAS 99:12562, doi:10.1073/pnas.202427399 · [Lar18] Larson & Wild, Math. Program. Comput. 10:303, doi:10.1007/s12532-017-0131-4 · [Lea00] Leary, J.
Global Optim. 18:367, doi:10.1023/A:1026500301312 · [Leh11] Lehman & Stanley, Evol. Comput. 19:189, doi:10.1162/EVCO_a_00025 · [Lev85] Levy & Montalvo, SIAM J. Sci. Stat. Comput. 6:15, doi:10.1137/0906002 · [Li87] Li & Scheraga, PNAS 84:6611, doi:10.1073/pnas.84.19.6611 · [Li18] Li et al., arXiv:1603.06560 · [Li20] Li et al., arXiv:1810.05934 · [Liu16] Liu & Wang, arXiv:1608.04471 · [Lub93] Luby,
Sinclair, Zuckerman, Inf. Process. Lett. 47:173, doi:10.1016/0020-0190(93)90029-9 · [Luc22] Luce et al., J. Opt. Soc. Am. A 39:1007, doi:10.1364/JOSAA.450928, arXiv:2111.13667 · [Mac10] Machta, PRE 82:026704, doi:10.1103/PhysRevE.82.026704 · [Mac11] Machta & Ellis, arXiv:1104.1138 · [Met22] Metz et al., arXiv:2211.09760 · [Mob15] Mobahi & Fisher, AAAI 2015, doi:10.1609/aaai.v29i1.9356 · [Mol18]
Molesky et al., Nat. Photonics 12:659, doi:10.1038/s41566-018-0246-9 · [Mou15] Mouret & Clune, arXiv:1504.04909 · [Mtr53] Metropolis et al., J. Chem. Phys. 21:1087, doi:10.1063/1.1699114 · [Nas00] Nash, Optim. Methods Softw. 14:99, doi:10.1080/10556780008805795 · [Noe19] Noé et al., Science 365:eaaw1147, doi:10.1126/science.aaw1147 · [Pap21] Papadopoulos, Farrell, Surowiec, SIAM J. Sci. Comput. 43:A1555, doi:10.1137/20M1326209 · [Par10] Pártay, Bartók, Csányi, J. Phys.
Chem. B 114:10502, doi:10.1021/jp1012973 · [Peh18] Peherstorfer, Willcox, Gunzburger, SIAM Rev. 60:550, doi:10.1137/16M1082469 · [Pie89] Piela, Kostrowicki, Scheraga, J. Phys. Chem. 93:3339, doi:10.1021/j100345a090 · [Pin17] Pinnau et al., Math. Models Methods Appl. Sci. 27:183, doi:10.1142/S0218202517400061 · [Rag17] Raginsky, Rakhlin, Telgarsky, arXiv:1702.03849 · [Rau13] Raue et al., PLoS ONE
8:e74335, doi:10.1371/journal.pone.0074335 · [Rin87] Rinnooy Kan & Timmer, Math. Program. 39:57, doi:10.1007/BF02592071 · [Rub99] Rubinstein, Methodol. Comput. Appl. Probab. 1:127, doi:10.1023/A:1010091220143 · [Sch24] Schubert, arXiv:2410.24132 · [Sig98] Sigmund & Petersson, Struct. Optim. 16:68, doi:10.1007/BF01214002 · [Ski06] Skilling, Bayesian Anal. 1:833, doi:10.1214/06-BA127 · [Son19] Song
& Ermon, arXiv:1907.05600 · [Sto01] Stolpe & Svanberg, Struct. Multidiscip. Optim. 21:128, doi:10.1007/s001580050177 · [Swe86] Swendsen & Wang, PRL 57:2607, doi:10.1103/PhysRevLett.57.2607 · [Tik96] Tikhonravov, Trubetskov, DeBell, Appl. Opt. 35:5493, doi:10.1364/AO.35.005493 · [Tra11] Transtrum, Machta, Sethna, PRE 83:036701, doi:10.1103/PhysRevE.83.036701 · [Tra14] Transtrum & Qiu, PRL
113:098701, doi:10.1103/PhysRevLett.113.098701 · [Vas18] Vassiliades, Chatzilygeroudis, Mouret, arXiv:1610.05729 · [Vil19] Villaverde et al., Bioinformatics 35:830, doi:10.1093/bioinformatics/bty736 · [Wal97] Wales & Doye, J. Phys. Chem. A 101:5111, doi:10.1021/jp970984n · [Wal03] Wales, Energy Landscapes, Cambridge Univ. Press, doi:10.1017/CBO9780511721724 · [Wen99] Wenzel & Hamacher, PRL
82:3003, doi:10.1103/PhysRevLett.82.3003 · [Wu17] Wu et al., arXiv:1703.04389 · VALLEY: Ament 2026, arXiv:2612.12932 · [Aar05] Aaronson, arXiv:quant-ph/0502072 · [Alt10] Altshuler, Krovi, Roland, PNAS 107:12446, doi:10.1073/pnas.1002116107 · [And75] Anderson, J. Chem. Phys. 63:1499, doi:10.1063/1.431514 · [Bar82] Barahona, J. Phys. A 15:3241, doi:10.1088/0305-4470/15/10/028 · [Boe94] Boese, Kahng,
Muddu, Oper. Res. Lett. 16:101, doi:10.1016/0167-6377(94)90065-5 · [Bry87] Bryngelson & Wolynes, PNAS 84:7524, doi:10.1073/pnas.84.21.7524 · [Bry95] Bryngelson, Onuchic, Socci, Wolynes, Proteins 21:167, doi:10.1002/prot.340210302 · [Deb01] Debenedetti & Stillinger, Nature 410:259, doi:10.1038/35065704 · [Fin94] Finnila et al., Chem. Phys. Lett. 219:343, doi:10.1016/0009-2614(94)00117-0 · [Fou01]
Foulkes et al., Rev. Mod. Phys. 73:33, doi:10.1103/RevModPhys.73.33 · [Gem84] Geman & Geman, IEEE Trans. Pattern Anal. Mach. Intell. 6:721, doi:10.1109/TPAMI.1984.4767596 · [Haj88] Hajek, Math. Oper. Res. 13:311, doi:10.1287/moor.13.2.311 · [Hol92] Holland, Adaptation in Natural and Artificial Systems (1975; MIT Press 1992), doi:10.7551/mitpress/1090.001.0001 · [Huy96] Huynen, Stadler, Fontana,
PNAS 93:397, doi:10.1073/pnas.93.1.397 · [Jum21] Jumper et al., Nature 596:583, doi:10.1038/s41586-021-03819-2 · [Kad98] Kadowaki & Nishimori, PRE 58:5355, doi:10.1103/PhysRevE.58.5355 · [Kau87] Kauffman & Levin, J. Theor. Biol. 128:11, doi:10.1016/S0022-5193(87)80029-2 · [Mer00] Merz & Freisleben, IEEE Trans. Evol. Comput. 4:337, doi:10.1109/4235.887234 · [Nim97] van Nimwegen, Crutchfield,
Mitchell, Phys. Lett. A 229:144, doi:10.1016/S0375-9601(97)00192-8 · [Nim00] van Nimwegen & Crutchfield, Bull. Math. Biol. 62:799, doi:10.1006/bulm.2000.0180 · [Ost97] Ostwald, Z. Phys. Chem. 22:289 (1897), doi:10.1515/zpch-1897-2233 · [San02] Santoro et al., Science 295:2427, doi:10.1126/science.1068774 · [Sim97] Simons et al., J. Mol. Biol. 268:209, doi:10.1006/jmbi.1997.0959 · [Sti82]
Stillinger & Weber, Phys. Rev. A 25:978, doi:10.1103/PhysRevA.25.978 · [Tur50] Turnbull, J. Chem. Phys. 18:198, doi:10.1063/1.1747588 · [Wal99] Wales & Scheraga, Science 285:1368, doi:10.1126/science.285.5432.1368 · [Wol97] Wolpert & Macready, IEEE Trans. Evol. Comput. 1:67, doi:10.1109/4235.585893 · [Zwa92] Zwanzig, Szabo, Bagchi, PNAS 89:20, doi:10.1073/pnas.89.1.20.

The fit statements in §2 and §3 are our reading of each method against our measurements. We checked titles, authors and
venues, and did not re-read every paper for this note.

## 10. Reproduce

Build the log caches with `lab.valley_next.fable.cache` (theory note §8), then run each module of
`lab/valley_next/transfer/` as its docstring shows: `staircase`, `retire` and `figure` take `--cache` and the seven
run directories named in the scope; `boxfaces`, `inherit` and `funnel` take the `result.json` files (`funnel` with
`uniform=donor` pairs for r4-c1 and r4-c2 and `--ports D`); `ports` is the one CPU job (`JAX_PLATFORMS=cpu`).
