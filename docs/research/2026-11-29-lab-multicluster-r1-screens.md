# Lab runs on Leonardo and Ferranti; round-1 start-quality screens (November 29, 2026)

**Question.** Can the lab queue run on Leonardo and Ferranti with the same executed code as Galvani, and do the
round-1 ideas (i019–i023) get deeper than BASE on the 12 screen topologies at 300, 900 and 1,200 s?

## Setup

- **Backends.** `lab run submit --cluster leonardo|ferranti` and `lab run route` (commit 604f6824). Both clusters
  use the held-submit controller `lab/agentkit/slurm/submit.sh` with literal `cluster.env` values. Leonardo charges
  only `aifac_p02_1675`. The engine trees are byte copies of GS1-G's (fused2 `dc50f002…`, dff `3cc5d584…`). The venvs
  reproduce GS1-G's pip freeze exactly (`366ec219…`): Leonardo's existing venv already matched, and Ferranti got a
  new venv installed from the same freeze as binary wheels. Identity records: `fused2/data/lab/{leonardo,ferranti}-source-identity.json`.
- **Smoke compiles.** Each cluster ran one 120 s BASE run on r3-c1 through the controller. Leonardo 65529035
  finished in 750 s wall at 174 evaluations/s. Ferranti 521132 (H100) finished in 791 s wall at 294 evaluations/s,
  1.7× faster. Neither run hung in warmup.
- **Routing.** Galvani was congested (reduced nodes, 14 lab jobs pending), so batches b005, b006, b008 and b009 moved
  to Leonardo. b007 (i021) already had four Galvani jobs, so it was re-planned as b013 on Leonardo and its eight
  local rows were withdrawn. Those four Galvani jobs (3177454, 3177455, 3177661, 3177662) completed and stay in the
  registry unpaired. Ferranti qualified but took no screen, because Leonardo started jobs at once.
- **Control and noise.** Two Leonardo BASE batches (b012, b014) are the control (their mean) and the Leonardo null.
  Same-code σ per topology pair is 0.064 at 300 s, 0.053 at 900 s and 0.074 at 1,200 s (12 pairs; each value is
  uncertain by roughly ±20 %). Galvani's values are 0.040, 0.079 and 0.078. Leonardo BASE minus Galvani's HX5
  `screen-ref` averages −0.017, −0.008 and −0.003 at the three horizons, with spreads at the same-code level, so no
  cluster offset is visible. All pairs stay within one cluster; `lab score` refuses batches that span clusters.

## Result

Paired d = method − Leonardo BASE, mean over 12 topologies, with bootstrap 95 % CI. Negative is deeper. The last
column counts topologies where the method is deeper.

| idea | 300 s | 900 s | 1,200 s | deeper (300/900/1,200) |
|---|---|---|---|---|
| i021 ffrace (b013) | −0.135 (−0.179, −0.089) | +0.048 (+0.005, +0.090) | +0.053 (+0.005, +0.105) | 11 / 3 / 3 |
| i022 ffres (b008) | −0.134 (−0.185, −0.073) | +0.047 (−0.003, +0.101) | +0.037 (−0.007, +0.083) | 11 / 5 / 5 |
| i023 ffknn (b009) | −0.143 (−0.188, −0.096) | +0.057 (+0.022, +0.095) | +0.047 (+0.000, +0.092) | 11 / 3 / 3 |
| i019 snap (b005) | +0.169 (+0.104, +0.237) | +0.052 (+0.014, +0.101) | +0.063 (+0.025, +0.109) | 1 / 4 / 3 |
| i020 qdrace (b006) | −0.006 (−0.038, +0.023) | +0.026 (−0.003, +0.062) | −0.003 (−0.039, +0.042) | 6 / 5 / 7 |

On Galvani, against HX5 `screen-ref`: i017 xover (b003) is +0.008 (−0.013, +0.031) at 1,200 s and i018 nocap (b004)
is +0.027 (−0.004, +0.057). Scores at every horizon are recorded on the nodes.

## What it means

- **Full-fidelity racing trades late depth for early depth.** The three ff variants share the ffrace frame. Each is
  about 0.14 deeper at 300 s, on 11 of 12 topologies, which is several noise SE. Each is about 0.05 shallower by
  900 s, on 9 of 12. The lock-in sibling (ffres) and the similarity cap (ffknn) add nothing visible beyond the frame:
  their d agrees with ffrace's within 0.01–0.02 at every horizon.
- **The 300 s gain does not carry to 900 s here.** A method that switches from the ff frame to BASE's low-fidelity
  race after a few minutes would test whether both can be kept. These screens end at 1,200 s and say nothing about
  4 h.
- **snap is shallower** at every horizon. **qdrace** stays within same-code noise at all three.

## Addendum (November 30): Ferranti controls, i022 confirm and auto-balance

- **Ferranti null.** Two Ferranti BASE batches (b016, b017; H100, recorder off) give σ 0.068 at 300 s, 0.059 at
  900 s and 0.065 at 1,200 s (12 pairs). Ferranti BASE is 0.091 deeper than Leonardo BASE at 300 s (sd 0.059 over
  12 topologies), 0.015 deeper at 900 s and 0.030 deeper at 1,200 s. The H100's speed therefore moves early-horizon
  values by more than the effects we screen for, so Ferranti ideas pair only with Ferranti BASE.
- **i022 confirm (call 1 of 2, forced).** The run is on Leonardo, against a shared Leonardo confirm BASE (b018;
  i022 is b019), on fresh set 4 with seeds 1 and 2 at 1,800 s. f4-c3 hung in the S2fTX warmup compile in both arms
  and both seeds (exit 124 after 71 min). That leaves 9 topologies, scored against Leonardo's screen null at the
  matched horizon.
  - i022 has a feasible full-fidelity value from the first second. BASE's first value comes at about 400 s, because
    its racing phase scales with the budget, so d at 300 s is undefined.
  - At 450 s, d is −0.090 (CI −0.121 to −0.056), deeper on 8 of 9. At 600 s it is −0.033 (−0.061 to −0.003), deeper
    on 7 of 9.
  - At 900 s, d is −0.002 (−0.026 to +0.033); at 1,800 s it is −0.018 (−0.049 to +0.014).
  - The early lead holds on held-out topologies. The late cost seen on the screen does not appear here.
- **Auto-balance** (commits 422fd9e4, a2419d78, dadd9721). Before each pump, an idea batch whose runs are all still
  local, whose cluster is full and which has no explicit route moves whole to the cluster with the most room that
  holds a matching BASE (same stage, budget, recorder setting and keys). Methods are staged on every cluster.
  Submits are single attempts: when one fails, the pump records the job from the controller ledger, or skips the
  row if a concurrent pump already recorded it. Two R2 batches (b021, b025) moved from Leonardo to Galvani and one
  (b022) to Ferranti.
