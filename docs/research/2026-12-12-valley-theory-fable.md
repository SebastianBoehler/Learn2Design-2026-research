# Why VALLEY works on this problem, where it stops, and how to push it without donors (Dec 12, 2026; tag `fable`)

Scope: the 4-h Round 4 batches b158, b159, b162–b165 (query logs, endpoints), exact first and second derivatives of
4-h endpoints on CPU difo, small CPU continuations, the VALLEY paper (arXiv:2612.12932) and a literature pass.
The earlier note ([mechanism and next](2026-12-12-valley-mechanism-and-next.md)) was written from 1-h pilots; §6 says
which of its proposals the 4-h data supports. Code: `lab/valley_next/fable/` (one module per analysis, named below).
Data: `.journal/day-review-20261011/fused2/data/valley-20261212/fable/` (`D/` below). All losses are on the run's own
evaluator. Nothing here used a cluster.

![Four reads from the 4-h logs and endpoints](../../.journal/day-review-20261011/fused2/data/valley-20261212/fable/fig-valley-theory.png)

## Summary

1. **The step wins because the problem is a stiff system, and VALLEY is an implicit integrator with a learned
   Jacobian.** Curvature at the 4-h bests spans more than 15 decades with no gap (Fig. d). An explicit method such as
   Adam is confined to regions its step size keeps stable. VALLEY's shifted solve is unconditionally stable, SR1 gives
   it the signed, rotated curvature that a diagonal or a positive-definite update cannot hold, and the ratio test
   guards the power limits.
2. **A lane ends at a constrained optimum, not at a stall.** Every 4-h best sits on 7–26 port-power limits at once
   and satisfies the first-order conditions of "minimise sensitivity subject to the limits". An exact second-order
   method has nothing left to gain there. The final 80–90 % of a finalist's queries are spent after it has arrived.
3. **Depth is decided early and by chance.** Identical runs separate after about 40 queries. Half of a lane's variance
   at 2,000 queries is not explained by its start. Rank becomes informative only between 2,000 and 4,000 queries
   (Fig. a). The run's score is the best of the lanes it finished, an order statistic that improves by about 0.023 per
   doubling of finished lanes (Fig. c).
4. **Nothing in the landscape is learnable at the scale of one run by the obvious tools.** Endpoints do not cluster,
   deep endpoints are not near each other, no two of 96 lanes share an active-limit pattern, and neither a learned
   first-rung predictor nor a nearest-neighbour model of starts beats rank by a useful margin.
5. **So the donor-free lever is throughput of independent, finished lanes**: more lanes from a donor-free start
   prior, cheap noisy screening, and no queries on lanes that have arrived (§6).

## 1. The landscape

**Curvature has no scale.** At the ten b158 bests we computed the exact Hessian of the Lagrangian in chart coordinates
(`exact.py`, `survey.py`; `D/kkt-b158-bests.json`). The largest eigenvalue magnitude is 1e11 to 1e17 and the median is
2e-4 to 3e-2. The spectrum fills the range between them evenly: about half of the eigenvalues exceed 1e-3, a fifth
exceed 1, a tenth 1e3, a twentieth 1e6, and about four per design exceed 1e9 (Fig. d). A fifth lie below 1e-6, so each
design also has about 40 directions that are flat for practical purposes. This is the "sloppy" spectrum that
Gutenkunst et al. (2007) and Transtrum et al. (2010) describe for multi-parameter physical models: eigenvalues spaced
evenly in the logarithm over many decades, with stiff directions that are combinations of parameters. Here the
stiffest combinations are cavity round-trip phases (replay in the earlier note). There is no rank at which a low-rank
or diagonal curvature model becomes sufficient.

**Stiffness is not a property of deep designs only.** Lanes of b165 r4-c1 taken across the whole depth range, from
+0.41 to −0.98, all have largest curvature between 3e10 and 7e18 (`D/kkt-b165-c1-spread.json`). Everything VALLEY
visits after its first few hundred queries is a knife edge. Adam's endpoints in the earlier replay had 1e4–2e5.

