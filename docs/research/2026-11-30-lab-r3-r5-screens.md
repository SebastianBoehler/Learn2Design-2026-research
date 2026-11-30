# Lab rounds 3–5: BASE-frame variants, early switch, and cluster nulls (November 30, 2026, ~02:30 UTC)

Follows `2026-11-30-lab-r2-screens.md` (same setup: 1,200 s screens, 12 topologies, seed 1, on-cluster BASE, d =
method − BASE with bootstrap 95 % CI; Leonardo and Ferranti batches pair with two BASE batches, so they have 24 pairs).

## Results

| node | idea | batch, cluster | d at 300 s | d at 1,200 s | valley changes (deeper / shallower) |
|---|---|---|---|---|---|
| i026 niche | ffhand + lock-pattern clearing | b022 Ferranti | +0.078 [+0.031, +0.128] | +0.049 [−0.010, +0.120] | 10/24 (5 / 5) |
| i031 inpaintb | BASE; 128 cap rows → donor mosaics | b027 Leonardo | −0.021 [−0.050, +0.003] | +0.029 [−0.002, +0.063] | 8/24 (3 / 5) |
| i032 nicheb | BASE; lock-pattern clearing at its cuts | b028 Leonardo | −0.008 [−0.038, +0.018] | +0.020 [−0.001, +0.040] | 10/24 (4 / 6) |
| i033 ffhead2 | ff head to 0.25 of phase, then BASE race on all 1,024 | b029 Leonardo | +0.021 [−0.039, +0.097] | +0.023 [−0.011, +0.065] | 9/24 (2 / 7) |
| i034 lb6x | low-band race, full fidelity as soon as 128 remain | b030 Leonardo | −0.127 [−0.170, −0.079], 11/12 | +0.020 [−0.009, +0.064] | 11/24 (5 / 6) |
| i035 b10x | BASE, full fidelity as soon as 128 remain | b031 Leonardo | **−0.089 [−0.129, −0.053], 10/12** | **+0.004 [−0.010, +0.018]** | 10/24 (4 / 6) |

## Observations

- **Cluster nulls differ for valley changes.** Two Leonardo BASE batches change valley on 6/12 pairs (3 deeper, 3
  shallower). Galvani's HX5 rerun changes valley on 1/12. On Leonardo, valley-change counts of 40–55 % are therefore
  at null level, and only the Galvani batches can resolve a basin-selection effect of a few pairs. (`lab basins --null
  --cluster leonardo` prints the Galvani null; the Leonardo figure is `lab basins b014-i000-screen-leo`, i.e. b014
  against b012.) Throughput is not a confound: median evaluations/s are 119–126 for all Leonardo batches, BASE
  included.
- **BASE's extra low-fi steps buy nothing measurable at 1,200 s.** b10x removes only the "extra low-fi steps on the 128
  survivors until the switch time". It reaches full fidelity ~110 s earlier and gains −0.089 at 300 s, with 1,200 s
  level. This is the cleanest early-depth gain so far: ffrace's early gain costs ~0.05 at 1,200 s, b10x's costs
  nothing detectable. The low-band grid (lb6x) adds about −0.04 more at 300 s; at 1,200 s its +0.020 comes mostly from
  one topology (r3-c1 +0.227).
- **Every race-side change that alters which starts survive is level to slightly shallower at 1,200 s.** This covers
  donor mosaics, lock-pattern clearing, a shortened race for an early head, and the ffhand frame. In these screens,
  BASE's 50-step low-fi race over 1,024 random transplants is a strong local optimum for valley choice. inpaintb's
  "repair" rewrote a median ~150 of ~185 keys, because few donors match the target cell by cell, so a light inpainting
  needs a softer match rule than exact cell letters.

## Running and queued

- b035: `lab confirm i035` (fresh set 4, 1,800 s, seeds 1–2, Leonardo; BASE confirm b018). It was forced, as i022's
  confirm was, on the 300-s priority. It uses `lab/r2/b10x.py`, byte-identical to the screened runner's racing module.
- Galvani, pinned for the tight null: b032 trendrace (rank halvings by an extrapolated low-fi curve), b033 longrung (a
  100-step first rung), b037 b10xwide (2,048-start race funded by the dropped extra steps).
