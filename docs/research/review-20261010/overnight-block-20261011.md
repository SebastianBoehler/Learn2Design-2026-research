# Overnight block, October 11 00:30–12:30 (proposal, not launched)

Planning horizon: one 12-hour block; realign at lunch on new data (human, October 10, 23:20).
Inputs: [panel review](https://claude.ai/artifact/Wj9H9gJtcER1MSGMAV7QoV) (60 four-hour runs),
two literature reports and seven persona proposals (scratchpad copies are retained under
`.journal/day-review-20261010/evening-review/`), and the raw-callable throughput probe below.

## What changed tonight

- **Raw `value_function` is not a throughput lever.** Probe jobs 2954688–2954691 (A100 40 GB,
  four topologies): logged and raw batch-8 paths both give 8.3–9.2 evaluations/s with identical
  losses; raw batch 4 gives 8.0–8.9, batch 1 4.9–5.4; batch ≥16 and batch-8 HVPs run out of memory
  (45–51 GiB). Fused `lax.scan` Adam steps cost the same 0.88–0.98 s. Each new raw JIT costs
  75–150 charged seconds. Rank 1's sparse logging is not a speed trick.
- **The gap is fixed in hour one.** After 60 minutes our descent matches rank 1's (about −0.19 from
  1 h to 4 h). At 60 minutes rank 1 is at −0.35; we are near 0. The median chain sits on a +0.4
  plateau for two hours while one or two chains carry each run.
- **The top two have a floor; we have a lottery.** Per-case SD: rank 1 0.11, rank 2 0.05, ours 0.24,
  with our outcome correlated with topology difficulty (r 0.66).
- **Odds.** Of about 25 fully tested changes since September none gained ≥0.15. A single change
  closing 0.45 is unlikely (~3%); a ≥0.15 gain (about rank 3) is plausible (~15–20%).

- **Grid exploitation ruled out (offline, CPU).** Twelve deep and shallow endpoints re-scored on a
  981-point grid lose ≤0.002 after endpoint correction; scored points are not local dips
  (z −1.6 to +0.4). The deep/shallow gap is broadband design structure.
- **Optical-spring motif (Mara, local CPU re-evaluation).** Deep designs share two facing mirrors at
  the 0.01 kg bound, R ≥ 0.99, 0.1 m apart, carrying 0.1–1.2 MW. Making those two mirrors heavy turns
  −0.56 into +2.56. All 19 of tonight's 60 runs without it end ≥ +0.11; runs with it have median
  −0.29. Motif chains switch on only after 60–90 minutes, and hard topologies rarely admit a motif
  start. A motif-injection fork test is being built for wave 2.

## What a short run can and cannot decide

| Question | Shortest valid run |
|---|---|
| Throughput, memory, compile cost | minutes |
| Mechanism engagement (admission, branch executes) | ≤35 min |
| Operator effect from identical saved states | 20–35 min fork (kill gate only) |
| Early-curve parity with rank 1 at 15/30/60 min | 60 min (kill gate only) |
| Policy ranking or submission choice | 4 h (ρ 0.01 at 35 min, 0.39 at 2 h, 0.76 at 3 h) |
| Value of more compute | 8 h (MAL5 scales its schedule to `max_time`) |

## Schedule (≤30 GPUs; the 36-job cap leaves room for another thread's job)

**Wave 1, ~00:45–04:50, existing qualified bytes**

| GPUs | Arm | Decision it informs |
|---:|---|---|
| 10 | MAL5-new, 4 h, the ten official Round 3 topology/optimizer seed pairs | Same-cohort gap to rank 1/2 at 15/30/60/120/240 min; calibrates our official-equivalent score. Libraries contain R3-derived designs for other topologies; same-topology entries are excluded. |
| 8 | MAL5-new, **8 h**, primary eight topologies, seed 2026101001 (paired with today's 4 h) | What doubling compute buys: ≥0.15 favors depth/time-allocation work; <0.05 drops it. Needs a deployment validator that admits a 28,800 s budget. |
| 8 | MAL5-new, 4 h, eight new outcome-blind topologies | Paired controls for wave 2/3 and library harvest. |
| 4 | Fork tests from identical saved states, 35 min each, rolling from ~02:00 | Kill gates for hour-one operators (below). |

**Fork tests** (harness built 00:45–02:15). Chain states are reconstructed from retained histories
at audition end and at 60/120 min on the primary eight. Adam moments restart in every arm.

- Re-lock: tunings, incidence angles and powers only for 10 min, then full Adam (Urania-style).
- Tuning geometry: wrap tunings on their true periods (180°/cos α: 180° mirrors, ~254.6° beamsplitters
  at 45°) with resonance-scaled steps.
- Power rescale: lasers scaled to 0.98 of the cavity-power limit after each step.
- Early cooldown from 120-min states (MAL's `decay_onset`).
- Control: plain continuation.

Go: the operator lowers the median chain by ≥0.10 at +30 min versus control on ≥5/8 topologies and
improves the best chain by ≥0.05.

**Wave 2, ~05:00–09:00, conditional**

- If an operator passes: MAL5-new + operator (build 03:30–05:00, 35-min qualification), then a
  60-min kill gate on five Round 3 cases versus rank 1's 60-min checkpoints, then 4 h on the eight
  wave-1 control topologies and the ten Round 3 cases (18 GPUs, paired).
- Otherwise: MAL5-new second optimizer seed on the Round 3 cases (capture replicates) and further
  forks for depth-first audition and cyclic annealing.

**Wave 3, ~09:00–13:00**: paired confirmations of any survivor on new topologies, else harvest.
Read at 12:30 (ρ ≈ 0.9 at 3.5 h).

## Lunchtime switch for the next block

- Operator variant gains ≤ −0.10 on ≥12/18 pairs: confirm and propose an upload.
- No operator, but 8 h gains ≥0.15: work on time allocation and depth.
- Both null: start quality (supply census, re-locked transplants, transfer ranking).

## Stop

8-topology MAL-family bakeoffs (C, L, R, CR, union216, MAL5-old), policy choice from short screens,
endpoint second-order polish (≤0.005 measured), raw-loop porting for throughput.

## Safety net (needs the human's approval)

Five personas recommend uploading MAL5-new now; one prefers MAL4-old because MAL5-new reached its
3,600 s audition cap in 5/10 runs. Both beat exact 449 by about 0.27–0.28 over 16 contexts; MAL5-new
leads on two independent panels by about 0.02. Run the official run-local validator first.
