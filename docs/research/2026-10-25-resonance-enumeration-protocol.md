# Resonance-pattern enumeration as a no-donor start: predeclared protocol (2026-10-25)

Status: **stage 0 run on Oct 25 (local CPU, user-approved); stage 1 not proposed.** Stage 0 failed the decision
check: with the true skeleton and the true state of every cavity, scrambled designs recover about half of the
damage and none returns to depth. A follow-up coordinate descent over the routing phases stalls about halfway.
See [stage-0 result](2026-10-25-resonance-stage0-result.md). Confidential
(SPRIND embargo).

## Question

The zero-shot pilot ([result](2026-10-25-zero-shot-result.md)) found that no generic no-donor arm closes any
of the donor gap. Its reading was that donors carry a solved continuous operating point on top of the
skeleton. The structure prior Z1 placed the skeleton and left tunings uniform. It did worse than cold starts
(+0.175 vs B, CI [+0.10, +0.26]). This protocol asks a narrower question: **if a no-donor start also fixes
the operating point, by enumerating which cavities are resonant, anti-resonant or detuned and locking the
tunings to that pattern at the binding power, how much of the A−B gap does it close?**

The idea uses known structure, not stored designs. Phases enter as e^{iφ}, so each cavity has a periodic comb
of states and only a few discrete patterns per skeleton exist up to linewidth-scale detuning. Power must sit
near a cap (all deep designs and all controls do; [mechanism note](2026-10-20-mechanism-analysis.md) §1).

## 1. Prior work, and how this test differs

- **One-coordinate global scans at finished designs gave no gain.** G1 (`lab/geometry/coord_scan.py`,
  [geometry findings](2026-10-07-geometry-findings.md) §4) scanned every tuning of eight retained 4-hour N
  endpoints over its full range: the best single move was about −0.01. The Hessian probes (§1 there) found
  stiff saddles with local gains of at most 0.005. These are statements about endpoints that are already
  locked. They show that flipping one cavity's state at a co-adapted design costs. They do not test starts
  whose tunings are unlocked, which is the situation here.
- **Bounded re-lock of donors (method L) had a worse mean.** L scanned at most two tunings per donor within ±2°
  before the audition ([candidate](review-20261010/phase-relock-candidate.md),
  [primary panel](review-20261010/first-primary-results.md)): +0.009 vs MAL4-old on eight topologies, driven
  by one large regression. L acted on donors that already carried an operating point, and ±2° is far wider
  than a linewidth of a high-R cavity, so it moved coarse rather than enumerated states.
- **The structure prior left tunings to the optimiser and lost to cold starts.** Z1
  ([protocol](2026-10-23-zero-shot-protocol.md), [result](2026-10-25-zero-shot-result.md)) is the closest
  relative: same skeleton rules, tunings uniform. Arm R1 below is Z1 plus enumeration, so R1 − Z1 isolates the
  operating-point step on the same skeletons.
- **First-principles items 3–4** ([note](2026-10-08-first-principles.md) §6) proposed an operating-point re-lock
  (fine periodic scans of sensitive tunings before audition) and finesse continuation (cap R, raise it over the
  first minutes). Item 3 was implemented only as L. **Finesse continuation was never run**: the Oct 14 debate6
  map still lists it as untested (`docs/log/research-log-from-20261011.md`, 20:05 entry), and a repository
  search finds no implementation. Its nearest relative, the Z2 power homotopy, was level with B (+0.001,
  CI [−0.14, +0.14]).
- **The first-principles note also measured the obstacle.** Snapping the non-canonical tunings of a deep design
  to 0/90° turns −0.44 into +2…+8, and the light cavities sit 0.3–0.9 linewidths off resonance in six of eight
  case studies (mechanism note §4). An enumeration with only resonant and anti-resonant states would therefore
  fail by construction. Detuned states must be part of the pattern, at linewidth resolution.

## 2. Method (arm R1; variants in §5)

