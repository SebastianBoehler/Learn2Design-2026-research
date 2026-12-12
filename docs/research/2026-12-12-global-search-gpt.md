# Can short, unsuccessful descents teach us where to start?

**We recommend a boundary-first restart that learns which side to favor from discarded VALLEY lanes.**
Keep the surviving lanes. Estimate the preferred side of each bounded coordinate from the first cut.
Draw new combinations near those faces, randomize free angles and let fresh lanes release unhelpful bounds.
We measured a signal in *where winners end*. We have no intervention result on *how well new starts do*.

The falsifier is cheap. If random sides work equally well at matched distances and cost, drop the claim of
useful online learning. If neither improves the full-grid feasible tail over ordinary starts per unit time,
deprioritize this initializer at the measured horizon.

## Where the gap opens

We used the [Krenn follow-up](../../.journal/2026-12-12-mario-krenn/follow-up.md) first-passage diagnostic.
All observations below are **measured** on the first completed local pairs available for this analysis.
[Raw root](../../.journal/day-review-20261011/fused2/data/lab/raw/) contains these directories.

| Panel | Uniform | Donors | Cases | Uniform minus donor loss at four hours, mean ± SE |
|---|---|---|---|---|
| Round 4 | b173-i075-r4-fer | b163-i075-r4-fer | r4-c1-s506450585, r4-c2-s1143438682 | +0.364 ± 0.077 |
| Harvest | b178-i075-harvest2 | b167-i075-harvest2 | h7-c1-s1 through h7-c5-s1 | +0.437 ± 0.126 |

Each case directory contains `result.json` and locally retained `queries.jsonl.gz`. We checked topology,
topology seed, optimizer seed, full scored query counts and every lane's best feasible sensitivity.
All used the same fast core, `differometor_fast` 0.1.0, source SHA-256 prefix `6ff71c25`. The chart,
runner, starts and lanes source hashes differ across arms. Harvest used **192 uniform vs 48 donor** lanes.
Round 4 used 192 each. These are paired package observations. The harvest panel is incomplete.
SE means sample standard deviation over topology differences divided by the square root of the case count.
These are descriptive errors on exposed cases. Repeats, ordered completion and shared libraries limit inference.

![First-passage curves and funded lane counts](../../.journal/day-review-20261011/fused2/valley-20261212/gpt/passages.png)

**Measured cumulative hits.** Each entry is “funded at q · hits below 0 / −0.5 / −0.9”.
Divide each hit count by the original column size for the fraction of all starts. We count a hit once,
even if the lane is later cut. Funded means receiving at least q scored queries, including replacements.
The last row counts all hits by the clock. We do not impute what a paused lane would have achieved.

| Lane q | Round 4 uniform /384 | Round 4 donors /384 | Harvest uniform /960 | Harvest donors /240 |
|---|---|---|---|---|
| 500 | 384 · 0/0/0 | 384 · 53/4/0 | 960 · 0/0/0 | 240 · 50/9/0 |
| 2,000 | 96 · 0/0/0 | 96 · 120/50/0 | 240 · 3/0/0 | 60 · 86/42/0 |
| 4,000 | 48 · 3/0/0 | 48 · 120/50/1 | 120 · 10/0/0 | 30 · 86/42/1 |
| 16,000 | 32 · 9/1/0 | 39 · 120/50/8 | 78 · 22/2/0 | 26 · 86/42/5 |
| 32,000 | 32 · 10/2/0 | 36 · 120/50/9 | 69 · 24/2/0 | 26 · 86/42/6 |
| Four hours | 11/3/0 | 120/50/10 | 27/3/0 | 86/42/7 |

By the first cut, 353/384 uniform Round 4 starts were feasible vs 373/384 donors. Yet 0% vs 13.8%
crossed zero. The corresponding harvest fractions below zero were 0% vs 20.8%. Even among the lanes
funded to 2,000, Round 4 had 0/96 vs 96/96 below zero. The initial gap precedes any allocation decision.
Later retirement can still matter. A donor-tail slope cannot price additional uniform draws here.

## A physical hypothesis we can test without a detector library

