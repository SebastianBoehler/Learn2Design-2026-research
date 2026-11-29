# GX1 protocol: three cheap variants of global40 against global40 at four hours (November 29, 2026)

Owner approval (November 29, 2026, relayed): "queue all four alongside GM1 and HX5"; no GPU cap, A100-hours logged.
Committed before any scored GX1 run. Exploration only; Codabench is not touched.

## Question

GS1-G put global40 (racing the whole library on the 10-frequency grid to 0.40 of the budget, then S2fTX) 0.13
deeper than ctl on all ten Round 4 cases at four hours ([GS1 result](2026-11-29-gs1-result.md)). One run per case
was too few: the same-method spread is about 0.1 per case (0.33 on c9), and CT1's four-case effect was twice the
ten-case one. GX1 asks, on all ten R4 cases at the full four hours with two draws per arm and case:

1. **C58 − BASE:** does committing at 0.58 instead of right after the racing help? (g40c58 − g40rep was −0.069 on
   four cases in the old venv.)
2. **PE − BASE:** does choosing what the racing hands over by power efficiency, not loss alone, help? (ST1: our
   endpoints sit at the 3.5 MW limit with 4–5 components there; the leaders use the same power in a better family.)
3. **SPLIT − BASE:** do two independent half-budget global40 searches, keeping the better, beat one full one? (Uses
   the large draw-to-draw spread directly.)

## Arms (Galvani `gehler`, `a100-galvani`, QOS normal; one A100-PCIE-40GB, 8 CPUs, 64 GB; 14,400 s each)

| arm | what runs | runner |
|---|---|---|
| BASE | global40 unchanged: `--policy global --global-frac 0.40 --threshold -0.3 --steered frozen/steered-r14.py` | draw 1: GS1-G's runs; draw 2: gx1 |
| C58 | global40 with `--threshold -9`, which never fires, so the run commits at the 0.58 fallback; exactly GS1's g40c58 line | draw 1: `lab/ct1/runner.py`; draw 2: gx1 |
| PE | global40 whose racing hand-over and commit rows are ranked by merit + λ × (components near the hard limit) | gx1 `--pe-lambda λ` |
| SPLIT | two global40 searches, each in its own half of the clock; the better final design counts | gx1 `--split` |

All flags beyond the arm's own are H2H ctl's S2fTX flags (`--k-steps 32 --commit-rows 4 --eval-equivalent
--library assets/lib-v4.json`). The gx1 runner (`lab/gx1/gx1_runner.py`) is CT1's runner with the algorithm replaced
by `GX1` (`lab/gx1/gx1_algo.py`, a subclass of the unchanged CT1 class); CT1, HX1, fused2 and differometor-fast
files are not edited.

**Draws (two per arm and case).** Topology and official optimizer seeds of the ten R4 cases (`lab/gx1/gx1_campaign.py`).
Draw 1 is the official seeding: S2fTX RNG = optimizer seed, racing RNG and fresh starts = topology seed (as GS1-G).
Draw 2 derives both seeds with `gx1_pe.draw_seed(seed, 2, half)` (NumPy SeedSequence of seed, draw, half and
20261129), so the two draws differ in their initial draws, not only in GPU noise. Topology seeds never change.

**BASE draw 1 is reused from GS1-G** (jobs in `gs1-20261128/raw/galvani-g-gs1g/queue/launched.txt`,
`global40-r4-c*`). Conditions checked before this commit: same executed source (the GX1 tree `sb/gx1` was copied
from `sb/gs1g`; `fused2`, `dff`, `src/ct1`, `src/hx1` tree hash 6bf7f14a… on both, CT1 files equal to this checkout,
steered-r14 sha 1abced0f…), same venv (`sb/gs1g/venv-cu12`, used in place, never rebuilt), same seeds (official,
draw 1), same cluster and partition. The only difference is the date (November 28–29 against November 29–30).