Every step uses public value calls of the Objective and its carrier powers (`value_function_aux`); no simulator
internals. Tunings are treated as exactly 180°-periodic (measured, first-principles §2).

1. **Skeleton.** Draw S skeletons from the Z1 structure prior (`zs_samplers.structure_x`): reflectivities,
   lengths, masses and laser ratios as in Z1. Tunings are not sampled.
2. **Cavity graph.** A cavity is any space, including intra-cell spaces, whose two bounding elements both have
   R > 0.01 in the skeleton. Each cavity c has a one-way phase Φ_c that is a signed sum of the tunings of its
   two ends (Φ = Aφ, A the signed incidence matrix). Signs come from the component port convention; stage 0
   verifies them on deep designs by scanning one tuning and watching which cavities' powers move. Cavities are
   ordered by finesse π/(T_a + T_b). The rank r of A is the number of independently settable states. If cavities
   form loops through beamsplitters, patterns that violate a loop are unreachable and are dropped.
3. **Analytic pattern.** A pattern assigns each of the r leading cavities a state: resonant (Φ ≡ 0), anti-
   resonant (Φ ≡ 90°) or detuned (Φ ≡ δ·γ_c, γ_c = (T_a + T_b)/4 rad, δ in half-linewidths). The tunings are the
   minimum-norm solution of Aφ = Φ_target modulo 180°. This step is one linear solve and no evaluation.
4. **Power to the cap.** Laser ratios stay as drawn; one global scale is applied so that the most-loaded
   element sits at a fraction ρ of its cap (3.5 MW hard, 2 kW soft and circulator ports, 10 mW detector). If
   the carrier is linear in laser amplitude (stage 0 checks this), carrier powers scale exactly and the
   carrier pattern does not depend on the scale, so this is one evaluation per pattern.
5. **Screen.** Canonical stage: all 2^r resonant/anti-resonant patterns per skeleton, r capped at 10 by
   finesse order (lower-finesse cavities set resonant), at ρ = 0.98. Detuning stage: for the best 32 patterns
   per skeleton by screen loss, each cavity in turn is detuned with δ ∈ {±0.3, ±0.58, ±0.9} (the measured range
   and the 1/√3 optical-spring optimum of conjecture C2), with ρ ∈ {0.90, 0.95, 0.99}. Pair stage: the best 8
   single-detuned patterns get a second detuned cavity from the same grid.
6. **Lock.** The best 64 screened patterns are locked by measured carrier power, because coupled cavities shift
   the analytic resonances (§4). Then they enter the Z3 audition machinery (rungs 512/96/32, admission by
   merit) and the S2fTX main loop with the empty library, as in Z1.

## 3. Feasibility census (CPU, parameters only, run Oct 25)

`lab/mechanism/resonance_census.py` (tests `lab/tests/test_resonance_census.py`) reads library v1
(`fused2/assets/endpoint_library.json`): 749 entries with loss < 0 on 67 topologies (C4 turns of the same
design are separate entries, so entries are not independent). Output:
`.journal/day-review-20261011/fused2/data/resonance-census-20261025/census.json`. It only looks at the 24
inter-element spaces and uses no simulator.

- **Deep designs have about ten long-space cavities and seven high-R ones.** The median is 10 spaces with both
  ends at R > 0.01 (IQR 9–11, range 5–15) and 7 with both ends at R > 0.99 (IQR 6–8, range 2–11). With intra-cell
  spaces the count rises; stage 0 reports the full rank r. So the canonical stage holds about 2^7–2^10 patterns
  per skeleton, the size of one B screen, and the full three-state space is out of reach without the staged
  search.
- **States are mixed, and parameters alone cannot classify them.** About half of the high-R cavities sit
  within 0.1 half-linewidths of a canonical phase, about 15 % at 0.1–3 half-linewidths (the detuned class), and
  about a third further than 3 half-linewidths from either. The last share means the end-mirror sum is not the
  whole round-trip phase for those cavities (paths through cells and beamsplitters), or that they are far
  off resonance. Sum and difference sign conventions give the same shares, so the convention is not
  identifiable from parameters. This is why stage 0 classifies states by carrier-power scans before any panel.

