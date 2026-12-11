# NB1 protocol: the neighbourhood rule in UIFO (pre-registered November 6, 2026)

**Correction (2026-12-11).** The cited QAOA neighbourhood result was withdrawn because the random pool for each draw was reused across all 24 instances. The UIFO design uses topology-specific seeds and remains a separate test. [November 6 QAOA correction](../../STATUS.md)

**Status.** Written and committed before any NB1 run on a cluster. The user asked for the launch ("Yep launch /
queue leonardo that's what the budget is for") after the Mac part of the cross-family test was registered
(l2d-paper `docs/2026-11-06-nbhd-protocol.md`, 90894f5). It runs on Leonardo, `aifac_p02_1675` only. This is
exploration toward the paper topic, not a challenge submission. GEN1's screen is still incomplete (3 of 5 jobs), and
we have not read any GEN1 result.

**Why.**
- In [KL1](2026-11-05-kl1-result.md), per-role values drawn from all donors, with the lock written in, closed 0.74 of
  NC1 power's gap to the library. The library stayed 0.31 deeper.
- In QAOA (l2d-paper, Nov 6), per-position draws from all donors failed. The same draws restricted to the 8 donors
  nearest an anchor locked as often as the best arm.
- NB1 asks whether drawing per-role values within a neighbourhood of projected donors recovers UIFO's joint quarter.

## Arms (`fused2/nbhd_sweep.py`)

Every arm writes resonant tunings at the bound, as KL1 role and GEN1 do. Donors outside the target's orbit are
projected role by role (`gen_sweep.project`, as GEN1 align). The 1184 starts use stratified anchors: a random
permutation of the projected donors, cycled. Each non-tuning coordinate is drawn independently from the anchor's m
nearest projected donors, the anchor included. Distance is Euclidean in the objective's z coordinates over the
non-tuning keys.

| arm | m | between |
|---|---|---|
| local8 | 8 | GEN1 align (m = 1) and KL1 role (all donors, per role) |
| local32 | 32 | |
| local128 | 128 | |

- **Budget:** as NC1, PF1, PZ1, KL1 and GEN1: 1184 starts, 300 steps, then the best 64 to 1500 steps, on the same 20
  targets (`leonardo/pf1_cases.txt`). The seed is 20261106.
- **Launcher:** `leonardo/nb1.sbatch`, derived from `gen1.sbatch` with only the script and names changed. It uses five
  nodes of four targets each, a 3:15 limit and about 50 A100-hours. A compile smoke of every target comes first.
- **References,** on the same targets: NC1 power, PF1 resonly, KL1 role and the library sweep. GEN1 align is added
  once its raw data is read out.

## Donor-only statistic (before any run)

`fused2/nb1_diag.py` uses the same definition as l2d-paper `pilot/nbhd/diag_offmanifold.py`: the median squared
distance from a start to its nearest projected donor, divided by the median squared distance between two donors. Raw
output is in `fused2/data/nb1-diag-20261106*.txt`, with all 20 targets in `-all.txt`.

| draws | median over targets | range |
|---|---|---|
| KL1 role (each key from its role pool) | 0.65 | 0.65–0.66 |
| local128 | 0.59 | 0.57–0.60 |
| local32 | 0.56 | 0.55–0.58 |
| local8 | 0.51 | 0.50–0.52 |

The first call stopped at a 15-minute timeout after 15 targets. A second call measured the other five with the same
computation; the only change to the script was to take case names as arguments.

**These levels are not comparable with other families.** UIFO's z space has far more coordinates than QAOA (12), thin
films (16–24) or O4 (19). Distances concentrate in high dimension, which raises every ratio. We use the statistic only
to order the arms within UIFO.

## Readout (`fused2/nb1_readout.py`, committed with this protocol; derived from `gen1_readout.py`)

- **Primary:** best and 8th-best merit at 1500 steps, with bootstrap 95 % CI over targets and the number of targets
  where the first arm is deeper, for these pairs:
  - local8 − role, local32 − role, local128 − role;
  - local8 − local32;
  - library − local8;
  - local8 − align and library − align, once GEN1 raw is given.
- **Share:** the share of NC1 power's gap to the library each arm closes.
- **Secondary:** the same at 300 steps; starts below 0; the finals census.

## Predictions

1. **Order follows the statistic:** local8 is deeper than local32, which is deeper than local128, which is about equal
   to role.
2. **local8 closes only a minority of KL1 role's remaining gap to the library.** Its starts stay about half a donor
   spacing from every donor (0.51). In QAOA, where the neighbourhood arm recovered, they stayed at 0.08.
3. **The library stays clearly deeper than local8** (library − local8 below 0 on most targets).

**How we will read it.**
- *Predictions hold:* in UIFO, per-coordinate draws lose the joint quarter even within neighbourhoods. Keeping it
  needs whole donors (the library, or GEN1 align when it is close to the library).
- *local8 close to the library:* neighbourhood coherence carries the joint quarter despite the large off-manifold
  value. The statistic is then the wrong measure in high dimension, and the cross-family rule needs a
  dimension-aware form.
- *local8 ≈ local128 ≈ role:* the anchor's neighbourhood adds nothing in UIFO.

Effect sizes with intervals, no pass/fail cut.

**Limits.**
- The horizon is 1500 steps.
- There is one projection, and roles a donor lacks are filled from the role pool.
- There is one distance in a high-dimensional space.
- The same 20 targets were used as in NC1–GEN1.
