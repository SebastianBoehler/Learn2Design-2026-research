# VALLEY on a fast core: why it works, what limits it, what to try next (Dec 12, 2026)

Scope: the i075 pilot (Ferranti H100, r3-c1..c3, seed 1, 1 h; b150 VALLEY/difo, b151 VALLEY/reference, b152 Adam/difo,
b153 Adam/reference), an instrumented CPU replay of four r3-c1 lanes, the VALLEY paper (arXiv:2612.12932, §3,
Algorithm 1, Table 2) and a literature pass. The 4-h runs (b154–b166) were still running when this was written; their
interim means are in `STATUS.md`. Numbers are on the run's own evaluator. Evidence in
`.journal/day-review-20261011/fused2/data/valley-20261211/analysis/`: `pilot-logs.json` (`lab/valley_analysis/logs.py`),
`replay-{valley,adam}-r3c1.json` (`replay.py`) and `fig1–fig3` (`figures.py`).

**What the data cannot show.** Every VALLEY pilot run stopped on the (since fixed) DLAED4 failure after 400–1,000
queries per lane, before the second rung, so finalist behaviour, late rank stability and radius collapse need the 4-h
raw (`logs.py` runs unchanged on b154–b166). Query logs store no iterates or curvature; that evidence comes from a CPU
replay of one topology, whose lanes share the pilot's starts but not its later trajectories.

## 1. Why VALLEY works and Adam does not

![Best feasible loss vs queries per lane](../../.journal/day-review-20261011/fused2/data/valley-20261211/analysis/fig1-depth-vs-queries.png)

**The step makes the difference, not the evaluator.** At matched queries per lane the difo and reference curves of
each method overlap (Fig. 1, solid vs dotted), as the parity work predicts. Between methods the gap is large and
appears early. After 300–500 queries the median VALLEY lane has a best feasible loss of +0.21/+0.47/+0.47 (c1/c2/c3)
against +2.09/+2.44/+2.37 for Adam. VALLEY's best lane crosses zero at about 100 queries and reaches −0.65 to −0.78 by
500–1,000. Adam's best lane on any case never goes below +0.58, even after ~150k queries per finalist (650k per run).
By 500 queries VALLEY has 6–13 of 48 lanes below zero; Adam has none at any point.

**VALLEY keeps making progress; Adam stops setting records** (Fig. 2, left). We define a record as a trial whose
penalised loss beats every earlier trial of that lane. This measure is comparable across the two arms, because plain
Adam accepts every finite trial. VALLEY's record rate is 93–97 % in a lane's first 50 queries and falls to 53–60 % at
300–1,000 queries. Adam's is 30–38 % at first, 4–5 % by 300–500, 1 % by 500–1,000 and below 0.1 % past 4k. Of Adam's
12 finalists, 8 gained nothing in their last ~75k queries. Their last improvement came at a median of about 54k
queries (range 3k–128k).

**VALLEY takes large steps early and shrinks them with the landscape.** The median trust radius grows from 0.1 to
about 2 (chart units, S = 10) by 100–200 queries. Its 90th percentile reaches 6.4, three consecutive ×4 growths, which
happen only when the step fills the region and ρ > 0.75. The median then falls back to 0.3–0.6 by 300–1,000 queries.
Radii below 1e-6 are rare in this window (at most 3 % of trials, on c3). Plain Adam's step, 0.01–0.04 in the replay,
is set by the gradient's moments, not by model fit: too short early on, and far too long at a valley floor (below).

![Records and power](../../.journal/day-review-20261011/fused2/data/valley-20261211/analysis/fig2-records-and-power.png)

**Power limits separate the methods** (Fig. 2, middle and right). The stock penalty per port is φ(u) = [u−1]₊ /
(1+[u−1]₊) with u = P/P̄. It saturates at 1, and its slope 1/(1+[u−1]₊)² vanishes far above the limit. So a step that
pushes a cavity into resonance and a port to 100× its limit costs at most +1 per port, while the restoring gradient is
almost zero.
- **Adam lives in that regime.** 23–53 % of its trials at every horizon are over a limit, and when they are, the
  median summed penalty is 0.2–0.99. For a single port, φ = 0.5 means twice the limit and φ = 0.99 about 100× it; the
  log cannot say how the sum splits across the 145 power terms. Its feasibility flips on 15–30 % of consecutive
  trials.