## 4. Coupled-cavity shifts and optical springs

- **Coupled-cavity resonance shifts.** When two cavities share a mirror with transmission T, their modes split
  by about √T in round-trip phase, larger than either linewidth once T is not tiny. The analytic pattern then
  points to the wrong place. The lock step handles this by measurement, as in staged lock acquisition: cavities
  are locked one at a time in decreasing finesse order, two Gauss–Seidel sweeps. Each lock is a 13-point
  periodic scan of the cavity's controlling tuning (the end with the larger effect on that cavity's power),
  centred on the analytic point, half-width max(3γ_c, √T_shared). The target is the state, read from that
  cavity's carrier power: a local maximum for resonant, a local minimum for anti-resonant, and the point on
  the predeclared side where P = P_peak/(1 + δ²) for detuned. A peak at the scan edge is logged as a lock
  failure; the pattern keeps its analytic tunings and is still auditioned.
- **Power-dependent optical springs.** In a linear frequency-domain model the carrier operating point does not
  depend on the laser scale, but the signal response does. The spring constant grows with P·δ, and the light-
  mass resonance condition (halving or doubling 10 g costs +0.3…+2.0, mechanism note §4) depends on both.
  Therefore power is set before detuning and the detuning grid is crossed with ρ, so every detuned state is
  evaluated at the power it will run at. Masses are not enumerated; the audition and main loop adjust them.
  If stage 0 finds any carrier nonlinearity in laser power (a static radiation-pressure term), the lock and
  power scaling alternate twice and the residual is recorded.

## 5. Arms and controls

All arms: broadband, 7200 s objective budget, S2fTX on the Oct 17 fast core, the same start-up overhead.

| arm | start | runs needed |
|---|---|---|
| B (no donors), A (library v1), Z1 (structure prior, uniform tunings) | reused from the zero-shot pilot | 0 |
| **R1** | Z1 skeletons + enumeration + lock + power to cap (§2) | 20 |
| R0 | physics-sampler skeletons (no design knowledge) + the same enumeration | 20 |
| R1a | R1 with the canonical stage only (no detuning, no lock), as an attribution control | 20 (optional) |

Controls are reused from the pilot because they ran on the same 20 topologies with the same seed and solver
copy. New arms run on the same hardware split as the pilot (5 topologies on Ferranti H100, 15 on Galvani A100,
the same machine class per topology), from the same source plus one new start module, with its SHA recorded.
If the pilot source is no longer reproducible exactly, the B arm is rerun on all 20 topologies as well and
the reused controls are reported separately.

**Budget split.** Enumeration, lock and audition share the 25 % pre-loop cap of Z3 (1800 s); the main loop
gets the rest. Within the cap, skeletons are processed round-robin. The canonical stage runs for every
skeleton first, then the detuning and pair stages for the best 4 skeletons by canonical-screen loss, then
locks. When the cap is reached, the stage in progress stops and the best patterns so far go to the audition.
S = 16 skeletons. The count per skeleton at r = 7 is 128 canonical, about 4 000 single-detuned
(32 × 7 × 6 δ × 3 ρ) and about 860 pair rows (8 × 6 × 6 δ × 3 ρ), plus 64 locks of roughly 180 evaluations each. At r = 10 the
canonical stage alone is 1 024 per skeleton, so the cap will truncate the detuning stage on large skeletons.
Stage 0 measures value-call throughput and fixes S so that the canonical stage of all skeletons uses at most a
third of the cap; that S is then frozen before stage 1.

## 6. Stage 0: the decision-changing check (local CPU, before any cloud request)

The method can only work if, given the right skeleton, enumeration plus lock recovers the operating point.
Stage 0 tests exactly that, on 10 deep library designs from 10 topologies outside the pilot panel:

1. **Linearity and sign checks.** Scale lasers ×0.5 and ×2 and compare carrier powers; scan each tuning by
   one linewidth and record which cavities respond, to fix the signs of A.
