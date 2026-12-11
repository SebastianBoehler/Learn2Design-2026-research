# INIT1 partial readout, why half of INIT1 overran, and the INIT1b and NC1 plans (October 31, 2026)

**Correction (2026-12-11).** The −0.119 is a retrospective oracle contrast on 10 of 20 completed cases, including older-core Round 3 controls. The matched Round 4 contrast is −0.072 across three cases after excluding the stalled c9 control. A completed INIT1b rerun and an executable cheap oracle replacement remain unverified. [Claim ledger E1 and U4](../publications/preprint-202612/claim-ledger.md)

INIT1 was predeclared in the fable-log on Oct 30 at 13:05. Raw data: `.journal/day-review-20261011/fused2/data/init1-20261030/`.
- `raw/` mirrors `$R/fused2/runs-init1` and holds the 20 sweeps, the 20 finished runs, oracle libraries and logs.
- `e4-controls/` holds the Round 3 control runs from Oct 18–19.
- All 151 files equal the Galvani copies by SHA-256, and Slurm accounting is in `sacct.txt`.
- Readout script `fused2/init1_readout.py`, output `readout-partial-20261031.txt`.

This is post-competition research. Nothing new was launched; the plans below wait for the human's approval.

## Why 20 of the 40 four-hour runs overran

All 20 sweeps finished. 20 of the 40 four-hour runs were killed at the 4:55 Slurm limit, and their logs show two
signatures.
- **Silent (14 runs):** Round 4 c2, c3, c5, c7 and c10 (both arms), plus Round 3 c3 and c9 (both seeds). After the
  oracle line, these logs contain nothing but the cancel message. Python's stdout was block-buffered, so they produced
  fewer than about 50 progress lines in 4.9 h, which means the main loop never ran. One log (Round 3 c9) shows three
  XLA compiles of about 2 min each, 15 min apart, during warmup.
- **Stopped at progress 0.75 (6 runs):** Round 4 c4 (both arms), Round 3 c1 and Round 3 c8 (both seeds). These logs end
  at budget progress 0.750–0.757, which is where S2fTX forks annealing clones and doubles its rows. Up to that point the
  fused-step count matches the finished runs (226k at 0.75 against 224k). The objective clock tracks wall time from the
  first call in finished runs (14,398 s against 15,070 s), so these runs stalled after the fork rather than running
  slowly.

**What the cause is not:**
- **Throughput.** The step rate before the stall is normal.
- **The topology alone.** The same Round 3 topologies, including c1, c3, c8 and c9, ran S2fTX on Galvani on Oct 18–19
  (E4) and finished in 4:15. Those runs used the same package hash but an older fast core, which made about 1.46× fewer
  evaluations.
- **A single bad node.** The killed jobs are spread over 12 nodes.

**What it is associated with:** every overrun topology has at least 6 laser ports among its 12 boundary ports, against
a mean of 4.4 for the finished ones. The overlap is at 6. Co-scheduling may also matter: three simultaneous starts on
cn214 and three on cn226 all overran. The stdout buffering hides when each stall began, so the cause stays open.

## INIT1 partial readout

**Stage A: complete on all 20 targets.** All donors outside the target's own orbit were transplanted (1184 on the
target shown below) and run for 300 Adam steps; the best 64 continued to 1500 steps.
- **S2fT's admitted starts lag the best donors:** +0.150 in merit at 300 steps (bootstrap 95 % CI +0.089 to +0.224) and
  +0.190 at 1500 steps (+0.127 to +0.268).
- **Little overlap:** on average only 1.6 of the 16 admitted donors are among the oracle's 16 (range 0–4).
- **Which predictors work:** S2fT's priors and donor losses carry no information about fit on a new target (mean
  Spearman with merit at 300 steps −0.01 and −0.04). Hamming distance carries a little (+0.12). The only useful
  predictor is S2fT's own short audition (+0.56).
- **Where the waste is:** the prior-ordered cap of 203 throws away most good donors before any audition.

**Stage B: partial, 10 of 20 topologies.** These are Round 4 c1, c6, c8 and c9 (oracle against a control run on the
same date), and Round 3 c2, c4, c5, c6, c7 and c10 (oracle against E4 on the same seeds).

| oracle − control, best feasible loss | mean | bootstrap 95 % CI | better |
|---|---|---|---|
| at 15 min | −0.129 | −0.219 to −0.048 | |
| at 60 min | −0.127 | −0.233 to −0.033 | |
| at 240 min (final) | −0.119 | −0.208 to −0.048 | 9/10 |
| final, Round 4 only (clean, same code and date) | −0.168 | | 4/4 |
| final, Round 4 without c9 | −0.072 | | 3/3 |

