# H2H protocol: resonant starts at the official horizon, run by run against rank 1 (pre-registered November 2, 2026)

**Status.** Written and committed before any H2H run. The user approved building it to run after PZ1 ("Yes, after
PZ1"), and asked to queue it early rather than wait for PZ1's result. Launch on Leonardo, `aifac_p02_1675` only. This
is exploration; Codabench is not touched.

**Question.** PF1 showed that resonant tunings close two thirds of the generic-to-library gap at 1500 steps. Does
that carry to the official four-hour horizon? And does adding resonant chains to the library open basins that the
library alone does not reach, closer to seament's −0.94?

## Arms (four hours, the ten official Round 4 topologies with their official optimizer seeds)

| arm | runner flags (fused_runner.py, plus `--k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400`) |
|---|---|
| ctl | `--library assets/lib-v4.json` (S2fTX as in INIT1 and Q5) |
| res | `--library assets/lib-empty.json --start-sampler resonant --natives 200`: a 1024-row screen of PF1's resonant starts, 200 diverse natives into the audition, the best 16 admitted, no donors anywhere (empty kick pool) |
| mix | `--library assets/lib-v4.json --start-sampler resonant --natives 200 --native-slots 8`: the library walk fills 8 chains, the 8 best resonant natives by audition merit take the other 8 |

- **The two new runner options** sit in the zero-shot path: `zs_samplers.resonant_x` and `ZeroShot.native_slots`.
  - Their defaults leave S2fTX bit-identical; the test suite checks this.
  - `resonant_x` reproduces PF1's resonly starts exactly.
- **Why reserved slots:** resonant starts need about 300 steps to become feasible. The audition lasts about 90 steps,
  so admission by merit alone admitted no resonant chain in a local check. The local check is described below.
- **References:** seament's and our own official Round 4 scores for the same topology and seed (run number = case
  number), from the release copied at `fused2/data/official-round4/runs.csv`.
  - They ran on the organizers' H100s; our arms run on Leonardo's A100s. The official H100 evaluation counted only
    about 10 % more evaluations than our A100s, so we report raw scores and note the difference.
  - The ctl − seament gap measured at the same seeds is the yardstick.
- **Launcher:** `fused2/leonardo/h2h.sbatch` with `h2h_cases.txt`. Each case's three arms sit next to each other, so
  they run on one node where possible: 8 nodes, 4 runs per node, 8 CPUs per run, 5 h limit, about 130 A100-hours.
  - A compile smoke of every run comes first on the debug QOS (`H2H_BUDGET=300`).
  - A run that fails or hangs is reported as missing, not rerun into this readout.

## Readout (`fused2/h2h_readout.py`, committed with this protocol)

- **Primary:** final best loss per run, and paired differences over the 10 cases with bootstrap 95 % CI and the number
  of cases where the first arm is deeper, for:
  - res − ctl and mix − ctl (does the start help at four hours);
  - each arm − seament (distance to rank 1).
- **Secondary:**
  - each arm's mean and deepest run, and the number of runs below −0.9;
  - the best loss reached by 60 and 120 minutes, against seament's checkpoint means (−0.78 and −0.92);
  - ctl − our official submission.

## How we will read it

We report effect sizes with intervals and no pass/fail cut.

- **res close to ctl:** at the official horizon a physics-written start replaces the library. This would be the
  first no-donor method that matches donors in this problem; October's no-donor arms trailed by 0.66 at two hours.
- **res far behind ctl:** the 1500-step gain does not carry to four hours, and the population effect dominates later.
- **mix deeper than ctl:** resonant chains add basins the library lacks. The size of mix − seament then says how much
  of the gap to rank 1 this closes.
- **No arm near −0.94:** the leaders' mechanism is still missing. That is the expected outcome, and it narrows the
  search to the main loop rather than the start.

**Limits.** One run per case and arm, so case-level noise of about 0.04–0.07 sd (Q5); 10 cases; A100s instead of H100s;
a chart arm waits for PZ1's result.

## Local check before launch (CPU, R4 c1, 4-minute budget)

Both new arms run end to end through `fused_runner.py` on the official R4 c1 seed with a 240-second budget, so the
run ends during or just after the audition.
- *res:* a 1024-row resonant screen (2 rows feasible at step 0); 200 natives, of which 16 were admitted after
  3 rungs; final loss +0.74.
- *Merit admission, the first draft of mix:* all 16 admitted chains came from the library, which is why mix reserves
  8 slots.
- *mix with `--native-slots 8`:* 8 chains from the library and 8 natives admitted; final +0.15, inside the audition.

These numbers only show that the code paths run. Tests: `lab/tests/test_zero_shot.py`, 13 passed, including the
defaults' bitwise equality with S2fTX. Hashes: zero_shot.py bb3a2cfb…, zs_samplers.py
6752029b…, zs_cli.py fe89b283…, fused_runner.py a712e53e… (unchanged),
h2h_readout.py 31fff9cb…, h2h.sbatch cfab8a96…, h2h_cases.txt
1998a2a9….

*Correction before any screen run, November 2 night:* the committed `h2h_cases.txt` (09247ff9…) had lost its
flag column when it was reordered by case. The first compile smoke (63283295–63283298) therefore ran every arm
as plain S2fTX with the default library. Its outputs are kept in `$L/runs/h2h-smoke-noflags-20261102/` and
are not used. The two jobs still running were cancelled. The file was regenerated with each arm's flags
(1998a2a9…), checked line by line, and the smoke was repeated. Nothing else changed.

*Change before any screen run, November 4:* the eight screen jobs waited about 26 hours under Slurm reason
`PartitionConfig`. The PZ1 and KL1 jobs left that state once their limits were lowered, so at the author's request the
H2H limit was lowered from 5:00 to 4:30 with `scontrol update`. Four-hour Q5 jobs took 4:12–4:13. In the H2H smoke all
three arms spent the same time outside the budget (about nine minutes), so a 4:30 limit leaves about 17 minutes of
headroom. The code, cases and readout are unchanged; a run cut off by the limit is reported missing.