2. **True pattern.** Classify each cavity's state at the deep design with carrier-power scans (the
   `lab/mechanism/case.py` Lorentzian fit generalised to all cavities).
3. **Oracle recovery.** Replace all tunings by uniform draws (8 draws per design). Then apply, in turn: the
   oracle pattern analytically; the oracle pattern plus lock; and those plus one 96-step audition burst. The
   control is the same 96-step burst from the scrambled start. Read the loss distance to the original design.
4. **Enumeration rank.** Run the full staged screen on the true skeleton and record where the true pattern
   ranks and how the best screened pattern compares with it after lock and burst.
5. **Throughput.** Value calls per second for the screen batch shape, to fix S.

**Decision.** The readout is the share of designs (Wilson 95 % interval) and the median loss recovered after
lock and burst, compared with the burst-only control, plus the enumeration rank. If lock plus burst does not
bring scrambled designs much closer to their original depth than the burst alone, the enumerated operating
point is not what a start lacks, and stage 1 is not proposed. If it does, the user decides on the cloud request
with these numbers in hand. Stage 0 cost is roughly 15 000–20 000 evaluations, an estimated 1–2 h on the Mac
(throughput measured in step 5).

## 7. Readouts of stage 1 (predeclared; effect sizes with uncertainty, no pass/fail thresholds)

As in the zero-shot protocol, for R1, R0 and R1a, with 95 % percentile bootstrap CIs over topologies
(10 000 resamples):

1. paired differences vs B and vs Z1 (median and mean); for R1 − Z1 this is the effect of the operating-point
   step on the same skeleton rules;
2. share of the A−B gap closed, g = Σ(B − R)/Σ(B − A) (ratio of sums);
3. wins/ties/losses vs B, Z1 and A (tie |d| < 1e-3); failures without a feasible design listed by arm and
   dropped from paired statistics;
4. mechanism-ingredient rates of final designs (`lab/mechanism`), Wilson intervals;
5. enumeration diagnostics: r per skeleton, patterns screened per stage, lock-failure share, share of the cap
   used, state composition of the admitted patterns, and whether the final design keeps its enumerated pattern
   (persistence after refinement, from the stage-0 classifier);
6. best-so-far at 25 / 50 / 100 % of the budget.

## 8. Predictions and falsifier

The hypothesis is that the donor advantage is skeleton plus a discrete operating-point pattern, and that a
no-donor search can supply the pattern by enumeration. It predicts that R1 − Z1 is clearly negative, that R1
closes a nonzero share of the A−B gap, and that admitted patterns persist through refinement.

**Falsifier:** R1 − Z1 has a CI that includes zero or lies above it, and R1's gap-share CI includes zero, while
stage 0 showed recovery from the oracle pattern. That combination says that the pattern is recoverable when
the skeleton is right, but that the skeletons a no-donor prior builds are not ones whose pattern leads deep.
That would point back to the co-adapted continuous values (coupler reflectivities move a median 2.2 decades
from the donor and laser powers about 60 W, mechanism note §5), not to the phase pattern. If stage 0 itself
fails, the hypothesis is falsified for this procedure before any panel. R0 vs R1 separates the knowledge in
the skeleton prior from the enumeration, and R1a vs R1 separates detuning plus lock from the canonical search.

**Interpretation limits.** One optimizer seed and 2 h, as in the pilot: a null does not reject the idea at
4–8 h. Twenty topologies resolve gap shares to roughly ±0.2. Z1 skeletons and the δ grid are distilled from
designs found with donors, so R1 is "distilled knowledge", not knowledge-free; R0 is the knowledge-free arm.
The stability of detuned optomechanical operating points is unknown (mechanism note C3), and nothing here
tests it.

## 9. Cost

Stage 0: local CPU only. Stage 1: 40 runs of 2 h (R1, R0), 60 with R1a, on the pilot's hardware split. No
resource is requested by this document.
