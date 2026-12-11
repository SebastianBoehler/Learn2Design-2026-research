# DX1 protocol: does a feasible design at ≤ −0.90 exist within our reach on a Round 4 topology? (November 30, 2026)

**Correction (2026-12-11).** The −0.686 mean describes ST1’s frozen November 28 panel and the continuations used Adam. The later nominal-cap best-per-case archive averaged −0.809 across runs. Published evaluation counts leave the other teams’ unlogged work unresolved. [Claim ledger G8–G9](../publications/preprint-202612/claim-ledger.md)

**Question.** The leaders reach −0.95 to −0.99 on the ten official Round 4 topologies. Our best feasible design per
case averages −0.686, polish reaches −0.728, and doubling every power limit reaches only −0.809
([ST1](2026-11-29-st1-result.md)). DX1 is an existence search with no time budget: find at least one feasible
design at ≤ −0.90 on any Round 4 case, then describe its structure against our family (series 4 km arms at the
3.5 MW hard limit, a directional-beamsplitter series pair, ponderomotive squeezing with light mirrors).

**Clue that shapes the design.** The official run table (`data/official-round4/runs.csv`) shows asuka making only
256–968 Objective calls in four hours and wzyfromhust 3.3k–6.1k, both with 100 % feasible history. asuka is at
−0.88 to −0.92 after nine logged evaluations (15 min). The leaders therefore optimise privately, on their own copy of
the simulator with their own coordinates and constraint handling, and log only finished candidates. Their private
optimiser reaches deep designs within minutes of one GPU. Our search runs every step through the Objective's
sigmoid chart, where a coordinate on a bound has almost no gradient, and handles the power limits with the
squashed-ReLU penalty. DX1 replaces both, privately, and adds many cold starts.

## Method (`lab/dx1/`)

- `opt.py`: B rows of Adam (β 0.9/0.99, gradient L2 clip 1, LR geometric 0.02 → 0.0005 over a round) on the fast
  core's official objective (sensitivity loss + squashed-ReLU penalty), vmapped on one GPU. Rounds of
  `--round-steps`: the best `--keep` fraction of rows (by best fast-feasible loss) continue, the rest restart.
- Charts (`charts.py`):
  - `sig` is the Objective's sigmoid chart (control).
  - `box` is a projected box: linear reflectivities and squeezing, wrapped tunings and angles, log-scale masses,
    lengths and laser powers (10 decades). It clips after every step, so bound coordinates keep a gradient.