- **VALLEY leaves it.** Its infeasible share falls from 22–51 % at the (transferred, often infeasible) start to
  12–17 %. The median penalty of those trials falls from ~1 to 0.002–0.01. Since the terms are nonnegative, every port in
  such a trial is at most 0.2–1 % over its limit.
- **VALLEY still rides the boundary.** Its feasibility flips on 17–21 % of consecutive trials at 300–1,000 queries.
  The ratio test rejects large excursions: a trial that buys sensitivity with a saturated penalty fails ρ > 1e-4
  unless the net loss falls. Adam has no such test.

This matches our earlier observation that 9 of 10 of our deepest Adam-era designs sat at the 3.5 MW limit, and the
paper's remark that radii collapse "at a kink, typically where a port power reaches its limit".

![Curvature in the replay](../../.journal/day-review-20261011/fused2/data/valley-20261211/analysis/fig3-curvature.png)

**The valleys are knife edges along cavity round-trip phases, and only an anisotropic step can follow them** (Fig. 3).
The replay re-runs r3-c1 lanes 24, 42, 15 and 0 on CPU difo, starting from the pilot's transferred starts. VALLEY ran
1,000 queries per lane and reached −0.75/−0.79/−0.61/+0.48; the pilot's same lanes stood at −0.65/−0.64/−0.26/+0.58
after 488. Adam ran 2,000 queries and reached +1.48/+1.43/+3.80/+1.30.

At each endpoint we built the full finite-difference Hessian in chart coordinates (h = 1e-6, repeated at 1e-8).
- **VALLEY endpoints are stiff, nearly convex minima.** The largest eigenvalue is 1e10–2e11 against a median |λ| of
  0.002–0.07, a condition number around 1e13. Along the stiffest direction the loss rises by 0.01 within 3e-7 to
  1.4e-6 chart units.
- **The stiffest direction is a cavity's round-trip phase.** It combines the two mirror tunings facing each other
  across one cavity in nearly equal parts, for example `mt12`/`m02` with weights 0.35/0.35 and `ml21`/`m20` with
  0.25/0.24.
- **No reliable negative curvature at the endpoints.** The few negative eigenvalues at h = 1e-6 (at most 1 % of the
  spectral mass) vanish at h = 1e-8, so we read them as differencing error.
- **Yet VALLEY's steps there are still 0.05–1 chart units long** (median 0.15–0.28 at 500–1,000 queries), 10⁵–10⁶
  times the valley's width. The curvature model resolves the stiff phase direction and moves freely along the floor.
- **Adam's endpoints never enter such a valley.** They sit in broad regions: largest eigenvalue 1e4–2e5, width 3e-4 to
  1.4e-3, 16–29 negative eigenvalues, and all four currently infeasible with the summed penalty saturated at 0.93–1.0.
  Its steps are 0.01–0.04 throughout.
- **Why Adam cannot follow the phase direction.** Its per-coordinate normalisation is axis-aligned, but the stiff
  direction is a 45° combination of two coordinates. A step small enough for a 3e-7 phase edge would freeze every
  other coordinate.

**Where negative curvature is used.** The SR1 model is strongly indefinite early on: a median of 11–15 negative
eigenvalues below −1e-2 in a lane's first 50 queries and 18–35 at 50–200, with magnitudes up to 1e9–1e10.
- *First 50 queries.* The step hardly uses it. The rank-one damping factor 1/(1+δ²/κ) is 1e-7 to 1e-5, because B₀ =
  1e-3·I promises a huge decrease. Steps are 1e-4 to 2e-2 long, the trust region binds on at most 8 % of trials, and
  acceptance is 94–100 %. Here the damping governs the step, not the radius.