**Deep designs are vertices of the power limits.** With P_k the power at port k and c_k = log(P_k / limit_k), the
scored problem is: minimise the sensitivity loss s subject to c_k ≤ 0 for 139 ports. At the b158 bests, 7–26 ports
are within 1e-6 of their limit (relative), spanning 4–15 independent constraint gradients. Non-negative multipliers
on those ports cancel the sensitivity gradient to between 0.02 % and 7 % of its norm on nine designs (31 % on r4-c10).
The saddle-free Newton decrease still available on the tangent space of the active limits is between 5e-7 and 5e-3.
The multipliers sum to 0.12–0.35 per e-fold of power (median 0.15). A detector limited by shot noise alone would
give 1/(2 ln 10) = 0.217, because its strain noise falls as P^(−1/2) (Buonanno & Chen 2001). The search therefore
ends where the physics says it should: power is the binding resource at several ports at once, and the stock penalty,
whose slope at the limit is 1 per port, is an exact penalty in the sense of Han & Mangasarian (1979) because every
multiplier is below 1.

**These vertices are numerous, distinct and unequal.** In b165, r4-c1 and r4-c8, none of the 90–94 long lanes shares
its set of ports at a limit with another, and the ten deepest lanes overlap with the deepest by a Jaccard index of at
most 0.36 (`D/active-signatures.json`). Converged vertices on r4-c1 lie anywhere between −0.54 and −0.98. Deeper lanes
hold more ports at their limit (Spearman 0.26 and 0.41).

**No large-scale structure in chart coordinates** (`fdc.py`, `D/fdc.json`, ten topologies of b165). Lanes travel a
median distance of 53 chart units, about the distance between two random points of the chart box. Endpoints are
farther apart (82) than starts (67). The closest pair among 96 endpoints is at 0.65 of the typical spacing, so no two
lanes found the same optimum. Depth does not correlate with distance to the best endpoint (mean Spearman −0.02). A caveat: flat directions
inflate chart distances, so these numbers rule out structure in raw coordinates, not in observables;
`observables.py` repeats the check on port-power patterns for two topologies and finds the same (`D/observables.json`, §5).

## 2. Why the step beats Adam by 1.5

**Explicit against implicit integration.** Minimising f by following −∇f is integrating a stiff ODE. An explicit
method with step η is stable only where curvature stays below about 2/η (gradient descent; Cohen et al. 2021
measured networks training at exactly that edge), and Cohen et al. (2022) find the same for Adam on the preconditioned
Hessian, with threshold 38/η. With curvature of 1e10 and more, any η that keeps Adam stable freezes the soft
directions, and any η that moves them (0.003–0.03 here) keeps it out of every valley. Adam's diagonal preconditioner
cannot repair this because the stiff directions are sums of two coordinates: scaling both coordinates of a cavity
down also freezes their soft difference (van der Sluis 1969 bounds what diagonal scaling can achieve). VALLEY's step
p = −(Q|Λ|Qᵀ + κ⁻¹ggᵀ + μI)⁻¹g is a linearly implicit Euler step of the gradient flow with time step 1/μ, which is
how Higham (1999) analyses Levenberg–Marquardt and trust-region methods, and Kelley & Keyes (1998) analyse
pseudo-transient continuation. It is stable for every curvature, so the time step is set by model accuracy (the
ratio test), not by the stiffest direction. Optical design reached the same conclusion sixty years ago: damped least
squares (Levenberg 1944; Marquardt 1963; Meiron 1965 for lenses) is this shifted solve on a Gauss–Newton matrix.

**What SR1 holds that BFGS and diagonals cannot.**
- *Sign.* BFGS keeps its matrix positive definite and needs sᵀy > 0. On the way from a transferred start negative
  eigendirections carry a median 11–32 % of the predicted decrease in queries 50–500 (earlier note). SR1 represents
  them, and |Λ| turns them into descent (Greenstadt 1967; Dauphin et al. 2014). Quantum chemistry made the same split
  decades ago: BFGS for minima near convergence, the SR1 update of Murtagh & Sargent (1970) or Bofill's (1994) mix
  wherever the surface is indefinite, with a per-eigenmode shifted step (Cerjan & Miller 1981; Banerjee et al. 1985;
  Baker 1986; review: Schlegel 2011).