**PE term.** At the end of the racing (0.40), the 64 tracked full-fidelity candidates are evaluated once more with
the run's own Objective (one logged 64-row call inside the budget). For each, the term is the number of entries of
`aux['power_values']['hard']` (hard-side carrier powers) at or above 0.9 × the hard limit (`power_thresholds['hard']`,
3.5 MW). The smoke showed only even counts (0–6), so a component at the limit appears to contribute two entries;
the term is used as computed and λ absorbs the scale. The 16 chains are the 16 distinct rows (RMS u-distance ≥ 0.05) in order of
merit + λ × term (locked rows only; unlocked rows keep their merit). At every commit check the committed rows
(up to 4 distinct locked rows) are ordered the same way, after evaluating the locked best points once. *When* the run
commits is unchanged (policy on merit), and the final design is the run's best feasible loss, as for every arm.
λ = 0 reproduces CT1 exactly (unit-tested).

**PE calibration (R3 dev only).** λ ∈ {0.01, 0.03, 0.1} (mild, moderate, dominant against a 4–5-component load),
one draw each on R3 c1, c2, c3, c4 at four hours, same cluster and venv (12 runs). λ is the value with the deepest
mean best feasible loss at 240 min over the four cases; it is committed to this file (launch record) before any PE
run on R4 is submitted. No R4 result of any arm is read before λ is committed. The calibration runs are queued
first; the R4 runs of C58, SPLIT and BASE draw 2 start in the remaining lanes at the same time (they do not depend
on λ and cannot finish before the calibration).

**SPLIT clock.** One process, one Objective, one official clock, one warmup (outside the clock, as for every arm).
Half A sees a window view of the Objective (`lab/gx1/gx1_clock.py`): [0, 7,200 s) of the Objective's own clock.
When half A's last call returns (its fused loop stops at the window end or its internal deadline), half B opens a
window from that moment to 14,400 s, with draw_seed(.., half=1) seeds for the S2fTX RNG, the racing RNG and the
fresh starts. Each half is the full global40 schedule relative to its window: racing to 0.40 of the window (2,880 s
for A), commit checks at 0.40/0.43/…/0.58 of the window, fused refinement to the window end. Kernels warmed before the
clock and the 10-frequency engine compiled during half A are reused by half B (half A pays that compile). Half B
starts from scratch (no state from A besides compiled code). Every evaluation is logged on the one Objective, so the
run's score is the better half automatically.

## Compute and control

- Galvani only; all R4 arms of every contrast on Galvani. Leonardo `aifac_p02_1675` is a fallback only if Galvani
  cannot run GX1 at all, and then for a complete self-contained block (all arms, both draws), never mixed.
