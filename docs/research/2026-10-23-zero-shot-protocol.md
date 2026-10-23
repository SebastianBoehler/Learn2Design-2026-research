# Zero-shot (no-donor) start strategies: pilot protocol draft (2026-10-23)

Status: **draft, nothing submitted.** Code in `.journal/day-review-20261011/fused2/` (`zero_shot.py`,
`zs_samplers.py`, `zs_audition.py`, `zs_deflate.py`, `zs_cli.py`, `homotopy_runner.py`), tests in
`lab/tests/test_zero_shot.py`, job lines in `fused2/zs_jobs.txt`.

## Question

How much of the donor advantage (arm A, library v1, vs arm B, empty library) can a no-donor run recover
by search design alone? The mechanism analysis (`2026-10-20-mechanism-analysis.md`) says A's edge is a
discrete skeleton (series-circulator pair, 10 g wall/coupler light cavity, heavy back-action) that B
rarely finds, not stored light. Each arm attacks that differently: breadth (Z3), basin diversity (Z4, Z5),
physics rules (Z1) and an easier landscape first (Z2).

## Arms (all broadband, 7200 s objective budget, same start-up and compile overhead as one normal run)

| arm | what it does | flags |
|---|---|---|
| B | S2fTX, empty library: 1024-row screen, 16 natives straight into the main loop | `--library assets/lib-empty.json` |
| A | S2fTX, library v1 (the reference with donors) | default |
| Z3 | wide audition: 16 x 1024 physics-sampler starts (screen capped at 25 % of budget), 200 diverse natives, audition rungs 512/96/32 with natives unprotected, admission by merit | `--start-sampler physics --screen-scale 16 --natives 200` |
| Z1 | Z3 with the structure prior as sampler (rules below) | `--start-sampler structure --screen-scale 16 --natives 200` |
| Z4 | Z3 + MLSL dedup before each rung and at admission (critical radius r0 = median NN distance in u, halved per rung) | `... --dedup mlsl` |
| Z5 | B's start, then deflation: stagnated chains (no gain for 3 % of budget and >= 50 steps) archive their basin, add a Gaussian bump (sigma 0.03 RMS u, height 1) to the optimizer's gradient only, and restart from a physics start; commit picks from archive + chains | `--deflate` |
| Z2 | power homotopy: 30 % of B at 4x the power limits (no donors, top 32 distinct designs dumped), the rest at the official limits with those designs as a self library (own topology allowed); phase-2 budget pays phase 1's start-up overhead | `homotopy_runner.py --fraction 0.3 --margin 4 --top 32` |

Physics sampler marginals (no design knowledge): reflectivity a mixture of high-R (1-R log-uniform
1e-12..1e-1, p 0.5), near-transparent (R log-uniform 1e-12..1e-1, p 0.25) and uniform (p 0.25); laser power
density 3u^2 on the range; lengths and masses log-uniform over the bounds; tunings, angles, dB uniform.

Structure prior (Z1), rules from the mechanism note only: one directional-beamsplitter cell per start (a
second one with p 0.5) gets two km arms at the 4000 m bound with a 1-R 1e-3..4e-3 coupler on the cell side
and a high-R end (1-R 1e-12..1e-5; coupler if the end is a laser port), plus, on a third side, a light cavity
(0.1-60 m, coupler 1-R 6e-5..3e-2 on the cell side, wall 1-R 1e-12..1e-11, both masses 10-20 g). Lasers at
0.9-1.0 of the power cap, all other masses 50-200 kg. Sides ending in a detector / homodyne port are not
used. Tunings, unassigned reflectivities and lengths stay at the physics-sampler values.

How Z1 differs from the shuffled-donor control C: C keeps the library's value marginals per property but
breaks their assignment to positions. Z1 copies no stored value; it fixes a *relational* skeleton (which
mirror of which cell is a coupler, wall or arm end, which space is short or km) and leaves the continuous
operating point (tunings, coupler fine values, detuning) to the optimizer. So Z1 tests whether the
skeleton alone transfers (conjecture C4 of the mechanism note), C tested whether marginals do.

## Design

