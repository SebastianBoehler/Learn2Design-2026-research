# Resonance enumeration, stage 0: oracle recovery on deep designs (October 25, 2026)

Protocol (predeclared): [2026-10-25-resonance-enumeration-protocol.md](2026-10-25-resonance-enumeration-protocol.md) §6.
Approved by the user for this Mac only ("go ahead"); no cloud resource was used. Confidential (SPRIND embargo).

- Code: `lab/mechanism/resonance_lock.py` (cavity graph, carrier-power scans, locks), `resonance_stage0.py` (driver),
  `resonance_stage0_summary.py`; tests in `lab/tests/test_resonance_lock.py` and `test_resonance_stage0_summary.py`.
- Raw: `.journal/day-review-20261011/fused2/data/resonance-stage0-20261025/run/` (one JSON per design, `summary.json`,
  logs). A one-design smoke (`smoke/`) checked the plumbing and is not pooled.
- Setup:
  - 10 deep library v1 designs, the deepest entry of the first 10 topology seeds outside the zero-shot panel; all
    re-evaluate to their stored loss. Original loss mean −0.33, 95 % CI [−0.41, −0.26].
  - Fast exact core on CPU (`nice` 15, two processes, about 20 min per design).
  - 8 draws per design of all 50 tunings, uniform in bounds. CIs are percentile bootstraps over designs, with draws
    averaged within a design first.

## Result: given the true skeleton and the true cavity states, the operating point does not come back

Scrambling the tunings raises the objective by +10.4 on average (CI [+9.7, +11.0]). The table shows how much of that
damage each start recovers, and how far it stays above the original design.

| start (all with lasers rescaled to the true load, except C0) | damage recovered (95 % CI) | above original |
|---|---|---|
| C0 scrambled | 0 | +10.4 |
| C0p scrambled, power rescaled only | 0.05 [0.01, 0.10] | +9.8 |
| C1 true cavity phases, analytic | 0.48 [0.43, 0.53] | +5.3 |
| C2 C1 + lock to the true states | 0.53 [0.50, 0.56] | +4.8 |
| D1 both end tunings of every cavity true, everything else scrambled | 0.58 [0.51, 0.65] | +4.3 |
| D2 everything true except the cavity end tunings | 0.06 [0.02, 0.10] | +9.7 |
| D2L D2 + lock to the true states | 0.47 [0.44, 0.51] | +5.5 |

The predeclared comparison is the 96-step audition burst:

- **Bursts.** The burst from the locked oracle start (C3) ends −0.61 better than the burst from the scrambled start
  (CI [−1.00, −0.31]) and is better on 58/80 draws. **No draw of either arm reaches a deep loss (< 0)**: 0/80 each,
  Wilson upper bound 4.6 %. C3 stays +4.8 above the original.
- **Enumeration on the true skeleton** (draw 0):
  - 1 024 canonical patterns over the 10 highest-finesse cavities, 480 single-detuned variants of the best 8, and
    lock and burst of the best 8.
  - The true resonant/anti-resonant pattern ranks at a median quantile of 0.23 of the screen (CI [0.16, 0.31]), so
    the screen barely prefers it.
  - The best screened pattern was detuned on 10/10 designs.
  - Enumeration plus lock plus burst is −1.00 better than the burst-only control (CI [−1.48, −0.57]). It ends +4.3
    above the original and reaches a deep loss on 0/10 designs.

## Reading

- **The resonance pattern holds about half of what a solved operating point carries.** Fixing every cavity's state
  exactly, with the true skeleton, recovers about half of the damage and leaves designs about 5 above their depth.
- **The rest is continuous phase, not resonance.** D2L restores every other tuning and locks each cavity back to its
  true state, yet it recovers only 0.47. The lock fixes each cavity's resonance phase ψ but not its common-mode
  phase, the phase of the light the cavity hands to the circulator and beamsplitter network. D1 restores both ends
  of each cavity but scrambles the network, and it also stops near 0.6. Depth needs the cavity states together with
  the interferometric phases that route light between cells. Those phases have no comb of discrete states to
  enumerate.
- **The three-state picture covers two thirds of the cavities.** Measured at the true designs (119 cavities):
  - resonant 0.29, Wilson CI [0.21, 0.37];
  - detuned within 3 half-widths 0.34 [0.27, 0.43];
  - far from any peak, at a specific angle, 0.35 [0.27, 0.44];
  - no resonance in the scan 0.02.
- **The isolated-cavity formula is only a starting point.** For the median cavity, the measured peak sits 0.18
  analytic half-widths from the predicted resonance and the measured half-width is 0.5× the analytic one. For
  strongly coupled cavities both are off by orders of magnitude. Locks therefore have to be measured, and the
  measured locks worked: 1.1 % of 1 904 lock steps found no resonance.
- **Checks.** Carrier power is linear in laser power to 1e-10 at every port above 1e-6 of the peak power. The
  apparent deviation in four designs sits at dark ports near 1e-9 of the peak, which is solver noise.

