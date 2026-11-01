# Leonardo Q5: four-hour runs match Galvani on average (November 1, 2026)

**Question.** Can four-hour S2fTX results from Leonardo be compared with Galvani results, or do new Leonardo arms
need their own controls? Q1–Q4 ([qualification](2026-10-31-leonardo-qualification.md)) showed the same objective but
trajectories that drift apart, so this compares whole-run outcomes.

**Protocol.** Predeclared in `fused2/leonardo/q5_readout.py` and the fable-log (Nov 1) before any run.
- *Pairs:* 16 runs, each repeating a completed Galvani INIT1 four-hour run with the same code (fused_runner 27a904f8…,
  package 7468924537…), topology, optimizer seed and library. Four are lib-v4 controls (R4 c1, c6, c8, c9). Twelve are
  oracle-library runs (R3 c2, c4, c5, c6, c7, c10, two seeds each).
- *Runs:* jobs 63111764/66/68/70 on `aifac_p02_1675`, four runs per node, 8 CPUs each.
- *Data:* `.journal/day-review-20261011/fused2/data/leonardo-q5-20261101/` holds `raw/`, `SHA256SUMS` (equal to
  Leonardo's), `sacct.txt` and `readout.txt`.

**Deviation.** Both R3 c6 runs (job 63111768) printed nothing after loading the topology and were cancelled at the
5 h limit. They wrote no result, so the readout pairs 14 runs. The script now skips missing results and says so;
nothing else changed. The two R3 c5 runs on the same node finished normally.

## Result

| | Leonardo − Galvani, best merit |
|---|---|
| mean (bootstrap 95 % CI, 14 pairs) | −0.019 (−0.076 to +0.028) |
| median | +0.016 |
| Leonardo deeper | 6/14 |

- **Run-to-run spread:** one run on Galvani varies with sd 0.036 (oracle library, 6 seed pairs) and 0.070 (lib-v4
  controls, 10 seed pairs). Ten of the 14 differences are within ±0.08.
- **Outliers:** the two large differences both favour Leonardo. R4 c9 reaches −0.388 against Galvani's −0.105, and
  R3 c10 seed 01 reaches −0.606 against −0.426. Cross-cluster pairs therefore spread somewhat more than same-cluster
  seed pairs: sd of the differences is 0.075 against an expected 0.051 for the oracle runs, from few pairs.
- **Throughput:** Leonardo evaluates 4 % less per four hours (median ratio 0.96). R4 c9 and R4 c1 are the exceptions
  (0.65 and 1.15).

## What it means

- **No cluster offset:** the CI rules out Leonardo being more than about 0.03 shallower or 0.08 deeper on average.
  Galvani controls can be reused as a reference for Leonardo arms when the effect we look for is clearly larger than
  that. For effects of a few hundredths, run both arms on one cluster.
- **Warmup hang:** R3 c6 hung in warmup on Leonardo even with 8 CPUs. More CPUs fixed R4 c2 (Q4), so CPU starvation is
  not the whole cause. Before a Leonardo campaign, compile every target once in a short smoke job and add a
  warmup timeout that fails fast instead of holding a GPU for 5 h.