- Topologies: the first 20 lines of `fused2/pilot_topos.txt` (fresh, none in library v1's orbits).
- One optimizer seed (2026102301) per arm and topology: 7 arms x 20 = 140 runs. Paired by topology.
- Endpoint: `best` in result.json (best official-limit feasible loss; for Z2 from phase 2 only). A run
  without a feasible design is reported as a failure: its pair is dropped from the paired statistics (no
  imputation), counted as a loss in wins/losses, and listed by arm.

## Readouts (predeclared; effect sizes with uncertainty, no pass/fail thresholds)

For each arm Z in {Z1..Z5} and for A:

1. Paired difference d_t = loss(Z, t) - loss(B, t): median and mean over the 20 topologies, with 95 %
   percentile bootstrap CIs (10 000 resamples of topologies).
2. Fraction of the A-B gap closed, g = sum_t (loss(B,t) - loss(Z,t)) / sum_t (loss(B,t) - loss(A,t)) (ratio
   of sums; per-topology ratios are unstable when the gap is small), with the same topology bootstrap.
3. Wins / ties / losses vs B and vs A (tie: |d| < 1e-3).
4. Mechanism-ingredient rates of the final designs (series-circulator pair, light cavity, heavy back-action,
   all three) from `lab/mechanism` probes (`run.py` + `metrics.py`), per arm, with Wilson 95 % intervals.
5. Arm-specific diagnostics (from result.json `s2ftx` stats): Z3/Z1/Z4 screen rows evaluated, screen and
   audition seconds, alive sizes; Z4 candidates removed per rung (`dedup_removed`) and radii; Z5 distinct
   basins (`deflate_basins`, feasible archive size, and `deflate_centres`, all bumps), restarts and locked
   basins; Z2 phase-1 best at 4x, self-library size, phase-2 budget and both overheads.
6. Time-resolved: best-so-far at 25 / 50 / 100 % of the budget per arm (from `curve`; Z2 on the shifted axis).

Interpretation limits: one seed and 2 h only, so a null for an arm says nothing about 4-8 h horizons; 20
topologies give wide CIs (the A-B gap on band runs had a paired median of -0.80, so a gap fraction CI
of roughly +-0.2 is the realistic resolution). Z1's prior is hand-derived from designs we found with donors,
so it is "distilled knowledge", not knowledge-free; Z3/Z4/Z5/Z2 use none.

## CPU smoke (Oct 23, Mac, topology 734878586, 600 s, seed 2026102301; plumbing check only)

Raw: `.journal/day-review-20261011/fused2/data/zs-smoke-20261023/` (`run_smokes.sh`, logs, result.json).
Wide arms ran scaled down (`--screen-scale 2 --natives 48`) because a CPU grad batch of 16 takes ~1.2 s.
All six result.json files pass `check_result.py`. No run reached a locked design (loss < 0), so the commit /
fused path after an archive commit (Z5) and after a self-library admission (Z2) is not yet exercised.

| arm | best | job wall s | notes |
|---|---|---|---|
| B | 3.510 | 729 | 394 main steps |
| Z1 | 4.197 | 694 | 2048-row screen 145 s; audition 48/48/32; 169 main steps |
| Z2 | 4.623 | 769 | phase 1 180 s at 4x, overheads 162 / 169 s, phase-2 budget 258 s spent in the audition |
| Z3 | 4.657 | 696 | screen 146 s; audition 48/48/32; 168 main steps |
| Z4 | 4.604 | 697 | MLSL removed 15 / 0 / 0 / 0 (rungs 0-2, admission) |
| Z5 | 4.091 | 733 | 24 restarts, 23 archived basins, 379 main steps |

At 600 s on CPU the wide arms spend ~70 % of the budget before the main loop, so these numbers say nothing
about the arms; they only show the code paths run end to end. A first Z5 smoke was invalidated by a system
sleep (objective clock 753 s vs process wall 300 s, kept as `Z5-slept/`); it also showed that a pure
progress patience restarts every ~4 steps on CPU, hence the 50-step floor.

## Known risks

- Wide arms spend budget before the main loop: on CPU the 16k screen is cut by the 25 % cap; on A100 the
  200-row audition is roughly 10-15 % of 2 h (estimate from batch timings, not measured on GPU).
- Z5's bump acts on Adam's gradient after clipping; height 1 / sigma 0.03 are untuned first guesses.
- Z2's phase 1 can end without any feasible design at 4x (then phase 2 is B with own-topology flag).