- Control plane `lab/gx1/galvani/` (copies of GS1-G's `job.sbatch`, `next.sh`, `submit.sh`: held submit with nonce,
  no-clobber ledger under `.learn2design/slurm-controller/gx1`, scontrol verification, release of that job only;
  each finished job launches its lane's next line). Kill timer budget + 45 min (ABRT first); wall limit 5:00.
- Lanes: at most 18 GX1 jobs at a time (our QOS cap is 36 across GM1, HX5, ST2 and GX1). Queue `main`: the 12
  calibration lines, then the 50 R4 lines (draw 1: C58, SPLIT per case; draw 2: C58, SPLIT, BASE per case); the 20
  PE lines are inserted right after the pointer once λ is fixed. 82 runs, about 350 A100-h.
- A100-hours = Slurm elapsed × 1 GPU, booked in `data/gx1-20261129/gpu_ledger.json`.
- Never touched: GM1, HX5, ST2, GS1/CT1/HX jobs, `fusion-fulltargets045`, other users.

## Readout (`lab/gx1/gx1_readout.py`, committed with this protocol)

- **Primary:** C58 − BASE, PE − BASE, SPLIT − BASE, paired per case on the mean of the two draws per arm, at 60, 120
  and 240 min (best feasible loss so far on the Objective clock), bootstrap 95 % CI over cases (4,000 resamples,
  seed 20261129), wins/10 (first arm deeper). A case enters a contrast only with both draws of both arms.
- **Also reported:** seed-to-seed spread per arm (|draw 1 − draw 2| per case: mean, max, case); per-draw contrasts
  (descriptive); SPLIT's winning half per run; PE's hand-over overlap with the merit pick and the commit checks where
  PE changed the rows; commit times per arm; the calibration table (`gx1_readout.py cal`).
- No pass/fail thresholds. Effects are read against the measured seed-to-seed spread. A run lost to infrastructure
  may be resubmitted once before the readout and is labelled; nothing is rerun because of its score.
- Limits stated in advance: ten cases and two draws; Galvani A100-PCIE only (absolute levels do not transfer to the
  official H100s); BASE draw 1 is a day older than the rest; λ is chosen on four dev cases with one draw (noisy).

## Smoke (not scored)

R3 c5 (dev), Galvani jobs 3176629–3176632: C58 draw 1 (1,080 s), BASE draw 2 (1,080 s), PE λ 0.03 draw 1
(1,800 s; checks `power_values` and the PE records), SPLIT draw 2 (2,400 s; checks that half B opens, races
with the cached low-fi engine and refines). Results go to the launch record below.

## Launch record

(Filled in as dated entries.)

- *Smoke, November 29 (UTC 08:28–09:52), all COMPLETED 0:0, `success`* (`data/gx1-20261129/raw/smoke/`), R3 c5:
  - C58 d1 (3176629, 1,080 s): racing to 0.40, explore at 0.40–0.53, commit at the 0.58 fallback; −0.422.
  - BASE d2 (3176630, 1,080 s): S2fTX seed 2097562565 (draw 2), a different hand-over from draw 1; −0.537.
  - PE λ 0.03 d1 (3176631, 1,800 s): `power_values['hard']` present; hand-over counts 0–6 (most rows 4), PE pick
    15/16 equal to the merit pick, commit rows [0, 1, 2, 3] against merit order [0, 2, 1, 6]; −0.450.
  - SPLIT d2 (3176632, 2,400 s): half A [0, 1,198 s) −0.446, half B opened at 1,198.4 s for 1,201.6 s, raced with
    the cached 10-frequency engine (161k low-fi rows against A's 110k), committed, ended at 2,397 s; −0.505 (B won).
    `ct1.commit.t` of a SPLIT run is relative to its last half's window.
  - Cost 2.78 A100-h. Code changes after the smoke: none (module files renamed `gx1_campaign.py`/`gx1_readout.py`
    so they cannot shadow other campaigns' modules in the test session; protocol wording of the PE term).
- *Main launch, November 29, 09:54 UTC* (after 15ce3a6b): queue `main` = `plan/cal.txt` + `plan/r4.txt` (62 lines);
  18 lanes = jobs 3176677–3176688 (the 12 calibration runs) and 3176689–3176694 (C58 and SPLIT draw 1 on R4 c1–c3).
  At launch HX5 had 32 Galvani jobs (9 running) and GM1 one, so Slurm holds the excess above our 36-job cap.
  PE lines go in with `lab/gx1/galvani/insert.sh` (after the pointer, under the queue lock) once λ is committed here.
- *λ fixed, November 29, ~16:50 CET (before any PE run on R4; no R4 result read):* calibration jobs 3176677–3176688,
  all `success` (`raw/cal/`, `cal-readout.txt`). Mean best at 240 min over R3 c1–c4: λ 0.01 −0.727, λ 0.03 −0.703,
  λ 0.1 −0.634 (dev depth falls as the term's weight rises). **λ = 0.01.** At 0.01 the PE hand-over pick shared 14–15
  of 16 rows with the merit pick and changed the commit rows in 1 of 4 runs; at 0.1 it shared 7–12 and changed them in
  all four. Every calibration run committed at the 0.40 hand-over. PE R4 lines: `plan/r4-pe.txt` (20), inserted
  after the queue pointer with `insert.sh`.