- *No line search, every trial used.* SR1 matrices converge to the true Hessian from independent steps alone (Conn,
  Gould, Toint 1991). Byrd, Khalfan, Schnabel (1996) prove n+1-step superlinear convergence for a trust-region SR1
  that, like VALLEY, updates after every step including rejected ones, without assuming positive definiteness. A
  rejected trial is the most informative secant available: after it the model is exact along that step.
- *Rotation and range.* The eigen form with per-eigenvalue deflation keeps 1e-3 and 1e12 in one model. The paper's
  ablation prices standard deflation at 0.03 and L-BFGS at 2.64.

**The ratio test is the constraint handler.** After a finalist's first 100 queries, 11–25 % of its trials leave the feasible
set and 81–93 % of those are rejected (`boundary.py`, `D/boundary.json`). Adam accepts them and lives at a saturated penalty.

**The late phase is nonsmooth optimisation, and it converges anyway.** A finalist's acceptance falls from 90 % to
12 %, the share of trials that raise the loss rises to 86 %, and the gain made per doubling of queries halves with
each doubling (Fig. b; `lanestats.py`, `D/lanestats.json`). That is the sublinear creep expected of a quasi-Newton
method whose solution sits on several kinks: Lewis & Overton (2013) describe the curvature estimate diverging across
the kink while the method still converges (cited from standard knowledge of the paper, not re-read). Two facts keep
this from being a problem to fix. The largest share of rejections (40–69 %) comes from trials that stay feasible and still lose, against 23–31 % from
trials that cross a limit, so the
kink is not the main cause; and the point reached is a KKT point (§1). We tested the alternative directly: at two
finalist endpoints of r4-c1 the reduced Lagrangian Hessian has negative eigenvalues, but following those directions
along arcs that stay on the active limits raises the loss at every step length from 1e-7 to 0.1. The quadratic
model is valid over less than a valley width there. There is no second-order escape.

## 3. Why the charts matter less than the step

The sin² chart turns 190 box constraints into interior stationary points, the device MINUIT has used since James &
Roos (1975), so the model needs no active-set logic for bounds. The polar chart makes (Re r, Im r) of each mirror the
coordinates, which removes the singularity at R = 0 and couples the two parameters that physics couples. Chemistry's
internal coordinates do the same job for bonds and angles (Peng et al. 1996). The paper's ablations price the charts
at 0.02 and 0.01, and our Adam control shares lanes, starts and chart and still ends 1.5 higher at 4 h (b154 against
b156, `STATUS.md`). The charts are what lets an
unconstrained quadratic model be applied at all. They do not remove the stiffness, which stays at 1e10 and above in
chart coordinates (§1), and they leave about 40 flat directions per design in place.

## 4. Why halving works and why it saturates

**Lanes are draws.** b162 repeats b158 with identical code, seeds and starts. The same lane's loss differs by more
than 1e-9 after a median of 14 queries and by more than 1e-3 after 37 (`repeats.py`, `D/repeats.json`). Across the
five batches that share lanes 0–47, the share of lane-to-lane variance that belongs to the start is 0.98 at 100
queries, 0.61 at 500 and 0.45 at 2,000. Donor rank carries no information: in b165 the correlation between lane
number and depth at 2,000 queries is 0.01, and 7 of the 10 best lanes per run come from donors 49–192, the share
expected by chance.

**Rank arrives late.** The correlation between a lane's rank at q queries and its final rank is 0.23 at 500, 0.37 at
1,000, 0.63 at 2,000, 0.83 at 4,000 and 0.93 at 8,000 (b165; b164 agrees within 0.07; Fig. a). The lane that ends
best has a median rank of 48 of 192 at 500 queries.