Fast relaxation may repeatedly drive some couplings close to open or closed and leave other coordinates
undecided. A weak design can teach us *which variables move and how far*, even when its joint configuration
is poor. We expect site-specific reflectivity bias to matter more than site-specific mass bias. This is a
prediction about the distribution of parameters. It does not identify a resonance, a power constraint or
a causal optical mechanism. A box face is distinct from a binding inequality in the simulator.

For a nonperiodic bounded scalar let u be its physical fraction of the interval. Use signed proximity
z = sign(u − ½) × [−log(2 min(u, 1−u))], clipping the logarithm at double precision. A uniform box gives
equiprobable sides and exponential absolute proximity with unit mean. Conditional on side, an exponential
is the maximum-entropy density with a specified mean on the positive half-line. Thus a simple independent
energy model is linear in absolute proximity on each side, with a different slope for each side and site.
The empirical distribution after a finite descent need not be thermal. Our score model takes one uniform
pseudo-observation per coordinate to keep both sides defined. The proposed sampler needs no fitted parameters.

**Measured exploratory test.** On each of seven distinct symmetry orbits, we took the current accepted points
of the 96 uniform lanes cut at 500 queries, including infeasible ones. No winner contributed to its own
predictor. We scored the subsequent uniform winner and, separately, the donor winner on the same topology.
For each nonangular coordinate we integrated squared error of the predicted cumulative distribution against
the step function at the observed z, the [continuous ranked probability score](https://doi.org/10.1198/016214506000001437).
Equivalently this is E|Z−z| − E|Z−Z′|/2 for independent draws. Average coordinates within a design, then
weight topologies equally. Negative differences favor the proposed sampler. Units are signed log proximity,
**never sensitivity loss**. These same cases informed the choice among controls.

| Measured difference for cooled, shuffled rejects vs control, mean ± SE | Uniform winner | Donor winner |
|---|---:|---:|
| Unchanged shuffled rejects | −0.434 ± 0.079 | −0.850 ± 0.032 |
| Equally cooled box-uniform prior | −0.931 ± 0.140 | −1.377 ± 0.045 |
| Same absolute log proximity, random side at each site | −0.350 ± 0.082 | −0.495 ± 0.023 |
| Cooled rejects pooled within property, losing site information | −0.123 ± 0.043 | −0.191 ± 0.048 |
| Continue each sorted quantile's displacement from uniform for another interval | −0.130 ± 0.015 | −0.287 ± 0.017 |

We used 96 midpoint quantiles of the runner's 0.1% margin box for the last and second controls.
The random-side control gives equal weight to each z and its reflection −z.
The cooled shuffle's mean score for uniform winners was 5.556. The chart-uniform score was 6.959
(integrating 16,384 midpoint radii or scalar phases with the chart's log transforms). The largest
site-specific gain was in reflectivity. Power went the wrong way against uncooled shuffling, 5.77 vs 4.61.
We keep one generic transform for the intervention to avoid fitting per-property exceptions.

**Adversarial checks, measured.** The exponential fit tied plain empirical shuffling on uniform winners
(−0.0004 ± 0.0054). A [Chow–Liu dependence tree](https://doi.org/10.1109/TIT.1968.1054142) on the nearest-side
bits lost 4.70 ± 1.14 nats of log likelihood to independent side probabilities per uniform winner. This can
reflect finite-sample overfitting. It says little about continuous phase coupling. Across uniform lanes funded
to 16,000, rank correlation of the exponential model's score minus ideal uniform score with final loss had
median 0.24, range −0.04 to 0.75. Unequal lifetimes remain a confound.

We also reconstructed physical donor placements before chart conversion, checking lib-v6 SHA and every
lineage entry. Mean absolute log proximity was 2.86 ± 0.06 for rejected uniform reflectivities vs
16.47 ± 0.26 for donors, and 1.24 ± 0.03 vs 12.15 ± 0.23 for mass. Even doubling distances in z leaves
a large gap. Among donors, the fitted score advantage relative to ideal uniform differed by just
−0.010 ± 0.010 between hits below zero by 500 and misses. We would not rank starts by this signal.
Donors were used for diagnostics only. The method has no offline inputs.

## Which faces are inherited?

For this comparison only, we use [Fable’s definition](../../lab/valley_next/transfer/boxfaces.py) of a
face, within 1% of the range in log coordinates for mass and length and linear coordinates for reflectivity.
We reconstructed uniform starts from the saved seed and margin. Measured occupancy in percent, mean ± SE
across the same seven topologies, gives an important warning about the proposed start distribution.

| Parameter | Uniform | Rejected at 500 | After cooling | Donor starts |
|---|---:|---:|---:|---:|
| Mass | 9.4 ± 0.04 | 13.7 ± 0.5 | 26.6 ± 0.5 | 81.0 ± 0.9 |
| Length | 10.0 ± 0.3 | 24.6 ± 0.5 | 49.3 ± 1.0 | 88.5 ± 0.7 |
| Reflectivity | 1.9 ± 0.04 | 23.7 ± 0.6 | 42.1 ± 0.7 | 80.0 ± 0.3 |

Donors heavily favor the high-mass side, 70.7% upper vs 10.3% lower as shares of all masses.
Among donor lanes funded through 4,000, we compared each endpoint coordinate on a face with its own start
and every other funded start at that site. Excess same-face matches over that null were 23.7 ± 1.6
percentage points for mass, 40.7 ± 1.8 for length and 17.2 ± 1.1 for reflectivity. Inheritance survives
the control for shared site preferences. Selection of funded lanes precludes a causal interpretation.
A start that gets the side wrong could trap a lane. A start that preserves joint structure may beat a shuffle.

## One intervention in the runner

The move **doubles absolute log proximity**. If a coordinate relaxes toward a face at a constant
fractional rate, its slack decays exponentially. Over another equal interval, a trajectory that started at
the midpoint would square its current normalized slack. We apply that extrapolation once. We call this
cooling only by analogy. We do not change the objective or sample a thermal equilibrium. Real coordinates
start at different distances, can change sides and may lose useful gradients near either limit.

Our initial proposal was to launch these cooled permutations directly. [Fable’s critique](2026-12-12-global-search-board.md)
and the occupancy measurements above changed our recommendation. Even a useful direction may fail when too
few coordinates reach the boundary. We now use the cooled points to propose *sides* and test concentration
independently. The high occupancy is a benchmark-informed experimental setting, not a universal constant.

Estimated design sizes use the existing Round 4 schedule and [Fable’s proposed inset](2026-12-12-transferable-global-search.md).

```text
Start 192 physical-uniform full lanes. Advance to the 500-query cut as usual.
Keep the top 96 with their full optimizer state. Save the current bounded points of the other 96.
For each nonangular column j, independently permute its rejected row indices.
    u = normalized physical value from that column
    a = 2 * min(u, 1-u)^2
    cooled = a if u <= 1/2 else 1-a, moved inside by machine epsilon
    convert cooled back to physical units, then normalize in log units for log scalars
    choose upper if this normalized value exceeds 1/2, otherwise lower
    with probability 0.8 set distance to that side to 0.001
    otherwise use sin²(t), t uniform from arcsin(sqrt(0.01)) to π/4
    map back to physical units, exponentiating log scalars
Convert to Chart.inverse and rotate each polar vector to an independent uniform chart angle.
Spawn 96 full Lane objects with fresh ValleyStep, radius, RNG and no inherited secant or score.
Run these children alone to 500. Keep their best half, keeping original survivors unchanged.
Merge both survivor lists at equal age. Apply Allocation at 1000, 2000, 4000, then to the clock.
```

Use the ordinary VALLEY ratio test, symmetric rank-one updates, forgetting, saddle-free solve, penalty
and feasibility accounting throughout. Archive all scored feasible samples, including trials and parents.
Reject invalid inputs explicitly. Record the parent matrix or its reproducible seed and ordered parent IDs,
the original source and topology, and each child's distinct optimizer stream. There is one extra cohort only.
The [bounded sampler](../../lab/valley_next/gpt/launch.py) implements the matched interventions using
[the cooled permutations](../../lab/valley_next/gpt/transport.py). Measured on the seven saved reject pools,
36.5 ± 0.7% vs 79.7 ± 0.1% of all nonangular coordinates landed on faces. We verified identical distances
between side arms, identical sides between concentration arms, and strict interior bounds. This checks launch
geometry only. Angle assignment, runner integration and performance testing remain open.

Estimated full-grid cost to the last cut is 360,000 rows, compared with 240,000 for the stock schedule.
The extra 120,000 is about 5.2–5.5% of the measured b173 query totals. The resulting 18 finalists change
batch packing, so use elapsed time. The clean intervention control replaces the children with the same
number of fresh random starts under that exact schedule. Also compare against spending the clock directly
on wider independent search. No coarse evaluations are needed. If coarse probes are used later, train only
on their points, charge all overhead, and start every full lane with fresh curvature.

## Cheapest decision-changing experiment

**Estimated diagnostic.** Reuse saved first-cut rejects. Cross concentration (per-site occupancy observed
after cooling vs 0.8) with side (independent fair coin vs learned) in four blocks of 96 children each. Use
identical angles, interior draws and random streams. Keep non-face draws outside the face region. Otherwise
the arcsine prior quietly adds face hits. Apply the same retirement policy in all cells. Compare first-passage
fractions and continuous best feasible loss by block. Report the fractions of starting faces released and
new faces acquired. Cut within each cell, never across cells.

The first read at 500 full queries per child costs 192,000 extra rows per case, about 20–21 minutes at the
measured mean b173 rate. Include 96,000 original probe rows for 288,000 total, about 30–32 minutes. If no
arm crosses zero, retain the continuous read and extend to 2,000 with cuts at 500 and 1,000. Total through
that read is 480,000 rows including probes, about 50–53 minutes. These estimates exclude extra compilation.

Estimate the side effect within each concentration and their interaction. If learned sides lose or tie, drop
the learning claim. Compare with direct random faces **without** probe time at a common deadline. If the
gain over ordinary starts vanishes on the clock, the added complexity has no demonstrated value. If uncertainty
spans useful gains and losses, call it unresolved. Compare unmodified cooled shuffles and intact rows with
randomized angles to diagnose a positive result. Donor shuffles retain global counts and may retain angles.
Success there alone cannot establish library independence. We would defer Fable’s proposed elite weighting
until a matched follow-up shows that selecting deeper parents adds value.

A higher rate of bound hits with vanishing pullback gradients and no deeper feasible tail is a failure.
Keep the four-hour question separate. Compare the complete policy with ordinary, chart-uniform, wider,
probe-and-refine and donor controls on held-out symmetry orbits. Pair topology and optimizer seeds, average
repeats within topology, report case differences, paired uncertainty, missing runs and full wall times.

## What nature actually optimizes

**We reject automatic relaxation to the global minimum.** An isolated system conserves energy. Dissipation
can lower a potential, but a gradient flow obeying dE/dt = −‖∇E‖² can stop in any stable well.
At fixed temperature and volume, equilibrium favors low Helmholtz free energy. Equilibration itself can be slow.
A running detector is driven, and the loss we minimize is a design criterion, not its microscopic Hamiltonian.

| Cited precedent and historical connection | Implication for the search |
|---|---|
| [Metropolis et al., 1953](https://doi.org/10.1063/1.1699114) sampled interacting particles. [Kirkpatrick et al., 1983](https://doi.org/10.1126/science.220.4598.671) borrowed physical annealing for optimization. [Hajek](https://doi.org/10.1287/moor.13.2.311) links logarithmic cooling to barrier depth in a finite-state setting. | Uphill moves can help escape. An asymptotic cooling law gives no useful deadline here. |
| [Supercooled liquids](https://doi.org/10.1063/1.5034091) can remain metastable. [Crystal nuclei](https://doi.org/10.1038/35099513) must pay an interfacial cost before bulk growth wins. | A donor might supply a correlated nucleus. Compare intact rows with independently shuffled columns to test this. |
| [Protein folding](https://doi.org/10.1002/prot.340210302) can combine a broad energetic bias toward a native structure with rough traps. Evolution can select sequences with reduced frustration. | Test for a funnel first. Our design objective has no comparable selection history guaranteeing easy folding. |
| [Holland’s genetic algorithms](https://doi.org/10.7551/mitpress/1090.001.0001) ([1975 origin](https://doi.org/10.1016/S0022-5193(05)80252-8), 1992 edition) translated inheritance, recombination and selection into adaptive search. [Deaven and Ho](https://doi.org/10.1103/PhysRevLett.75.288) recombined and relaxed molecular structures. [Cross-entropy optimization](https://doi.org/10.1007/s11009-006-9753-0) fits laws to selected samples. | Our narrow hypothesis is that even the *discarded* partial trajectories teach useful side preferences. [Maximum entropy](https://doi.org/10.1103/PhysRev.106.620) supplies a statistical control. |
| [Wavefront shaping](https://doi.org/10.1364/OL.32.002309) optimizes interference by controlling incident phases. | A test for a reusable resonance would hold the bounded pattern fixed, scramble phases and measure how often short descents recover the same spectral feature and feasible depth. Similar power alone cannot identify it. |
| [Atomic basin hopping](https://doi.org/10.1021/jp970984n) and [minima hopping](https://doi.org/10.1063/1.1724816) follow perturbations or dynamical escapes with relaxation. [Eigenvector following](https://doi.org/10.1063/1.442352) and the [dimer](https://doi.org/10.1063/1.480097) locate saddles. [Climbing-image bands](https://doi.org/10.1063/1.1329672) connect known endpoints. | Compare escape plus relaxation against a fresh lane. A soft direction can cross an inequality, and finding a saddle says little about its neighbor's depth. |
| [Parallel tempering and population annealing](https://arxiv.org/abs/1104.1138) exchange or replicate states. [Annealed Langevin](https://arxiv.org/abs/1907.05600) uses scores at decreasing noise. [Local entropy](https://arxiv.org/abs/1611.01838) rewards broad wells. | Demand mixing or new independent families per time. Explicit noise faces stiffness. Broad wells could hide narrow resonances. |
| [Quantum annealing](https://arxiv.org/abs/cond-mat/9804280) permits tunneling via a transverse field. A [quantum glass model](https://arxiv.org/abs/0806.4144) has an exponentially small gap. | Tunneling is no general shortcut. Imaginary-time projection below is a different mathematical operation. |

For a feasible basin B, equilibrium mass would scale with ∫_B exp(−βL) dx. In a flat-well approximation
its free energy is L_B − β⁻¹ log(volume B), relative to a chosen measure. A narrow, deep well can carry
little mass. Under finite descent we instead observe ∫ P(hit by q given x and policy) p_start(x) dx.
Changing coordinates, noise, funding and wall time changes this probability. The measured 3/192 b173 case-one
hits are consistent with a small catchment or slow access. They do not measure equilibrium entropy or a barrier.

**Cited context.** [Ament, Table 2](https://arxiv.org/abs/2612.12932) reports a 0.58 loss gap (95% interval
0.50–0.67) replacing donors by 48 Sobol starts in [offline reruns](../publications/preprint-202612/related/valley-2612.12932v1.tex).
Our [theory analysis](2026-12-12-valley-theory-fable.md) measures over 15 decades of curvature, 7–26 near-binding limits,
useful donor ranks around 2,000–4,000 queries and a donor-tail gain near 0.023 per doubling. For [Opus’s handoff](2026-12-12-global-search-board.md),
the [ledger D1](../publications/preprint-202612/claim-ledger.md) cites 0.20 coarse cost and snapshot Spearman ≥0.993.
[FL1](2026-11-28-fl1-result.md) found the coarse winner 20th–22nd on the full grid on two of four deep panels.
Give random discarded and selected probes equal fresh continuations and charge compilation, host updates and resets.

## Transfer and reproduction

Freeze the transform, cutoff policy and seed pairing before changing families. Use full-precision feasible
loss, report failure to find feasibility separately and match both gradient calls and elapsed time in separate
comparisons. Compare against identical VALLEY with uniform and chart-uniform starts and the domain baseline.

- [Andreassen et al., top88](https://doi.org/10.1007/s00158-010-0594-7). Use the public density-filtered beam
  compliance problem with its volume inequality. A proposed 60 × 20 mesh gives 1,200 bounded densities.
  Hold out loads and supports. Compare with the published optimality-criteria update. Predict benefit where
  sites consistently become solid or void. Freeze the same penalty and feasibility check across search arms.
- [Addis et al., equal disks in a square](https://doi.org/10.1287/ijoc.1080.0263). Proposed negative control
  with 100 disks, 200 center coordinates and a common radius. Maximize radius under smooth squared-distance
  and wall inequalities. Randomly relabel disks between trajectories. Exchangeable coordinates should weaken
  the site signal. Compare intact restarts and independent shuffles. A loss here narrows transfer to problems
  with stable coordinate roles. Report the feasible radius against public packing results.

Run from the root with `.venv/bin/python -m lab.valley_next.gpt.MODULE` for `passages`, `faces`, `dependence`,
`transport`, `starts`, `launch`, `figure` and `funnel` in order. The first uses three CPU workers. The rest run serially.
[Local results](../../.journal/day-review-20261011/fused2/valley-20261212/gpt/) contain per-case receipts,
including passage fractions and funding in `r4.json` and `h7.json`. The placement audit reuses
`lab.valley_next.transfer.inherit.faces` and needs `fused2/data/assets/lib-v6.json`.
No optimization or cluster run was launched for this note.

## Do good endpoints cluster?

**Measured** by [funnel.py](../../lab/valley_next/gpt/funnel.py) on best feasible endpoints funded to ≥16,000.
We used the uniform runs above and all ten b165-i075-r4-fer cases, which had only a 2,000-query cut.
We correlated loss with Euclidean distance to the matched b163 or b167 winner, excluding matching donor lineage.
Positive Spearman means better endpoints lie closer. Chart uses canonical inverse coordinates. Box drops angles
and normalizes mass and length logarithmically. For specificity, subtract mean squared distance to other
reference lanes funded through 4,000 from squared distance to the winner. This cancels each point's squared norm.
The last column correlates all within-run pair distances with pair mean loss rank. SE is across topologies.

| Measured mean ± SE | Chart | Box | Box, specificity | Box, pairs |
|---|---:|---:|---:|---:|
| Uniform, 110 endpoints on 7 cases | −0.088 ± 0.081 | −0.261 ± 0.081 | +0.012 ± 0.083 | −0.354 ± 0.088 |
| Donor b165, 954 on 10 cases | −0.025 ± 0.025 | +0.123 ± 0.024 | +0.070 ± 0.023 | +0.072 ± 0.026 |

The apparent reversal for uniform starts mostly disappears with the specificity control. We see weak structure
within donor endpoints but no common direction to follow across launch laws. Different funding and endpoint
selection matter. We do not know the ground states. This test cannot exclude several funnels
or a stronger relationship in a response coordinate.

## Physics synthesis and run order

**Run the boundary experiment first.** It tests entry before selection, where the observed gap already exists.
Then test branching with a fixed number of walkers, inspired by [diffusion Monte Carlo](https://doi.org/10.1063/1.431514)
and [Feynman–Kac particle systems](https://doi.org/10.1051/ps:2003001). Imaginary-time evolution
∂τψ = DΔψ − (V−Eref)ψ combines diffusion with differential survival. With initial overlap, excited components
decay relative to the ground mode as exp(−τ times the spectral gap). At finite D this mode can favor wide wells.
[Gaussian smoothing](https://arxiv.org/abs/2203.05717) solves the heat part alone, with variance 2Dτ.
Neither operation guarantees a finite population visits every basin.

Proposed approximation. At 4,000 queries keep exact parent continuations. For each live lane take the mean
penalized loss at the current iterate over the last 2,000 queries, counting rejected moves as stays.
Give spare offspring slots to parents by
systematic resampling with weights exp[−β(E−min E)]. Choose β to match the effective sample size
(Σw)²/Σw² of ordinary halving when attainable. Perturb children by a random chart displacement of norm 1e−9. Refresh gradients without a
secant across the jump, then let VALLEY relax them. This is biased optimization on trajectories. The drift,
memory and selection preclude claiming a physical ground-state simulation. Track unique families and feasible
best improvements. [Fable’s replay](../../.journal/day-review-20261011/fused2/valley-20261212/transfer/retire.json)
estimates 62.8% and 73.8% recoverable b173 queries at costs +0.0044 and +0.0139 before reuse. Hold retirement
fixed. Abandon branching if buying siblings fails to beat distinct paused parents and fresh starts at equal time.