The advantage appears by 15 minutes and holds to the end, so better starts are a lever. The size is about a quarter of
the 0.52 gap to the leaders. Three caveats keep this partial:
1. **Non-random subset.** These 10 topologies are the ones that did not overrun, and they have fewer lasers.
2. **Round 3 confound.** The Round 3 controls ran on the older core with about 1.46× fewer evaluations, a throughput
   confound of the same sign as the effect.
3. **Round 4 c9 control.** It never reached the fused phase and ended at −0.105. Without it, the Round 4 gain is −0.07.

Under the predeclared reading this is "selection is a lever". The cheap predictor the data points to is to audition
every donor briefly instead of capping by prior.

## Plan 1: INIT1b, completing INIT1 (not submitted)

Launcher: `fused2/init1b_nc1_chain.sh`. Runs use `diag_run.py`, which wraps the unchanged `fused_runner.py`, prints
unbuffered, dumps Python stacks every 5 min and samples the GPU once a minute.

- **D0 diagnostic (`diag`), ≤ 3 A100-h.** Two 1 h S2fTX runs: Round 4 c2 (silent type) and Round 4 c4 (fork at 45 min).
  - If D0 reproduces a stall, the stack dumps and GPU samples show where it is, and we fix it before any rerun.
  - If D0 does not reproduce one, the rerun goes ahead with the instrumentation kept on.
- **Rerun (`rerun`), about 85 A100-h (≤ 120 at the 6 h limit).** The 20 overrun runs, with the same oracle libraries
  (`runs-init1/libs`), seeds and lib-v4 controls.
- **Optional clean Round 3 controls (`ctl3`), about 85 A100-h.** New lib-v4 controls on all 10 Round 3 topologies × 2
  seeds with today's code. This removes the throughput confound from the Round 3 pairs.
- **Readout:** as predeclared Oct 30 13:05, over all 20 topologies, plus Round 4 and Round 3 separately and a
  laser-count split.

## Plan 2: NC1, a start class not derived from our library (not submitted)

**Decision it changes:** whether depth beyond our library's power-limited class has to come from new start
classes. If rule-built starts on the same targets reach clearly deeper than library transplants at equal cost, the
follow-up method should build starts by such a generator rather than by donors. If they do not, the leaders' advantage
is not something a generic start prior recovers. We would then turn to learned or physics-derived constructions.

**Arms**, generated per target by rules from `fused2/nc_sweep.py`, with no library values:
- **uniform:** every coordinate uniform within its bounds.
- **skeleton:** every discrete-class coordinate at a random class value. Mirrors open, coupler 0.99 or wall; masses 10 g
  or 200 kg; lengths 0.1 m or 4 km; lasers 0 or 200 W; squeezers 0 or 10 dB. Tunings are uniform.
- **power:** a power-routing prior. Every laser at 200 W, squeezers off, spaces 4 km with probability 0.8, masses 200 kg
  with probability 0.9 (else 10 g), and mirrors wall, coupler or open with probability 0.5, 0.3 or 0.2.

In the skeleton and power arms, class values sit 2 % inside the bounds so that Adam can leave them.

**Equal-cost control:** INIT1 stage A's library sweep on the same 20 targets. It uses the same number of starts
(1184), the same 300-step Adam run, the same best-64 continuation to 1500 steps and the same merit, and it already
exists.

**Readout (effect sizes, no cutoffs):** per target, each arm's best and 8th-best merit at 1500 steps minus the
library's, plus the number of starts below 0. Each comes with a bootstrap 95 % CI over the 20 targets and a count of
wins. The 16 best starts per arm are kept for a confirmation stage.

**What would count as evidence that a class can reach about −0.9:**
- **Calibration.** On the 10 finished pairs, a design's 4 h result lies on average 0.18 below its 1500-step merit
  (SD 0.10), and less for deeper starts. A class with a path to −0.9 should therefore show 1500-step merits of about
  −0.75 on most targets. The library's best averages −0.43.
- **Confirmation.** A promising arm would then go to stage 2, which needs separate approval: 4 h S2fTX from that arm's
  16 best starts on the 10 Round 4 topologies, paired with the oracle runs, at about 43 A100-h. Only feasible 4 h
  results near −0.9, checked on the reference simulator, would count.

**Smoke test:** CPU, 8 starts × 6 + 4 steps for each arm. All three arms ran and wrote their output, and 3 unit tests
pass (`fused2/test_nc_sweep.py`).

**Compute:** 20 jobs of about 2.2 h each (3 arms × about 40 min), about 44 A100-h, ≤ 60 at the 3 h limit.

## Totals

| stage | jobs | A100-h |
|---|---|---|
| D0 | 2 | ≤ 3 |
| INIT1b rerun | 20 | about 85 (≤ 120) |
| INIT1b Round 3 controls (optional) | 20 | about 85 |
| NC1 | 20 | about 44 (≤ 60) |
| NC1 stage 2 (conditional, later) | 10 | about 43 |