- *Queries 50–500.* Negative eigendirections carry a median 11–32 % of the predicted first-order decrease (90th
  percentile 0.41–0.61), while holding only about 1 % of the step's length. This is the repair phase of the
  transferred starts, and the phase in which the pilot's lanes went from about +4 to below zero. With signed
  eigenvalues those components would point uphill. The paper's ablation prices |Λ| at 0.10 (0.07–0.14).
- *Queries 500–1,000.* The model is almost convex: a median of 0–1 negative eigenvalues, and the median negative share
  is 0. The trust region binds on 70–79 % of trials and the damping factor is 0.87–0.97, so VALLEY behaves as a nearly
  undamped quasi-Newton trust region in a convex, stiff valley.
- *Overestimated stiffness.* After 1,000 queries the SR1 model's largest eigenvalue (5e11–5.5e12) exceeds the
  finite-difference Hessian's by 3–100×. Secants taken across the power-limit kink and the curved floor are the likely
  source; this is an inference, not measured.

## 2. What limits VALLEY on a fast core

**Host algebra, not the evaluator, sets VALLEY's pace on difo.**
- On the H100 at 12 rows per call, the difo evaluator costs 3.1–3.5 ms per query. VALLEY's host step costs 4.3–4.6 ms
  per query: the SR1 secular update, the dense D×D rotation Q ← QW (D = 185, so O(D³)) and the bisection.
- Host time is therefore 57–58 % of evaluator-plus-host time. Throughput is 122–132 queries/s after compilation,
  against 191–198 for Adam on the same evaluator.
- On the reference evaluator (90–100 ms per query) the same cost is 4 %, invisible in the paper's setting. Removed,
  VALLEY would be evaluator-bound at about 300 queries/s, ~28× the reference instead of 12×. It grows as D³, so it
  bites harder on 4×4 and 5×5 grids.

**On a fast core almost every query goes to four finalists.** The rungs cost 48·500 + 24·500 + 12·1,000 + 6·2,000 =
60k queries.

| | Paper's H100 (~11 queries/s) | difo at ~125 queries/s |
|---|---|---|
| Total in 4 h | ~160k | ~1.8M (b158 logged about 600k by ~5,000 s) |
| Rung share | 37 % | ~3 %, reached in ~8 min |
| Per finalist | ~25k ("about 20k" in the paper) | ~430k, 15–20× the paper's |

So on our core VALLEY's 4-h result depends on what four lanes do with 400k queries each. That is a regime the paper
never measured: its offline-rerun curve gains only 0.023 between 120 and 240 min, at 10k–20k queries per finalist. Two
failure modes would waste the budget, and the pilot cannot see either:
- finalists that stop improving while their radius stays finite, as Adam's did (§1);
- finalists that collapse below 1e-12 and cannot be replaced, because the last cut holds only 2 lanes (6 → 4).

`logs.py` reports both (`finalists[].query_of_last_improvement`, `radius_final`, replacement events) for b154–b166.

**Halving is cheap to hedge.** Where VALLEY reached the 500-query rung, kept lanes' rank there predicts their rank
at the crash (~1,000 queries) with Spearman 0.94 and 0.96, a horizon too short to speak for 4 h. The paper says early
values "barely" predict final ones, and Urania's curves show plateaus ending in sudden drops. At 3 % of the budget,
later or wider rungs cost almost nothing; b163–b165 test that tonight.

**What 12× buys and what it does not.**
- On the clock, difo reached −0.6 in 2.6–3.8 min against 14–23 min for the reference (STATUS, Dec 11).
- At 4 h it will not buy 12× depth: the paper's own curve flattens after 2 h, and the gain must come from the
  allocation of the extra queries or from changes to the step.
- The roughness rule was calibrated to the reference's ~3e-8 scatter. On difo it still fired, on 154 of 23.8k queries
  in c3 (none in c1, c2), because predicted decreases fall below 9e-8 regardless of the evaluator. Those probes are
  wasted on a core whose scatter is ~1e-13. b166 tests switching the rule off.

## 3. Literature

