# Depth-transfer result: the commit and annealing copy do not carry the transfer (October 23, 2026)

Protocol (predeclared): [2026-10-22-depth-transfer-protocol.md](2026-10-22-depth-transfer-protocol.md).
Raw:
- F2: `lab/transfer/f2_market/data/primary/runs-depth/` (288 runs);
- O4: `lab/transfer/o4_esqueranto/campaign/runs-depth/` (360 runs);
- O4 summaries: `depth-20261023.json`, and `final-20261023.json` for the completed plain stage C.

Each depth run is identical to its plain twin (same arm, instance, seed) until the commit at 33 % of the budget, so
the differences below are the depth stages alone.

## F2 synthetic market (84 parameters, 32 instances × 3 seeds per arm)

| arm | Δ train loss (depth − plain) | 95 % CI | depth better | Δ out-of-sample skill | 95 % CI | lock plain → depth |
|---|---|---|---|---|---|---|
| cold | −0.0007 | [−0.0017, +0.0002] | 94/96 | −0.012 | [−0.020, −0.006] | 0.021 → 0.021 |
| restarts | −0.0014 | [−0.0022, −0.0007] | 96/96 | −0.015 | [−0.025, −0.007] | 0.073 → 0.073 |
| donor | −0.0010 | [−0.0018, −0.0004] | 93/96 | −0.006 | [−0.014, +0.003] | 0.312 → 0.281 |

- Training loss: the depth stages lower it in almost every pair, but by about 1 % of its size.
- Out-of-sample skill: it falls slightly in every arm (only 6–15 of 96 pairs improve), and the in-/out-of-sample gap
  widens slightly.
- Reading: on a noisy objective with a train/test split, the depth stages buy in-sample precision and lose a little
  generalisation.
- The annealing copy and the leader end equal (copy better in 45–48 of 96).

## O4 esQueranto (19 parameters, 24 instances × 5 seeds per arm)

| arm | Δ log10 final loss (depth − plain) | 95 % CI | depth better / worse | lock plain → depth |
|---|---|---|---|---|
| cold | −0.41 (median 0.00) | [−0.97, −0.03] | 80 / 24 | 0.533 → 0.542 |
| restarts | −0.03 | [−0.10, +0.03] | 52 / 23 | 0.725 → 0.733 |
| library | −0.00 | [−0.00, −0.00] | 39 / 20 | 1.000 → 1.000 |

- Depth helps only the cold arm: about 0.4 decades on average, driven by a subset of runs; the median change is 0.
- After good starts (restarts with audition, or donors) it adds nothing measurable. Donor runs already reach the
  loss floor (median 10^−4.9).
- Lock rates do not change in any arm.
- The annealing copy rarely beats the leader (12–56 of 120).

## What this means

- The transfer seen on bands, the market, photonics and esQueranto comes from the **breadth** half (donor starts and
  the audition), not the depth half.
- The depth stages are a small, problem-specific refinement:
  - on UIFO they gave −0.039 (commit) and −0.007 (annealing copy);
  - here they give nothing after good starts, a gain only for poor starts on O4, and slight overfitting on F2.
- This matches the method's own geometry: depth spends the budget inside the basins that breadth found. Once breadth
  has found a good basin there is little left for it to do, except on a knife-edge objective like UIFO's.
- The claim for a paper is therefore "donor starts with audition transfer when neighbouring problems share structure",
  not "the full breadth-to-depth method transfers".

## Also final: O4 stage C (all 120 pairs per arm)

Lock rates:
- library 1.000, shuffled 0.825, restarts 0.725, cold 0.533.
- GKP states: library 1.00 vs shuffled 0.475, restarts 0.225, cold 0.175.

Contrasts, as lock-rate difference with its 95 % CI, plus sign-test wins/losses:
- library − cold: +0.467 [0.33, 0.60], 109/10;
- library − restarts: +0.275, 119/1;
- library − shuffled: +0.175 [0.04, 0.33], 119/1;
- shuffled − cold: +0.292 [0.16, 0.43].

Reading: shuffled donors recover about 60 % of both the lock gain and the speed-up. The donors' structure adds the
rest, decisively on GKP states.
