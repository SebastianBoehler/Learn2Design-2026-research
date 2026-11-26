# HV1 protocol: does an evaluation-heavy multistart reach the leaders' early depth? (November 26, 2026)

Written before any HV1 score was seen. The human authorized Galvani and Leonardo for this check on November 26
("yes go with both, authed galvani and leonardo"), as Check B of the start-search exploration. Check A (the
series-chain ceiling, offline) runs separately.

## Question

On the official Round 4 cases the leaders are deep early: seament averages −0.78 at 60 minutes with about 137k
Objective calls per four hours, while our S2fTX with the fast engine and lib-v4 (H2H ctl, Leonardo) averages
−0.35 at 60 minutes. PF1 found that resonant starts reach the deep basin only occasionally (best below 0 on 12 of 20
targets, 8th best above 0 everywhere), and library starts reach it as a population. The fast engine multiplies the
number of starts per hour by about 20. HV1 asks whether spending that throughput on breadth, through successive
halving over many starts, reaches the leaders' early depth, or whether the depth needs a mechanism we do not have.

## Design

- **Runner:** `fused2/halving_sweep.py` (`.journal/day-review-20261011/`). It runs S2fT's audition Adam in rungs:
  all starts for 100 steps, the best quarter for 300 more, the best quarter of those for 1000 more, then the best 16
  in blocks of 500 steps until the budget ends. Each rung restarts Adam's moments and learning-rate decay. The best
  merit is logged against wall time from process start, compile included, as on the official clock.
- **Arms:** `resonly` uses PF1's resonly starts exactly (NC1 power starts, every tuning saturated at ±360°), with
  2,048 starts. `lib` uses lib-v4 transplants of every donor outside the target's own orbit, about 1,180 starts.
- **Cases:** the ten official Round 4 topologies (`fused2/r4cases.txt`). The optimizer seed does not enter; start
  sampling is seeded by topology as in PF1.
- **Budget and hardware:** 1 hour per run, one Leonardo A100 per run, four runs per node, account
  `aifac_p02_1675`, `leonardo/hv1.sbatch`. 20 runs in total, about 20 A100-hours plus queue overhead.
- **Smoke:** one node with a 240 s budget on the debug QOS before the screen.

## Readout and comparisons

Per case and arm, the best merit at 15, 30 and 60 minutes. Paired differences over the ten cases, with bootstrap 95 %
confidence intervals over cases:

1. each arm against H2H ctl at the same checkpoints (`data/h2h-20261105/`, S2fTX + lib-v4 on the fast engine);
2. each arm against seament's official checkpoints (`data/official-round4/checkpoints.csv`, conservative upper
   bounds);
3. `lib` against `resonly`.

Effect sizes and their uncertainty are reported without pass/fail cutoffs.

## How the results will be read

- If an arm is close to seament at 60 minutes, breadth with the fast engine is a viable route to early depth, and the
  next step is a four-hour HV1 run and a feasibility audit of the best designs with the reference simulator.
- If an arm clearly beats H2H ctl at 60 minutes but stays well short of seament, breadth helps but is not the missing
  mechanism; the gap then has to come from structure (Check A, construction) or a different local method.
- If neither arm beats ctl, the extra throughput does not buy early depth through multistart, which rules out the
  cheapest reading of "the leaders just searched more".

**Limits.** A 1-hour budget says nothing about four-hour endpoints. A100 timings are not H100 timings, though the
official H100 runs about 10 % faster for this workload. Merit uses the fast engine, which matches the reference
within the float64 conditioning floor on UIFO size 3.