Sources were opened or checked (arXiv, Crossref, publisher) on Dec 11; † marks claims cited from standard knowledge
without re-reading the page. Each entry gives the claim that matters here.

**Curvature steps.**
- Dauphin et al. 2014, saddle-free Newton, https://arxiv.org/abs/1406.2572. Saddles on plateaus are the
  high-dimensional obstacle, and |H|⁻¹ steps escape them. This is VALLEY's |Λ| rule.
- Paternain, Mokhtari, Ribeiro 2019, https://arxiv.org/abs/1707.08028. |λ| with truncation of small eigenvalues
  escapes saddles at a rate free of problem constants: the counterpart of VALLEY's 1e-12 floor.
- Martens 2010, https://www.cs.toronto.edu/~jmartens/docs/Deep_HessianFree.pdf, and Pearlmutter 1994,
  https://doi.org/10.1162/neco.1994.6.1.147. Exact Hessian-vector products cost a few gradients each (basis of P5).
- Transtrum, Machta, Sethna 2011, https://arxiv.org/abs/1010.1449, and Transtrum & Sethna 2012,
  https://arxiv.org/abs/1201.5885. In narrow curved canyons the Gauss–Newton direction rotates fast, and geodesic
  acceleration helps. Our loss is a mean of 50 per-frequency log ratios, so this least-squares structure is available
  (P7).

**Constraints active at the optimum.**
- Nocedal & Wright 2006 †, ch. 15.4 and 17, https://doi.org/10.1007/978-0-387-40065-5. Two points:
  - Penalties add stiff curvature along active-constraint normals.
  - Nonsmooth merits reject good steps along a curved boundary (the Maratos effect; the fix is a second-order
    correction).
- Conn, Gould, Toint 1991 (LANCELOT), https://doi.org/10.1137/0728030. An augmented Lagrangian converges with a
  bounded penalty, because multipliers carry the constraint force (P1, `al` arm).
- Fletcher & Leyffer 2002, https://doi.org/10.1007/s101070100244. Filters accept steps that improve either the loss or
  the violation. Byrd, Nocedal, Waltz 2008, https://doi.org/10.1080/10556780701394169, steer the penalty weight
  adaptively. Byrd, Gilbert, Nocedal 2000, https://doi.org/10.1007/PL00011391, is the trust-region interior-point
  design closest to "SR1 trust region plus power inequalities".

**Many local searches and their allocation.**
- TuRBO (Eriksson et al. 2019), https://arxiv.org/abs/1910.01739. Independent trust regions, each restarted when its
  side falls below a floor: the collapse-and-replace pattern. SCBO, https://arxiv.org/abs/2002.08526, re-centres on
  the best feasible point, or on the least-violating one when none is feasible.
- Successive halving (Jamieson & Talwalkar 2016), https://arxiv.org/abs/1502.07943, and Hyperband (Li et al. 2018),
  https://arxiv.org/abs/1603.06560. How hard to prune depends on early-to-late rank correlation, which is unknown, so
  Hyperband hedges with brackets that prune less.
- ASHA (Li et al. 2020), https://arxiv.org/abs/1810.05934. Asynchronous promotion; no halving barriers.
- PBT (Jaderberg et al. 2017), https://arxiv.org/abs/1711.09846: weak members copy strong ones and then perturb.
  Go-Explore (Ecoffet et al. 2019), https://arxiv.org/abs/1901.10995: keep an archive of distinct states and return to
  one before exploring.
- MLSL (Rinnooy Kan & Timmer 1987), https://doi.org/10.1007/BF02592071. Start a local search only if no better point
  lies within a critical distance: a rule against two lanes sharing one valley.

**Physics and chemistry.**
- Basin hopping (Wales & Doye 1997), https://arxiv.org/abs/cond-mat/9803344, perturbs, re-minimises and accepts by
  Metropolis. Minima hopping (Goedecker 2004), https://arxiv.org/abs/cond-mat/0402136, grows the kick when a basin is
  revisited (P4).
- Parallel tempering (Earl & Deem 2005), https://arxiv.org/abs/physics/0508111. Our "temperature" could be penalty
  steepness or resonance smoothing.
