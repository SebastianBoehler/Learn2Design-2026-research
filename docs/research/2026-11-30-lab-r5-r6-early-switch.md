# Lab rounds 5–6: curve ranking, longer rungs, and the early-switch confirm (November 30, 2026, ~04:00 UTC)

Follows `2026-11-30-lab-r3-r5-screens.md`. Same setup: 1,200 s screens, on-cluster BASE, d = method − BASE with
bootstrap 95 % CI.

## Screens

| node | idea | batch, cluster | d at 300 s | d at 1,200 s | valley changes (deeper / shallower) |
|---|---|---|---|---|---|
| i036 trendrace | BASE halvings ranked by an extrapolated low-fi curve | b032 Galvani | +0.028 [−0.007, +0.079] | −0.026 [−0.082, +0.022] | 4/13 (1 / 3) |
| i037 longrung | BASE with a 100-step first rung | b034 Galvani | (3/12 have a value) | −0.009 [−0.029, +0.011] | 3/13 (1 / 2) |
| i038 b10xwide | b10x with a 2,048-start race | b037 Ferranti | −0.084 [−0.110, −0.058], 12/12 | +0.013 [−0.013, +0.042] | 7/24 (3 / 4) |

trendrace's two large wins (r3-c3, r3-c5) are same-basin polish. longrung shows that BASE's 50-step first rung already
holds enough evidence, so ffhand's loss (round 2) came from its 6-step cut. b10xwide reproduces the early-switch gain
on Ferranti (12/12 at 300 s), but the doubled race population adds no depth at 1,200 s. Across rounds 2–6, no change
to which starts survive BASE's race made runs end deeper at 1,200 s.

## Early switch (i035 b10x): screen and confirm

b10x is BASE without the "extra low-fi steps on the 128 survivors until the switch time"
(`lab/r2/b10x.py`, byte-identical to `lowband_runner.method_code(10, True)`).

- Screens: −0.089 [−0.129, −0.053] at 300 s (Leonardo, 10/12) and −0.084 (Ferranti, b10xwide). At 1,200 s it is
  +0.004 [−0.010, +0.018], level.
- Confirm b035 (fresh set 4, 1,800 s, seeds 1–2, Leonardo, paired with the recorded BASE confirm b036; f4-c3 times out
  in both arms, so 9 topologies pair). **The gate is split.** At 300 s b10x has a full-fidelity value on 18/18 runs
  (median first value at 208 s), while BASE has none (median first value at 398 s). At 900 s d = +0.027
  [+0.000, +0.053], deeper on 3/9, so there is no depth gain. At 1,800 s d = −0.002 [−0.039, +0.034].
- Recorder: the project default became `true` during the night. b035 and the 4-h pair run recorded, and their
  controls do too.

## 4-h pair (running)

b038 is lab BASE (i000) on R4 and b039 is b10x (i035) on R4. Both are on Leonardo with the ten official cases and
seeds, 14,400 s, recorder on in both arms, and they were queued together. Leonardo's lab cap is 20 and HX6 holds 18,
so the arms start as slots free; BASE is first in priority, so the arms may not run fully interleaved. This pair
replaces a comparison with GS1-G global40, which ran on lib-v4 through `ct1/runner.py`; the lab arms use lib-v5
through `hx5_runner.py`. Read both arms at 15, 30, 60, 120 and 240 min, using `lab score b039-i035-r4-leo --at S` for
S = 900, 1800, 3600, 7200 and 14400. At 15 and 30 min, also report the share of runs with a full-fidelity value
(BASE is expected to have none until about 0.2 of the budget). As secondary context, compare with GS1-G global40 and
ctl (stating the library confound) and with the leaders' checkpoints (`lab gap`).

## Method notes

- The valley-change null differs by cluster: Leonardo BASE vs BASE changes valley on 6/12 pairs (3/3), Galvani 1/12.
  `lab basins` always prints the Galvani null; this is logged locally in
  `.learnings/2026-11-30-lab-basins-cluster-null.md` with a fix sketch.
- `lab run route` on a batch that already has jobs re-plans it under a new batch ID. b033 → b034 left 4 unpaired
  duplicate runs (~1.3 A100-h).