## What it means for stage 1

Stage 0 is the protocol's decision-changing check, and the method fails it. Even with the oracle skeleton and the
oracle state of every cavity, no start returns to depth, and the remaining gap (about +4.8) is much larger than the
pilot's A−B gap (0.66). Arm R1 as specified would build a weaker version of that start: a prior skeleton and an
enumerated pattern, with the routing phases left to the optimiser. Under the protocol's falsifier, the hypothesis
that the donor advantage is "skeleton plus a discrete resonance pattern" is rejected for this procedure, and
**stage 1 is not proposed.** This strengthens the pilot's reading: what donors carry is a co-adapted continuous
operating point, including the interferometric routing phases.

## Limits

- Ten designs on ten topologies and 8 draws each, at short horizons. The burst is 96 steps, as predeclared. A
  2–4 h main loop from these starts is not tested, but the starts sit at +4…+5, where cold starts also begin.
- Oracle targets come from the true designs, so these are upper bounds for an enumerating method.
- **Added after the smoke, not predeclared:** D2 and D2L, to locate the missing depth.
- **Power rescale.** A single linear rescale missed the detector cap on 6 % of the C1 to D2L starts, because the
  detector port sits near the solver's noise floor: load 1.02–1.05, penalty ≤ 0.05, negligible against gaps of
  about 5. Two designs had lasers at the 200 W bound, so their rescale stopped below the target load.

## Follow-up: can the routing phases be acquired one at a time? (predeclared Oct 25, 14:08 CET, before running)

Code: `lab/mechanism/resonance_routing.py`. It runs on the same 10 designs and rebuilds draw 0 of stage 0
exactly. Local CPU only.

- **CDR.** Start from C2: true cavity states, locked, power rescaled. The coordinates are every tuning that is
  not a cavity end, plus each cavity's common mode (both ends moved so that the cavity phase stays fixed).
  After each sweep the cavities are re-locked, and the re-lock is kept only if it improves the objective.
- **CDA (control).** Start from the scrambled design with power rescaled. Every tuning is its own coordinate,
  and no cavity knowledge is used.
- **Both arms.** Two Gauss–Seidel sweeps. Each coordinate gets a 90-point full-period scan on the objective
  (loss plus penalty) and two log refinements, and a move is kept only if it improves the objective.
- **Readouts.** For each arm, its loss minus the original loss, and the paired difference CDR − CDA, with
  bootstrap CIs over designs. Also the number of designs that return deep (< 0), with Wilson intervals.
- **Reading.**
  - If CDR returns most designs to depth, the missing information is acquirable sequentially, and "pattern
    plus routing descent" becomes a stage-1 candidate.
  - If CDR stays far above the original, the routing phases are co-adapted and must be found jointly, which
    is what donors supply.
  - CDA shows how much plain coordinate descent does without the cavity step.

### Follow-up result (run 14:10–16:15 CET, local CPU)

Raw: `.journal/day-review-20261011/fused2/data/resonance-stage0-20261025/routing/` (one JSON per design with the
objective after each sweep, `summary.json`, logs). The rebuilt C2 starts match stage 0's draw 0 exactly on all 10
designs.

| arm | above original after 2 sweeps (95 % CI) | gain from its start | deep (< 0) |
|---|---|---|---|
| CDR: cavity states + routing descent | +2.64 [+2.29, +3.03] | −2.34 [−2.65, −2.06] | 0/10 (Wilson ≤ 0.28) |
| CDA: plain descent over all tunings | +4.33 [+3.75, +4.80] | −4.85 [−6.07, −3.81] | 0/10 (Wilson ≤ 0.28) |

- **The cavity step helps descent, but does not restore depth.** CDR ends −1.70 below CDA (CI [−2.10, −1.27]) and is
  lower on 10/10 designs. Of the gap left by C2, it closes 0.47 (CI [0.42, 0.53]).
- **Sequential acquisition stalls.** The second sweep adds only −0.23 for CDR (CI [−0.40, −0.10]) and −0.13 for CDA.
  Both arms are near a coordinate-wise optimum about +2.6 and +4.3 above the original. Every routing phase was
  scanned over its full period, so this is not a step-size problem. The remaining depth is not reachable one phase
  at a time.
- **Reading.** The routing phases are co-adapted, with the cavity states and with each other. Starting from the
  true skeleton and the true cavity states, full-period coordinate descent gets about halfway and then stops.
  Recovering a deep design needs joint, multi-phase moves, which is what a transplanted donor already carries. A
  "pattern plus routing descent" start is therefore not a stage-1 candidate. The resonance-enumeration line is
  closed at this point.
- **Limits.**
  - One draw per design, two sweeps, coordinate order fixed (non-cavity tunings, then cavity common modes).
  - Gradient refinement after the descent was not run. The stage-0 burst gained nothing from locked starts, and
    these end points sit near +2.3, far above the pilot's cold-start endpoints (+0.20 after 2 h).
  - CDA ended infeasible on one design (penalty included in its objective).