- Continuation: Mobahi & Fisher 2015, https://doi.org/10.1007/978-3-319-14612-6_4, and Wang, Lazarov, Sigmund 2011,
  https://doi.org/10.1007/s00158-010-0602-y. Jumping straight to the sharp problem conditions badly.

**Automated optics and GW design.**
- Urania (Krenn, Drori, Adhikari, PRX 15, 021012, 2025), https://arxiv.org/abs/2312.04258.
  - Setup: constrained BFGS, 1,000 parallel local runs drawn from a Boltzmann-weighted pool with small noise, logistic
    power penalties, 187–463 parameters, about 1.5 M CPU-hours.
  - Loss curves show long plateaus ending in sudden drops, a warning about early pruning.
  - Fewer than ~100 frequency points produced spurious resonances on the grid points, consistent with our coarse-grid
    misranking.
- Melvin (Krenn et al. 2016, https://arxiv.org/abs/1509.02749), Theseus (Krenn et al. 2021,
  https://arxiv.org/abs/2005.06443) and PyTheus (Ruiz-Gonzalez et al. 2023, https://arxiv.org/abs/2210.09980, 100
  experiments). The field moved from combinatorial search to continuous optimisation followed by pruning.
- Liang & Johnson 2013, https://dspace.mit.edu/handle/1721.1/82939. A Lorentzian frequency average of a high-Q
  response is better posed than a single-frequency target.
- Aspelmeyer, Kippenberg, Marquardt 2014, https://arxiv.org/abs/1303.0733. A cavity depends on detuning only through
  detuning/linewidth, so curvature in a raw phase coordinate grows roughly as finesse² (our inference). This fits the
  cavity-phase stiffness the replay measured.

**Noise.**
- Sun & Nocedal 2023, https://arxiv.org/abs/2201.00973. Relaxing the ratio test by r·ε_f stops noise-driven radius
  collapse.
- Shi, Xie, Byrd, Nocedal 2022, https://arxiv.org/abs/2010.04352. Form secant pairs only above noise.
- Moré & Wild 2011 (ECnoise), https://doi.org/10.1137/100786125. Estimate ε_f directly. That would set difo's
  roughness threshold near 1e-13 instead of the reference's 3e-8.

## 4. Ranked proposals

The overnight batch already covers run-to-run noise (b162), 192 lanes (b163), late rungs 2k/4k/8k/16k (b164), both
together (b165) and the roughness rule switched off (b166). The proposals below are new. Effect sizes are priors to be
tested, not measurements. Every check reads at 4 h on the ten Round 4 cases with official seeds, paired with b158,
with b162 − b158 as the run-to-run noise. Code changes go into `lab/valley/` only after b154–b166 retire, or into a
copy deployed under a new package name. ★ marks proposals cheap enough for the next overnight batch.

**P1 ★ Kink-free power merit (`--penalty-form quad --power-margin m`).**
- *Hypothesis.* Finalists stall where a port power meets its limit, as the paper says. Removing the kink from the
  optimizer's merit lets curvature and radius survive there.
- *Mechanism.* At 300–1,000 queries, 17–21 % of consecutive VALLEY trials flip feasibility, and its excursions stay
  within 1 % of the limit (§1). The squashed ReLU jumps from slope 0 to slope 1 at u = 1. An SR1 secant taken across
  that jump records a spurious eigenvalue, and the ratio test then shrinks the radius.
- *Change.* Keep the stock limits and physical feasibility (aux `is_feasible`, which does not depend on the penalty;
  checked with weight 2 on difo). Optimise ψ(u) = w·[u − (1 − m)]₊² summed over the power terms. This is C¹ at the
  boundary, keeps growing far above it, and places the merit's optimum about m inside the limit.
- *Implementation.* A new `lab/valley/penalty.py` returns `fn(value, threshold)`. `evaluator.make_objective` passes it
  to `obj.set_penalty_fn` (difo supports the hook), selected by new `runner.parser()` flags `--penalty-form
  {squashed,quad,al}` and `--power-margin`. The `al` arm keeps per-term multipliers λ ← max(0, λ + w·(u − 1)) in
  `Allocation`, updated at each rung and every 2k finalist queries.