**Halving still loses little, because the top is dense.** Replaying schedules on b165, where all 192 lanes reach
2,000 queries (`schedules.py`, `D/schedule-replay.json`): the stock rungs end 0.010 above the best lane, a single late
cut or late rungs 0.006–0.007, and twelve lanes drawn at random 0.070. Losing the eventual winner costs about 0.01
because several lanes finish within that distance of it. This is the regime in which successive halving is efficient
(Jamieson & Talwalkar 2016), and the objective is the best single arm, not the mean arm, the max k-armed bandit of
Streeter & Smith (2006).

**A learned ranker does not change this.** A ridge model on twelve logged first-rung features (losses, penalty,
feasibility flips, acceptance, radius, recent gain), trained on nine topologies and tested on the tenth, reaches a
held-out rank correlation with the final depth of 0.24 at 500 queries against 0.23 for rank, 0.42 against 0.37 at
1,000 and 0.67 against 0.63 at 2,000 (`learned.py`, `D/learned-allocation.json`). It wins on 7–10 of 10 topologies, and
its keep-the-top-quarter regret is no better than rank's. The one feature it adds is trend: lanes still improving finish
deeper. Chaos, not the ranking statistic, sets the ceiling. Curvature spectra and gradient norms are not in the logs
and remain untested (§6, P5).

**Saturation is arrival.** A finalist is within 1e-3 of its final value after a median of 26k–31k queries, in every
batch. The stock schedule on difo gives each of four finalists about 450k, so 90 % of their queries, and 80 % of the
run, come after arrival (71 % with 192 lanes, 57 % with 24 finalists). Two thirds of b158's finalists end with a
radius below 1e-12, and late in their life 57 % of their queries are roughness probes. The run's result is then the
minimum over the few lanes it finished, which is why two identical runs (b158, b162) differ by 0.035 per case on average and by up to 0.11.

**Width is an order statistic.** Drawing k of b165's 96 finished lanes at random, the expected best falls by 0.023 per
doubling of k from 16 upward (Fig. c). The measured gain from 48 to 192 lanes under the stock rungs is 0.035–0.056
for two doublings. The two agree, and neither depends on donors being ranked (they are not). A constant gain per
doubling is what an exponential lower tail of lane depths gives; it must bend where the topology's true optimum
lies, and we do not know where that is.

## 5. What the tests rule out

| Idea | Test | Result |
|---|---|---|
| Exact curvature for finalists (Hessian-vector products, Newton, SQP) | Exact KKT analysis of 10 bests; `polish.py` | Endpoints are KKT points; at most 5e-3 of model decrease is left, on most 1e-4 or less |
| Escape along negative curvature (eigenvector following) | Arcs on the active limits, 2 endpoints | Loss rises in both directions at every length |
| Restart a finalist in place | `restart.py`, b158 r4-c8 best, fresh model | Gains 0.006 in 3,000 queries: the lane had arrived, not stalled |
| Kick a finalist along its flat directions | Kicks of 0.1–1 chart units inside the 157 soft directions tangent to the active limits | All return to within 0.001 of the in-place restart: one wide floor, no neighbour |
| Kick a finalist in a random direction | Kicks of 0.01, 0.1, 1 chart units | 0.1 and 1 destroy the design (−0.42 and −0.30 after 3,000 queries against −0.79). 0.01 costs 0.18 at first and then passes the parent by 0.029. One draw: open, see P4 |
| Clustering multi-start (MLSL) | Endpoint spacing, active sets | No two of 96 lanes reach the same optimum; nothing to merge or avoid |
| Surrogate or resampling over start coordinates (BO, CMA, cross-entropy) | Nearest-neighbour prediction of depth from starts | Rank correlation 0.04–0.07 in chart coordinates, 0.16 on start port-power patterns (two topologies) |
| Learned allocation from logged features | Leave-one-topology-out ridge | +0.01 to +0.05 rank correlation, no regret gain |
| Other early statistics (penalised loss, radius, acceptance) | `early.py` | Penalised loss equals rank; radius and acceptance are uninformative |
| Constraint-aware step to stop boundary rejections | `boundary.py` | Could save at most the 11–25 % of trials that cross; more rejections come from inside |

