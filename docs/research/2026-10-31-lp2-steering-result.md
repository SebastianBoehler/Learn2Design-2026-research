# LP2: the learned start prior does not transfer to generated starts (October 31, 2026)

**Question.** [LP1](2026-10-31-lp1-learned-start-prior.md) found a structure prior that ranks library transplants
on unseen topologies. Does it also rank starts that do not come from the library? If so, it could steer a generator
towards new structure, which is the only route past the library's depth that is left.

**Protocol.** Predeclared in the docstring of `fused2/lp2_steer.py` and in the fable-log, committed in 9dfa8341 before
the features were built or any model was fitted.
- *Starts:* the NC1 rule-built starts (uniform, skeleton, power; 1184 per arm and target), regenerated from their stored
  seeds. Merits recomputed on 8 starts per arm on Round 4 c7 match NC1's stored values exactly.
- *Labels:* NC1's merit after 300 steps.
- *Model:* LP1's fixed trees on structure features only. Class thresholds were widened to 5 % because NC1 places
  class values 2 % inside the bounds. The model was trained leave-one-target-out on library starts.
- *Data and output:* `fused2/data/lp2-20261031/` (`features.npz` with 94,475 starts, `readout-20261031.txt`,
  `SHA256SUMS`, `env.txt`).

## Result

Bootstrap 95 % CIs are over the 20 targets. "Gain over random 16" is the best merit at 300 steps among the model's top
16 minus the expected best of 16 random starts; negative means the model helps. Random overlap with the true top 64 is
0.054.

| arm | Spearman of score with merit@300 | gain over random 16 | overlap with true top 64 | predicted vs realised percentile |
|---|---|---|---|---|
| uniform | +0.01 (−0.00 to +0.02) | +0.01 (−0.12 to +0.15) | 0.048 | 0.49 vs 0.89 |
| skeleton | +0.01 (−0.01 to +0.03) | −0.03 (−0.21 to +0.13) | 0.066 | 0.52 vs 0.93 |
| power | +0.02 (+0.01 to +0.04) | −0.12 (−0.34 to +0.06) | 0.063 | 0.51 vs 0.93 |

On library starts the same kind of model reached Spearman +0.29 (LP1).

## What it means

- **The prior does not transfer outside the library's distribution.** On generated starts its ranking is essentially
  random, and picking its top 16 is no better than picking 16 at random.
- **It does not even recognise that these starts are bad.** It scores them as average library starts (50th percentile),
  while they actually land around the 90th percentile of the library's distribution.
- **It cannot steer a generator.** What LP1 learned is which library-like structure fits a target, not a general map
  of where deep structure lies.

**A side observation.** Even a 20-step trial ranks rule-built starts poorly (Spearman +0.08 to +0.11, against +0.39
among library starts). Their outcomes at 300 steps are uniformly mediocre, so there is little to rank. The useful
structure lives on a narrow part of the space that the library already covers and the rules do not reach.

**Where this leaves the depth question.** These results together close off cheap ways past the library:
- NC1: rule-built start classes don't work;
- DM1 and DM2: local structure moves from deep designs don't work;
- TS1: type-matched transplants don't work;
- LP2: learned priors as steering don't work.

A learned prior speeds up selection among library starts (LP1), but none of these levers produces depth beyond it.
The leaders reach about −0.78 within the first hour, which points to search dynamics rather than starts. A model that
could steer would need labels from outside the library, such as an active-learning loop that generates, trials for a
few steps and refits. That is a separate, compute-costing design, not a re-analysis.

**Caveats.**
- Pooled counts may miss structure that a graph model would catch.
- The model was trained only on library starts, by design: that is the transfer question.