- *Cost and effect.* About 60 lines, one 10-job batch per arm; 0.00–0.04, and only if finalists stall.
- *Decisive check.* `logs.py` on the new batch against b158: replacement events, finalists' last-improvement query and
  final radius, and boundary flip rate; then the paired mean.
- *Risk.* m and w trade sensitivity for margin; by our estimate (shot noise ∝ P^−1/2) deep designs gain at most ~2e-3
  in loss per percent of power. A quadratic penalty that keeps growing may also slow the repair phase, whose starts
  are 22–51 % infeasible. If so, switch the merit at the last rung and re-evaluate the incumbent then
  (`--penalty-from-rung 4`). Test the scales on one case first.

**P2 ★ VALLEY-refined donor pool (lib-v7v), no code change.**
- *Hypothesis.* The paper's refined library is worth 0.07 (0.06–0.08) over the released designs, and "the
  best-converged donors finish better". Our 48-donor pool is lib-v6, refined by our Adam-era method (median −0.72),
  while VALLEY reaches about −0.9 on unseen Round 4 topologies.
- *Implementation.* Run the unchanged runner on the 48 pool topologies (`--allow-target-donor --core difo --budget
  3600`, topology seeds from each entry's `source` result.json). Each pool topology's own design is in the pool, so
  this continues from it and from the others transferred onto it, the paper's procedure. Add the endpoints with the
  `lab/lib6/build_lib.py` pattern; Round 4 topologies stay absent.
- *Cost and effect.* 48 H100-h; 0.02–0.05, less than the paper's 0.07 because lib-v6 is partly refined.
- *Decisive check.* The same Round 4 batch with lib-v7v against b158, using two draws because the pool changes every
  lane's start.
- *Risk.* On Dec 6, tripling lib-v6's deep donors did not move the Adam-era arms. That was a different step rule,
  whose binding limit was the step, not the arrival.

**P3 ★ Host linear algebra off the critical path (`--host-workers N`, then `--host-linalg jax`).**
- *Hypothesis.* More queries per finalist help. The 192-lane and late-rung arms tonight tell whether queries or
  allocation bind.
- *Mechanism.* VALLEY on difo spends 4.3–4.6 ms per query on host algebra against 3.1–3.5 ms in the evaluator (§2), so
  it runs at 122–132 queries/s where the evaluator alone would allow about 300.
- *Implementation.* Step 1 (`--host-workers`) runs each lane's `consume` and `propose` in a thread pool inside
  `runner.Run.query` (NumPy BLAS releases the GIL, with OPENBLAS threads = 1 per worker). Lanes are independent, so
  results are bitwise identical to the serial loop (keep run-level bests, curves, logs and the `FALLBACKS` counter
  serial): no science risk, and a unit test can assert it. Step 2
  (`--host-linalg jax`) keeps each lane's Q on the device and applies the rotations of one chunk as one batched fp64
  `jnp.matmul`.
- *Cost and effect.* Step 1 is ~30 lines plus a test and matching `--cpus-per-task`; 1.6–2.4× queries, whose loss
  value b163–b165 will show.
- *Decisive check.* Queries/s and bitwise-identical lane traces at equal query counts.
- *Risk.* Step 1 is low risk; step 2 changes rounding, so lanes diverge chaotically from the serial run.

**P4 ★ Never idle a finalist: wider reserve and restart kicks (`--reserve all --collapse-kick σ`).**
- *Mechanism.* At ~125 queries/s, the rungs take about 60k queries (3 % of a 4-h budget). Each of the 4 finalists then
  gets about 400k queries, 20× the paper's. A collapsed finalist is replaced only from the last cut, which holds just
  2 lanes. After two collapses it keeps querying at radius < 1e-12 until the clock ends.
- *Implementation.* In `lanes.Allocation`, keep every paused lane in a reserve sorted by `rank`, not just `last_cut`.
  When the reserve is empty, or with `--collapse-kick` set, restart the collapsed lane in place: curvature back to the
  prior, radius 0.1, y moved by σ along a random unit vector over tuning coordinates only. σ doubles whenever the lane
  returns to its old best within 1e-4, as in minima hopping (Goedecker 2004). Log `kick` events.
- *Cost and effect.* About 40 lines; 0–0.03, only if collapses occur.
- *Decisive check.* Count replacement events and collapsed query-hours in b158/b162 with `logs.py` before building
  anything. If collapses are rare, skip P4.

**P5 Exact curvature refresh for finalists (`--hvp-refresh k:every`).**
- *Hypothesis.* Late in a finalist's life the SR1 model's stiffest eigenvalues are stale or inflated: 3–100× the true
  Hessian's after 1,000 replay queries. Exact curvature along the cavity-phase directions would let finalists step
  longer along the floor and shrink the radius less often.
- *Implementation.* `ValleyStep.refresh(hvp, k)` in `step.py`, called from `runner.Run.query` every 2,000 finalist
  queries or after 64 collapsed queries: k = 10–20 Lanczos steps with forward-difference Hessian-vector products (one
  query each at h = 1e-8; the replay's h = 1e-6 and 1e-8 agree on the top eigenvalue within 30 %), then replace the
  model's eigenpairs in the Ritz subspace. A JAX forward-over-reverse product is cleaner if difo exposes the loss.
- *Cost and effect.* 10–20 queries per refresh, under 1 % of a finalist's budget; 0–0.03.
- *Decisive check, offline and on CPU.* Continue three Round 4 finalist states from b158 for 5k queries each, with and
  without refresh, and compare the ρ distribution and the loss gain.
- *Risk.* A periodic refresh partly undoes forgetting, which is worth 0.09 in the paper. Refresh only directions the
  Lanczos run resolves.

**P6 ★ Fill the batch in the finalist phase (`--min-active 12`, later `--radius-fan 3`).**
- *Mechanism.* With 4 finalists the evaluator receives 4-row calls. On the H100 a 4-row call cost ~19 ms and a 12-row
  call ~37 ms (Adam pilot), so 3× the lanes cost about 1.9× the wall time.
- *Implementation.* Step 1 changes the floor in `Allocation.advance` from `max(4, …)` to a flag. Step 2 has each
  finalist propose trials at Δ, Δ/8 and 4Δ in one call and keep the best that passes ρ > η, which is a parallel search
  over the radius. SR1 then updates with all three secant pairs. Step 2 needs P3.
- *Cost and effect.* Step 1 is one line; 0–0.03, as a hedge against pruning slow valleys (Urania's plateaus).
- *Decisive check.* Against b158, and against b164 (late rungs), which tests a related hedge.
- *Risk.* Fewer queries per finalist if queries bind.

**P7 Cavity-phase coordinates and Gauss–Newton prior (exploratory).**
- *Mechanism.* The replay's stiffest Hessian directions are sums of the two tunings facing across one cavity, its
  round-trip phase (§1). VALLEY spends its first ~100 queries learning that curvature from B₀ = 1e-3·I.
- *Implementation.* A chart option in `chart.py` (`--tuning-basis cavity`) that maps each pair of facing mirror
  tunings to their sum and difference, scaled by a start-time finesse estimate. Alternatively, B₀ = JᵀJ from the 50
  per-frequency residual gradients.
- *Cost and effect.* Medium; mostly earlier depth, little at 4 h, hence ranked last.

**Not recommended.** Coarse frequency grids for ranking or finalists: our deep-endpoint check found coarse winners at
full-grid ranks 20–22, and Urania saw spurious resonances below ~100 points. Adam variants: the step gap (§1) is the
paper's 0.86, and the Dec 1–6 plateau of the Adam-era arms holds at 4 h.

**For the next overnight batch.** P3 step 1 (identical results, more queries) together with P1 (quad, m = 1e-3, w =
30) and P6 step 1 on Round 4; P2's harvest on the 48 pool topologies in parallel; P4 only if b158/b162 show collapses.