The second row closes the earlier note's P5, the last row lowers its P1, and rows 3–4 narrow its P4 to small random kicks.

## 6. Proposals, donor-free first

Every lane-level saving converts into depth at one exchange rate: **0.023 per doubling of finished lanes**, as long as
the tail of §4 holds. That rate is the yardstick below. All cluster checks read at 4 h on the ten Round 4 cases with
official seeds, on difo, against the batch named.

**P1. Width set by throughput, from donor-free starts.**
- *Mechanism.* The score is the best of the finished lanes (§4), lanes are chance draws (§4), and selection is cheap
  (stock rungs cost 0.004 more than late rungs). The stock rungs spend 1,250 queries per started lane to deliver an
  eighth of them at 4,000 queries. A lane needs about 30k–40k to arrive.
- *Change.* Choose the lane count N so that the rungs take most of the budget and twelve finalists get about 40k each:
  on difo at 2.1M queries, N ≈ 1,300. Starts beyond the first come from the same donor-free prior (P2), since
  replicated starts decorrelate within 2,000 queries. The runner's bound of 384 lanes has to rise.
- *Check, already queued.* b175, b173 and b174 (uniform starts at 48, 192 and 384 lanes; b174 with rungs 1k:2k:4k:8k) give the slope
  per doubling for donor-free starts, and b158/b162, b163/b169 and b170 the same for donors. Prediction for donors if the tail holds: 384 lanes ≈ −0.98,
  against −0.957 at 192. `lanestats.py` and `schedules.py` run unchanged on those logs and report settle time, rank
  correlation and the endpoint tail for uniform starts. If the uniform-start slope is near 0.023 and its lanes arrive,
  the next batch is `--starts uniform --lanes 768` and `--lanes 1344` with stock rungs.
- *Risk.* The tail bends; uniform-start lanes may need many more queries to arrive, which lowers N.

**P2. A start prior in the optimiser's coordinates.**
- *Mechanism.* Transferred donors arrive at +7.5, "about as poor as random" (paper), and what they keep is a lattice
  of near-perfect mirrors and open paths. Drawing starts uniformly in chart coordinates gives that without any design
  data: reflectivities follow the arcsine law and pile up near 0 and 1, lengths and masses are log-uniform.
- *Prototype.* `startprior.py` (`chart_uniform`), run against the runner's box-uniform draw.
- *Evidence.* None yet. A four-lane CPU comparison did not reach its first read under machine load, and four lanes
  could not have separated the priors in any case (lane SD is 0.2).
- *Check.* One Round 4 batch, `--starts chart-uniform --lanes 192`, against b173 (box-uniform, 192 lanes). The same principle (sample where the
  optimiser's model is isotropic) transfers to any problem that has a chart.

**P3. Do not pay for lanes that have arrived.**
- *Mechanism.* 37–83 % of a run's queries go to arrived finalists (§4).
- *Prototype.* `allocation.py`: `settle_point` (no gain above a tolerance within a window) and `RecyclingAllocation`,
  a drop-in for `lab.valley.lanes.Allocation` with one cut, a fixed number of finalist slots and each retired or
  collapsed finalist replaced by the best paused lane (tests in `lab/tests/test_valley_next_fable_core.py`).
- *Replay* (`D/retire-replay.json`). Window 16k, tolerance 3e-4: the run loses 0.0005 on average (at most 0.003) and
  frees 80–83 % of its queries with 4 finalists, 57 % with 12, 37 % with 24. Shorter windows lose up to 0.05 on single
  runs, because some lanes sit on a plateau and then drop.
- *Value.* With N fixed it is small: finishing the best 48 lanes instead of the best 12 at 2,000 queries gains
  0.006 (b165 replay). Its use is to make P1 safe when throughput is unknown in advance: freed slots admit new lanes
  for as long as the clock allows, as in asynchronous halving (Li et al. 2020).
- *Check.* `--allocation recycle --lanes 384 --rungs 2000 --slots 24` against b170.

**P4. Clone and jitter at the rungs instead of pausing (go with the winners).**
- *Mechanism.* At a rung the stock schedule discards the worse half. Copying the better half's full state (point,
  curvature model, radius) onto the freed lanes with a 1e-9 jitter costs nothing, and chaos separates the copies
  within about 40 queries. Whether it pays is the breeder's question: response = heritability × selection. The
  rank correlation of a lane's state with its final depth, 0.37 at 1,000 and 0.63 at 2,000 queries, is an upper
  bound on heritability. At the converged end a copy moved along flat directions returns to its parent (§5).