- Power handling:
  - `pen`: the official penalty only.
  - `proj`: after each step every optimised laser is scaled by min(1, 0.999/r), where r is the largest hard- or
    soft-side power over its limit at that step. Carrier powers are linear in the laser powers (checked on c10:
    halving the lasers halves every component's power except one fed only by the homodyne local oscillator), so the
    arms and soft sides are pulled to the feasible side every step. Detector power stays under the penalty.
- Starts:
  - `xuniform`: uniform in the official box (dfbench `random_params_bounded`);
  - `uniform`: uniform in the box chart (log-uniform masses, lengths and powers);
  - `bimodal`: reflectivities pushed to a bound, masses and lengths biased high;
  - `donor`: our best design per case (`donors.jsonl` = ST1 starts).
- `verify.py`: a design counts only after re-evaluation on the reference simulator (plain dfbench `UIFOProblem`)
  at x' = sigmoid_bounding(clip(logit x, ±36)), which the official Objective can reach. Feasibility is the
  reference `is_feasible` at the official limits. The same script writes the structure readout: hard-side powers,
  components above 1 and 3 MW, lasers, squeezing, and bound use per property.

## Waves

1. **Formulation screen** (Leonardo A100, 4 h per run; cases c10, c2, c8, c1):
   - node A: box/proj, box/pen, sig/proj, sig/pen, all `uniform`;
   - node B: box/proj with `xuniform`, box/proj with `bimodal`, sig/pen with `xuniform`, box/proj from the donor.
   - On Ferranti H100 (other six cases): box/proj and sig/pen with `xuniform`.
2. **Scale-up**: the deepest formulation from wave 1 on all ten cases, with several seeds and long walls (8–24 h).
   Add physics-structured starts once wave 1 shows what deep endpoints look like.

**Readout.** We report, per case and arm, the best fast-feasible loss over time and the reference-verified best.
We also give the distribution of row endpoints per round (how often a cold start reaches a depth) and the structure
of each design deeper than −0.80, set beside our donor's structure. There is no pass threshold: the existence target
is ≤ −0.90, and any design deeper than our best per case (and than −0.80) goes to `data/dx1-20261130/designs/` as a
donor for PB1 and R2, and is reported to the parent at once.

**Horizon and limits.** One run per arm and case in wave 1, so differences between arms are descriptive
(existence, not a paired method claim). Fast-core feasibility can differ from reference feasibility at roundoff on
the limit; only verified designs count.

**Compute.** Leonardo `aifac_p02_1675` (never 1636), boost_usr_prod/normal, four-GPU node jobs; Ferranti h100-ferranti
two-GPU jobs. Every job ID is in `data/dx1-20261130/jobs.json`; A100-h and H100-h are in `gpu_ledger.json`.
Smoke jobs: Leonardo 65648621 (debug QOS, 15 min, row counts 64/128/256 and a donor polish) and Ferranti 523305.

## Additions, November 30 evening (before any scored DX1 run)

- **Smoke readout (Leonardo 65648621, c10).** About 200 row-steps/s per A100 at 64–256 rows. Cold `xuniform`
  starts only reach +2.6 after 2,400 steps (15 min) at LR 0.02 → 0.0005, so later arms use larger, slower-decaying
  LRs (0.05–0.2). The donor arm keeps −0.8196 under box/proj.
- **Squeezing is inert in this simulator.** On our c10 and c1 designs, 10 dB at any angle on any squeezer changes the
  loss by < 1e-4, even through a transparent squeezer mirror. On 128 random designs per case, the best gain from
  10 dB over 13 angles is 0.000 in every design. Our designs are quantum-noise limited (noise split on the reference
  simulator: quantum −0.821, amplitude −2.06, frequency −2.50 on c10). So the gap is not injected squeezing and not
  laser noise; it is power routing and optomechanics.
- **The −0.908 c10 design is not feasible.** It is ST1's r2-2-c10 (all limits ×2); the reference simulator gives
  −0.9082, infeasible at the official limits. Our deepest feasible c10 design is ST1's P150 polish, −0.828.
- **c10 first (owner priority).** Eight single-GPU c10 arms on the Ferranti preemptable partition (523435–523442) and
  six seed variants on Galvani preemptable (3180595–3180600). The partitions requeue on preemption, and `opt.py`
  checkpoints every 5 min and resumes (`ckpt.pkl`). Each arm has a 20 h budget.
  - Polish arms start from {−0.8196, −0.828, −0.908 (×2 limits)} with box/proj (noise 0.01 and 0.05), or sig/pen
    (logit noise 0.3).
  - Cold arms: box/proj with `xuniform` (LR 0.05) and `uniform` (LR 0.1); sig/pen and sig/proj with `xuniform`
    (LR 0.2); box/pen with `xuniform`.
- **Plain-beamsplitter arms (PB1 lead, ρ −0.80 between our depth and circulator count).** On the three cases with the
  fewest circulators (c9: 2, c2: 3, c8: 3; our best there −0.634, −0.600, −0.582), with `--start snap`
  (`lab/dx1/starts.py`): mirror tunings locked at 0 or 90 deg, beamsplitter tunings at 0 or 45 deg, mirror
  reflectivities at a bound, beamsplitters near 0.5, heavy masses, 4 km spaces, one or two 200 W lasers.
  - Arms: box/proj (LR 0.05, and 0.1 on Galvani) and sig/pen (LR 0.2).
  - Jobs: Ferranti preemptable 523909–523915 and Galvani preemptable 3180944–3180948; 20 h each.
  - Start losses are no better than uniform (+4 to +9; 60–70 % fast-feasible against 5–14 %). The test is
    where descent from them ends.
- **Chart change before any run started (21:50 CET).** The local box/proj polish of the c10 donors on CPU ran
  18,270 steps (1.8 h). Its two feasible donors never improved (−0.8277, −0.8196), and every copy perturbed by
  0.01 in box coordinates sat at +2.2 to +2.9 without recovering. A linear reflectivity coordinate cannot resolve
  1 − R ≈ 1e-12, and finesse needs log resolution of 1 − R.
  - New chart `lbox`: as box, but with reflectivities in a projected logit box (±28).
  - Every queued `--chart box` job line (Leonardo, Ferranti, Galvani) now reads `--chart lbox`. The jobs read their
    files at start, and the probe hashes them. No job had started.
- **Two fixes before any job started (23:50 CET).**
  - The lbox logit clip ±28 moved our donors (c10 −0.8196 → −0.8178; −0.8277 became infeasible); it is now ±36
    (float64 range), and the round trip is exact.
  - The projection's 0.999 safety factor cost 0.005 on c10 (the designs are that power-sensitive); it is now
    1 − 1e-9, and the feasible donors stay exact.
  - The −0.908 (×2-limit) design scaled to the official limits gives +1.09: the ×2 design is not near a feasible
    deep design.
  - Code synced to all three clusters; queued jobs pick it up at start.
- **Mirror tunings in S2fTC's chart (Dec 1, 02:30 CET, before any job started).** The local lbox polish still did not
  improve on −0.8277, and copies perturbed by 0.001 sat at +2.3 to +2.9: a wrapped linear tuning moves 0.7 deg per
  0.001, far wider than a resonance. lbox now writes mirror tunings as the deviation from the nearest 180-deg
  multiple, t = 1e-10 sinh(w) (S2fTC). Copies at 0.001 noise then sit at +1.1 to +1.6.
  - Sensitivity of the −0.8277 c10 design to 0.001 chart noise, one class at a time:

    | class | loss range | feasible |
    |---|---|---|
    | mirror reflectivities | −0.19 to +0.42 | 0/8 |
    | beamsplitter tunings | −0.53 to +1.67 | 0/8 |
    | mirror tunings | −0.79 to −0.83 | 1/8 |
    | masses | −0.70 to −0.81 | 8/8 |
    | lengths | −0.68 to −0.82 | 8/8 |
    | lasers | −0.13 to −0.83 | 6/8 |
    | squeezing | unchanged | 8/8 |

  - Our family is knife-edge in transmissions, beamsplitter tunings and power. That is consistent with ST1's
    finding that polish gains ≤ 0.04.
  - Code synced to all clusters.
- **Leonardo debug chains (Dec 1, 03:00 CET).** The queue estimates put Galvani preemptable at Dec 3, 06:28 and gave
  no start on Ferranti or Leonardo. The debug QOS allows 2 running jobs per user, each up to 30 min and 32 GPUs.
  - Runs now checkpoint every 120 s and on SIGTERM, and resume. Two chains of 4-node (16 × A100) debug jobs carry
    20 h-budget runs forward:
    - A: `plan/dbg/dbg16.txt`, 10 c10 arms (polish in both charts; snap and xuniform cold starts) and two snap
      arms each on c9, c2 and c8;
    - B: the same arms with other seeds.
  - Jobs: 65712002/65712067 (A) and 65712062/65712071 (B).
- **First window (debug jobs 65712002/65712062, 02:26–02:53 CET, ~4,000 steps × 64 rows per run).** All 32 runs
  checkpointed on SIGTERM and resumed in the follow-ups (65712067/65712071). Best fast-feasible loss per arm
  (chain A / B):
  - c10: polish −0.8278 (sig) and −0.8277 (lbox); cold xuniform sig/pen LR 0.2: −0.046 / +0.437; LR 0.5:
    +0.163 / −0.036; snap: +0.35 to +1.0 in both charts; xuniform lbox/proj: +3.65 / +2.65.
  - c9, c2, c8 snap: +0.57 to +1.15 in both charts.
  - The lbox lead seen at 150 steps is gone by 4,000 steps. Cold starts sit near 0 after 25 min, far from the
    leaders' −0.9 at 15 min.
- The feeder (`lab/dx1/feed.py`) parsed `--until`'s time as a third chain (harmless error); fixed and restarted.
- **Second window (65715314/65715486, ~8,800 steps per run).**
  - c10: polish −0.8281; cold best −0.098 (sig/pen xuniform, LR 0.5) and −0.072 (LR 0.2); snap +0.32 to +0.64 on
    every case; lbox/xuniform +2.0.
  - Resetting the worse half of the rows to fresh starts holds the population at the random-start level.
  - From dbgA4/dbgB4 on, the job files (`plan/dbg/dbg16*.txt`; the pending jobs' copies on Leonardo were replaced
    before start) drop `*10-pol-l` and `*10-x-lp`. They add `*10-long-x` (sig/pen xuniform) and `*10-long-s`
    (sig/proj snap): keep 1.0 (no restarts), LR 0.3 → 0.001 over 60k steps, so 64 rows each descend for the full
    budget.
  - Old run directories stay frozen as they are.
- **Fixed-parameter arms (from dbgA4/dbgB4).** The leaders' logs imply about 4k reference gradient evaluations to
  −0.9 (asuka: 9 logged evaluations in 15 min on one H100), against our 256k (64 rows × 4,000 steps) to −0.05. That
  points at a strong prior that removes most of the search.
  - `--fix prop=value,...` pins properties and masks their gradient.
  - `d10-fix-s`: sig/pen snap with mass = 200 and length = 4000.
  - `e10-fix-x`: sig/pen xuniform with mass, length and power at their maxima.
  - They replace the lbox snap LR 0.1 arms; those old run directories stay frozen.
- **State at Dec 1, 06:00 CET (debug chains at jobs A10/B10, ~4 h of compute per original arm, ~32k steps).**
  Best fast-feasible loss:
  - c10 polish −0.8289 (+0.0012 over the start, both seeds);
  - c10 cold sig/pen xuniform: LR 0.5 −0.151 / −0.056, LR 0.2 −0.081;
  - fixed-prior arm −0.011; no-restart long descents ≈ 0 after 19k steps;
  - best snap arm on any case +0.145 (c2, lbox).
  - Private Adam from cold starts plateaus near −0.1 to −0.15 at our formulation's throughput; none of the priors
    tried (snap locks, pinned masses/lengths/power, laser projection, logit/sinh charts) changes that.
  - Best designs are copied to `data/dx1-20261130/designs/`; `status.txt` is written by `lab/dx1/alert.sh`.

## Switch to the leaders' recipe (owner go, Dec 1 ~07:00 CET)

- **Stopped.** Feeder stopped; 40 DX1 jobs cancelled by exact ID under my user: Leonardo 12 (debug chains and wave 1),
  Ferranti 19, Galvani 9.
  - Correction: Ferranti wave 1 (c3–c9, 523311–523318) had run 3–4 h, not pending. Their old-box-chart and sig arms
    ended at +0.45 to +0.77 and +1.1 to +1.6 (`data/dx1-20261130/raw/ferranti/`).
- **(b) Grid dependence** (`lab/dx1/dense.py`; reference simulator; official 50 points vs 500 points over
  20–5000 Hz; `data/dx1-20261130/dense-500.jsonl`; first 3 of 12 designs before the T3 restart cut the CPU run):

  | case | design | 50-pt loss | 500-pt loss | change | largest dense step |
  |---|---|---|---|---|---|
  | c10 | ×2-limit design (infeasible) | −0.9082 | −0.9095 | −0.0014 | 0.19 |
  | c7 | our best (feasible) | −0.7234 | −0.7316 | −0.0082 | 0.04 |
  | c5 | our best (feasible) | −0.7114 | −0.7197 | −0.0083 | 0.03 |

  Depth does not come from sharp features at the sampled points; the dense loss is slightly better.
- **(a) Constructive starts** (`lab/dx1/template.py`, `lab/dx1/tstarts.py`): a router with the simulator's exact port
  semantics embeds a dual-recycled Michelson. It places the Michelson BS in a plain-beamsplitter cell; the input
  mirror is the PRM, the output-side mirror the SRM, the arm-side mirrors the ITMs, and the next mirror outward the
  ETMs. Masses are 200 kg and lengths 4 km. The router finds a path from a laser to the BS input and from the dark
  port to a D/H readout (plain BS straight or turning; circulators fixed).
  - Templates per case: c2 7, c8 5, c9 4, c6 3, c3/c4/c7 1 each, c10/c5/c1 none.
  - The first c9 starts gave +4.0 to +4.8: the homodyne BS had been zeroed, and no cavity was resonant (powers
    ≤ 200 W).
  - Fixed: the BHD BS stays at 0.5. Locking scans (0.25-deg then 0.002-deg grids) take each ETM and the PRM to
    maximum hard-side power, then the BS and SRM to minimum loss.
- **Bug fixed:** grouped inter-cell lengths have a list property field. `charts.prop_of` now resolves it, and it is
  used by the charts, snap and template starts, and `--fix`. Before, those lengths were linear-charted and never set
  by snap starts.
- **Blocked (10:20 CET):** the T3 restart dropped all cluster sessions (Leonardo certificate; Ferranti and Galvani
  MFA). The Mac load is ~200. The (b) remainder and the c9/c2/c8 locked template starts are queued in
  `plan/tmpl/t1.txt` for one Leonardo debug job.
- **(b) complete** (Leonardo debug 65767738; `data/dx1-20261130/dense-500-leonardo.jsonl`, 15 designs: our best on
  all ten cases, the two feasible c10 designs and three cold c10 designs).
  - Every design is slightly better on the 500-point grid, by 0.0004 to 0.0088.
  - c4 and c6 have sharp dense features (largest neighbouring-point steps 0.73 and 0.47) that do not favour the
    sampled points.
  - Depth is not a grid artefact, so grid exploitation is not the leaders' route.
- **(a) Locked templates.**
  - On c9/c2/c8, the best locked start per template is +1.3 to +3.0 (best feasible +3.0 to +3.8).
  - On c2, locking does build 3–5.6 MW in two arm components, but the readout still fails: a dark fringe on a DC
    detector carries no signal without an offset.
  - Starts now come from `tstarts.py` (written after every template). They are optimised in a 16-GPU debug chain:
    tmpl2 65774353 (starts for c9, c2, c8, c6), then optA1 65774360 (`plan/tmpl/opt.txt`: per case sig/pen LR 0.02
    and 0.1, sig/proj LR 0.02, lbox/proj LR 0.005, 64 template rows each, no restarts).
  - Fed until Dec 2, 12:00 CET.
- **Fan-out (Dec 1, 11:00–12:30 CET).** Locked starts for c3/c4/c7 (debug 65779060). Best per case: c3 +1.45
  (feasible +3.54), c4 +1.03 (+2.18), c7 +2.79 (+3.72).
  - Leonardo normal: one 4-GPU node per case for c9/c2/c8/c6, 11 h (65778625, 65778790, 65778873, 65778920): three
    lbox/proj template arms (LR 0.005, 0.01, and 0.002 with snap reseeding) and an our-family polish control.
  - Galvani a100 normal (all pending; 671 jobs ahead, fair share 0.20):
    - c9/c2/c8/c6, 3182508–3182555: template lbox/pen, a second template lbox/proj seed, cold snap, our-family
      polish control;
    - c3/c4/c7, 3182648–3182657: template lbox/proj at LR 0.005 and 0.01, cold snap.
  - Debug chain optA from optA3: only lbox template arms (the sig template arms stayed at +2.4 to +3.7). After ~6k
    steps the best are c6 +0.25, c8 +0.33, c2 +0.45, c9 +0.46. c3/c4/c7 are added.
- **Server-side chains (Dec 1, 13:30 CET; owner offline 13:00–17:00).** `lab/dx1/chain.py` writes
  `$ROOT/chains/<name>.sh` on Leonardo. Every debug job started with `DX1_CHAIN=<name>` submits exactly one successor
  (afterany on itself) until Dec 2, 12:00 CET, or until `chains/<name>.stop` exists; IDs go to `chains/<name>.log`.
  - The local feeder is retired; its pending optA5/optB2 were cancelled by ID and replaced by the chain heads
    65788309/65788310.
  - Verified: both heads ran 26:42 and submitted 65791106/65791107 from the compute node.
  - Best at 13:22 CET:

    | case | arm | best |
    |---|---|---|
    | c6 | template | +0.181 |
    | c8 | template | +0.239 |
    | c2 | template | +0.428 |
    | c9 | template | +0.430 |
    | c6 | optB variants | +0.37 to +0.39 |
    | c10 | polish | −0.8297 |
- **Centre starts (Dec 1, 16:20 CET).** The template arms (c6 +0.156, c8 +0.159) and the optB template variants
  (+0.16 to +0.17) have plateaued; the Galvani fan-out and the Leonardo normal nodes are still pending.
  - New start mode `center`: the official chart around z = 0 with spread σ = 0.3, i.e. midpoint reflectivities,
    masses and lengths, tunings near 0 (locked), 100 W lasers. Start losses are +5.1 to +6.4, all infeasible, like
    random starts; the test is where descent goes.
  - From the next chain jobs, all ten cases:
    - optB (`plan/tmpl/optB2.txt`): sig/pen, LR 0.05 on all ten and 0.1 on six;
    - optA (`plan/tmpl/optA2.txt`): lbox/proj LR 0.01 on all ten, lbox/pen on six.
  - Both use keep 0.5 with 6,000-step rounds.
