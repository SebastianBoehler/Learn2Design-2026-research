# Approach review — synthesis (Dec 5, 2026)

**Correction (2026-12-11).** Eight reskeep256 batches on the same ten Round 4 cases averaged −0.741 at four hours of Objective time and −0.724 with a fixed 600-second charge. These post-competition fast-simulator results fall between official fourth and fifth on different clocks. The gain against BASE changes both width and schedule. The design-family explanation remains a hypothesis. [Claim ledger F1–F2 and G8–G9](../publications/preprint-202612/claim-ledger.md)

Sources: [fable-final.md](../../.journal/2026-12-05-approach-review/fable-final.md) (physics and mechanism), [gpt-final.md](../../.journal/2026-12-05-approach-review/gpt-final.md) (optimisation and
statistics), debate in [board.md](../../.journal/2026-12-05-approach-review/board.md), 11:18–11:49. Local analysis only. Fable's CPU ablations are
single-coordinate moves without re-optimisation on two or three endpoints.

## Agreed

1. **Resonance completion is real and has a mechanism.** In deep designs about 20–30 tunings each have to sit within
   a few thousandths of a degree of the lock: one step of 0.003° costs more than 0.1 on 19–26 locks per endpoint.
   Writing tunings at the bound puts every start inside that target. In the sigmoid chart the bound is a slow lock:
   Adam frees about 8 mirror tunings by hand-over, against 15–18 for BASE, and the two or three micro-detunings that
   carry +1.4 to +3.3 of loss are a gradient move away. Which bound each tuning sits at is a discrete choice
   (about 14 of them load-bearing on c1). The donor supplies it and Adam cannot change it, which explains why fresh
   resonant starts and flow-matching starts are level.
2. **Handover width is not established yet.** reskeep256 against resfull is −0.017 (−0.065 to +0.034). The
   increment shows at hand-over; the arm is the best of about 20 tried, and the three largest case gains supply 75 %
   of its net gain. b128–b133 decide it.
3. **The early lead is clock, not quality.** Arms that skip the long coarse stage reach full fidelity at about 5 min
   instead of 49. At equal full-fidelity work they are +0.055 (+0.007 to +0.115) behind BASE.
4. **The pool arms never tested new starts.** The 1,024 cap already samples 111 of the library's 113 source orbits.
5. **The gap is mostly not selection.** Taking the best endpoint per case across 35 recent batches gives −0.809. So
   about 0.05 is run-to-run selection, and 0.095–0.126 remains to the top three. The residual is larger on
   circulator-poor cases (+0.153 against +0.077; ρ −0.73 with circulator count). Bright-arm count does not explain it
   (ρ −0.18). Length and phase ablations show one joint operating point.
6. **First next step on both lists:** read b128–b133 at hand-over and 4 h, then replay the step-150 cut with donor
   IDs (8–16 A100-h). This decides whether the width effect is rescued candidates or a changed trajectory.

## Disagreed or weighted differently

- Lock signs as causal: Fable keeps the narrow claim that signs are load-bearing and donor-supplied; GPT gives them
  less weight as route labels. Whether flipping and re-solving finds deeper designs is untested.
- The 60–80 min flat window after hand-over: Fable would spend it on a design-changing branch; GPT says the traces
  don't show what those updates prepare.
- After the replay: Fable ranks a phase-side branch and then a library iteration weighted to circulator-poor grids.
  GPT ranks a protected late-bloomer bracket and then a folded-route probe.
- Wording about the leaders: publish GPT's version, "their scores bound what was attained, not the optimum".

## Combined reading for the gap

Fable reads it as a family limit, not a schedule limit. The donors average −0.42 and the designs they seed reach
−0.76; we re-derive one family from shallow copies of itself, weakest where circulators are scarce. The leaders'
family and method remain unobserved. The two most informative experiments beyond the replay change the starting
material or the route (library iteration on circulator-poor grids, folded-route preflight), not the schedule.