- *The one positive sign.* A random kick of 0.01 chart units from the b158 r4-c8 best lost 0.18, recovered, and
  after 3,000 queries stood 0.029 below its parent and 0.023 below the in-place restart, still falling
  (`D/restart/`, logs of runs stopped early). A random direction excites the stiff modes, so the lane re-descends onto a different set of
  active limits. If that repeats, an arrived finalist's slot is better spent on such offspring of the best lane than
  on a fresh start: 0.02–0.03 for 3,000 queries compares with 0.023 for doubling the lane count.
- *Check, CPU first.* `restart.py --sigmas 0.003 0.01 0.03 --seed 0..3` from the bests of three more topologies
  (twelve lanes, 4,000 queries each, about an hour on an idle Mac), read as the distribution of gain over the
  in-place restart. Then a 192-lane batch that replaces each arrived finalist with a 0.01 kick of the incumbent,
  against b169 at equal budget.
- *Risk.* One draw so far, and two identical runs differ by 0.035 per case. Offspring form a correlated family, so the gain
  per kick should fall with each generation.

**P5. Log what a learned allocator would need, then retest.** The ranker of §4 saw only losses and step statistics.
Three state features are free to log at each rung: the SR1 model's count of negative eigenvalues and largest
eigenvalue, the gradient norm, and the number of ports within 1 % of a limit (from `aux["power_values"]`, which the
evaluator already returns). Deeper lanes hold more ports at their limit at the end (§1); whether that shows by 500
queries is unknown. `learned.py` then answers on the next batch at no compute cost. Cross-problem learned optimisers
or priors need several problem families before any transfer claim and are not testable on this benchmark alone.

**P6. Lower the cost per lane.** Switching the roughness rule off on difo (b166 is running) and moving host algebra
off the critical path (earlier note, P3) are each worth 0.023 × log2 of the throughput gain once P1 uses it.

**Last: donor-based ideas.** A VALLEY-refined donor library and curvature transfer from donors are tied to this
design family. The 4-h data adds one fact against them: within lib-v6's best 192, a deeper donor does not give a
deeper lane.

**The microscope as a tool.** The transferable product of this note is the set of reads, each a CLI over saved logs
or endpoints: chaos onset and start heritability (`repeats.py`), the rank-correlation curve (`lanestats.py`), settle
time and the retire rule (`allocation.py`), schedule regret (`schedules.py`), the endpoint tail (`lanestats.py`),
active sets and KKT residuals (`survey.py`), spatial structure (`fdc.py`, `observables.py`). On a new problem they
give the rung placement (where rank correlation reaches about 0.6), the finalist budget (the settle time), the lane
count (budget over cost per lane) and the expected gain from width (the tail slope) before any tuning.

## 7. References (metadata checked against Crossref or arXiv on Dec 12; claims as stated above)

Banerjee, Adams, Simons, Shepard 1985, J. Phys. Chem. 89:52, doi:10.1021/j100247a015 · Baker 1986, J. Comput. Chem.
7:385, doi:10.1002/jcc.540070402 · Bofill 1994, J. Comput. Chem. 15:1, doi:10.1002/jcc.540150102 · Buonanno & Chen
2001, Phys. Rev. D 64:042006, doi:10.1103/physrevd.64.042006 · Byrd, Khalfan, Schnabel 1996, SIAM J. Optim. 6:1025,
doi:10.1137/s1052623493252985 · Cerjan & Miller 1981, J. Chem. Phys. 75:2800, doi:10.1063/1.442352 · Cohen et al.
2021, arXiv:2103.00065 · Cohen et al. 2022, arXiv:2207.14484 · Conn, Gould, Toint 1991, Math. Program. 50:177,
doi:10.1007/bf01594934 · Dauphin et al. 2014, arXiv:1406.2572 · Greenstadt 1967, Math. Comp. 21:360,
doi:10.1090/s0025-5718-1967-0223073-7 · Gutenkunst et al. 2007, PLoS Comput. Biol. 3:e189,
doi:10.1371/journal.pcbi.0030189 · Han & Mangasarian 1979, Math. Program. 17:251, doi:10.1007/bf01588250 · Higham
1999, SIAM J. Numer. Anal. 37:194, doi:10.1137/s0036142998335972 · James & Roos 1975, Comput. Phys. Commun. 10:343,
doi:10.1016/0010-4655(75)90039-9 · Jamieson & Talwalkar 2016, arXiv:1502.07943 · Kelley & Keyes 1998, SIAM J. Numer.
Anal. 35:508, doi:10.1137/s0036142996304796 · Levenberg 1944, Quart. Appl. Math. 2:164, doi:10.1090/qam/10666 · Lewis
& Overton 2013, Math. Program. 141:135, doi:10.1007/s10107-012-0514-2 · Li et al. 2020 (ASHA), arXiv:1810.05934 ·
Marquardt 1963, J. SIAM 11:431, doi:10.1137/0111030 · Meiron 1965, J. Opt. Soc. Am. 55:1105,
doi:10.1364/josa.55.001105 · Murtagh & Sargent 1970, Comput. J. 13:185, doi:10.1093/comjnl/13.2.185 (Crossref lists
the first author only) · Peng, Ayala, Schlegel, Frisch 1996, J. Comput. Chem. 17:49–56 · Schlegel 2011, WIREs Comput. Mol. Sci. 1:790,
doi:10.1002/wcms.34 · Streeter & Smith 2006, LNCS 4204:560, doi:10.1007/11889205_40 · Transtrum, Machta, Sethna 2010,
arXiv:1010.1449 · van der Sluis 1969, Numer. Math. 14:14, doi:10.1007/bf02165096 · Ament 2026, arXiv:2612.12932.

## 8. Reproduce

```sh
C=<cache dir outside the repo>; R=.journal/day-review-20261011/fused2/data/lab/raw; D=.journal/day-review-20261011/fused2/data/valley-20261212/fable
.venv/bin/python -m lab.valley_next.fable.cache --cache $C --workers 4 $R/b1{58,59,62,63,64,65}-*/r4-c*/
.venv/bin/python -m lab.valley_next.fable.lanestats --cache $C --out $D/lanestats.json $R/b1{65,58,62,63,64,59}-*
.venv/bin/python -m lab.valley_next.fable.boundary  --cache $C --out $D/boundary.json $R/b158-* $R/b159-*
.venv/bin/python -m lab.valley_next.fable.repeats   --cache $C --raw $R --out $D/repeats.json
.venv/bin/python -m lab.valley_next.fable.schedules --cache $C --out $D/schedule-replay.json $R/b165-i075-r4-fer
.venv/bin/python -m lab.valley_next.fable.allocation --cache $C --out $D/retire-replay.json $R/b1{58,62,63,64}-*
.venv/bin/python -m lab.valley_next.fable.learned   --cache $C --out $D/learned-allocation.json $R/b165-i075-r4-fer
JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.survey --out $D/kkt-b158-bests.json $R/b158-*/r4-c*/result.json
JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.fdc --out $D/fdc.json $R/b165-*/r4-c*/result.json
.venv/bin/python -m lab.valley_next.fable.figures --data $D
```
