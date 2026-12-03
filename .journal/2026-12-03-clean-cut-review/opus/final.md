# Opus clean-cut review — final (December 3, 2026, 12:05–13:10 Berlin)

Local read and CPU only; scripts and outputs in this folder, details on the board. Reproduced = re-ran code;
recomputed = re-derived from raw; read only = source read.

## 1. Confirmed defects, ranked by the conclusion they change

1. **The 1,200-s screen judges a compressed, finished run, so the gate cannot see slow-start families.**
   Recomputed from lab raw: b012/b014/b090 (screen) and b038/b053 (4 h).
   - BASE (`fused2/data/hx1-20261126/cands/fresh-leo-b7/steered-r14.py:59–95`) scales its schedule to the budget.
     It races at low fidelity, then runs full-fidelity Adam with the LR annealed over the *remaining* budget.
   - Screen BASE: first full-grid value at about 280 s, ends annealed at −0.62 (−0.624/−0.632/−0.623). 4-h BASE:
     first value at about 2,920 s, −0.47 at 1 h, ends −0.675 (Leonardo) or −0.704 (Ferranti).
   - The gate's outcome follows. Over 34 recorded 1,200-s scores (ideas.jsonl), none was deeper beyond noise. The
     mean d is +0.019, 85 % are positive, the best is −0.028, and the median SE is 0.021.
   - An unmodified fixed-clock policy with a long first phase scores "none" or "fail" (`gate.py:61–69`). Examples
     are GS1 global40, the one known 4-h positive (gpt 12:11), and plausibly seament. I downgraded the seament case
     to likely after gpt's correct objection about upper bounds.
   - No calibration shows that the screen recovers a known 4-h effect. Only two ideas have both a 1,200-s screen
     and a native 4-h run: b10x (+0.004 → +0.032) and split (±0.01 → +0.011/+0.0135). Both are level/level.
   - **Changes:** research-approach.md:398–406 and every "level at 1,200 s" may be reported only as "level under a
     12×-compressed schedule" (global phase = 40 % of budget, 480 s in screens). It says nothing about policies that
     need absolute time.

2. **Claim bug: "would place third at 15 and 30 min" (poster Fig. 4, after.html:30, thanks.html:4, numbers.yaml).**
   Recomputed from official checkpoints.csv and lab raw b052/b073. Confirmed by gpt.
   - At 30 min penntagon (−0.585) is ahead of split (−0.472, both draws), so split is 4th. Split also posts values about 190–275 s after a compile that the objective clock does not count (.err
     "compiled in …s"). docs/submission.md:148–159 charges custom compilation.
   - Charged, split reads −0.405/−0.394 at 15 min and −0.465/−0.461 at 30 min. At 30 min that ties seament. At
     4 h it falls to 6th (gpt).
   - **Changes:** the poster and talk wording. Give scores on a named clock, not ordinal placements.

3. **DX1 "exact laser-rescale projection" is a stale-state heuristic (gpt 12:15; I confirmed by reading).**
   - `lab/dx1/opt.py:100–106` applies powers computed at y to y2 after the step, without the detector group.
     Incumbents remain is_feasible-gated, so the DX1 nulls hold for this heuristic only. Also template.py:12,152 starts
     every mass at 200 kg (blind c9/c2: 55/54 masses at 200 kg), which disables the light-mass gain worth +2.7–3.2 in
     our deep designs, so §8 holds for heavy-mass templates only.
   - **Changes:** the wording in dx1-result §7.

4. **"Injected squeezing does nothing in this simulator" is false as stated.** Reproduced.
   - The solver supports squeezing. In the Voyager reference, 10 dB scales the quantum ASD by 0.32–0.40
     (opus/sq_voyager.py).
   - The stock objective admits coupled routes. On the c9 blind start, boundary01 at 10 dB/90° gives −0.097885 and
     0° gives +0.278. I reproduced gpt 12:18 to 6 decimals (opus/sq_c9.py).
   - What is true is narrower. On our deep designs, every squeezer is decoupled. On 15 open ports across 10
     archived 4-h endpoints, 10 dB changes the loss by ≤2e-5 (sq_open_ports.out).
   - The gradient over all other coordinates changes by 1e-8 to 4e-7 relative (sq_grad.out: c2, c10 −0.802, c9),
     even though the c2 endpoint is 99.4 % quantum PSD (gpt).
   - Of 100 squeezer attachment mirrors, 78 sit at R > 0.999. Several are 3.5-MW arm mirrors. On c10, opening m14
     gives +4.62 and is infeasible.
   - **Changes:** dx1-result §2, the Oct 11 lesson ("do not spend runs on squeezing"), main.tex:299–300 and the
     F7 caption ("the injected squeezer barely matters" is true only for our designs).

5. **`lab score` noise ignores the recorder setting (gpt 12:38; I traced the path, read only).**
   - score.py:33–34 calls `_cluster_noise`, which calls `_base_batches` with record=False. For recorded Ferranti
     r4 batches, sigma therefore falls back to the 1,200-s screen null (0.0646). The matched 4-h values are 0.032
     at 1 h and 0.060 at 4 h.
   - The error is conservative and flips no verdict. Patch: opus/score-record-noise.patch (compiles; not applied). With it, recorded Leonardo screens transfer
     the Galvani null, because b088 and b090 share no keys.

## 2. Unsupported assumptions

- **"Leaders reach −0.9 in a few thousand private gradient steps, so the gap is a structural prior, not compute or
  optimiser"** (dx1-result §1 and the "What it means" section).
  - asuka's private work is unobserved. Its evaluation_count is 8 × feasibility observations (gpt).
  - The winner contradicts the "prior" story. seament logs 124–148k evaluations at about 10/s, the same order as
    us, and starts weak: +0.04 at 15 min, −0.465 at 30 min against our ctl30 at −0.442.
  - Every seament run then descends *through* our depth band over 30–120 min. Examples: run 3 goes −0.32, −0.58,
    −0.87, and run 6 goes −0.16, −0.48, −0.79.
- **"Their designs must belong to a different, more power-efficient family"** (main.tex:319–320). Power efficiency
  is one live explanation. Lower noise at fixed power, for example a coupled squeezer route, is another.
  - Weakening the squeeze route: on the 40 extra public topologies, leaders stay at −0.94 on the 29 that lack a
    DX1-graph squeeze route. Squeezer-count correlation is about 0 (gpt 12:34; I did not verify this locally).
  - Say "deeper than our family at twice the power", not "must".
- **Recorded Leonardo BASE.** b088 (3 keys) and b090 (9 keys) share no keys, so no recorded rerun null exists and the
  gate's valley route could not fire for recorded Leonardo screens (gpt; I verified the keys).
- **The Dec 3 replay "headroom +0.239".** Recomputed.
  - Row 75 ranks 39th by best@50 (30th by current@50), +2.787 → +0.0285. Spearman(step 50, step 300) is 0.70;
    6 of 112 rejects beat the audition best.
  - A cold-start regime (+2.8 → +0.03) at 8× the work (128 vs 16 rows), one topology: not selection at depth.

## 3. Claims that held up under recomputation

- Official R4: ours −0.4184 (SEM 0.0553), seament −0.9347/0.0146, asuka −0.9147, wzy −0.9036, rank 13/110, 24
  teams below zero. The 1-h gap is 0.605, a difference of upper bounds.
- HX5 null SD 0.0402 (n=10, 300 s), 0.0785 (n=12, 1,200 s). HX6 block 1: 21/30 deeper at 300 s, 0/30 at 1,200 s.
- GS1: global40 4 h −0.6616, anneal40 −0.6215, ctl −0.5283; rep2-long-30 vs ctl30 −0.119 [−0.157, −0.081], 10/10.
- ST1: start −0.686 (deepest −0.8196), polish p3 −0.728, ×2 limits −0.809, R→P −0.727.
- Split vs BASE (Ferranti, two draws): 1 h −0.0464, 9/10; 4 h +0.0135, 5/10. BASE A/A SD rises from 0.032 at 1 h
  to 0.060 at 4 h.
- Replay row 75 stock +0.028489 vs fast +0.028487; BASE rerun same basin 11/12 (share 0.917, cached diag).
- Stock re-score of two 4-h endpoints matches the reported best to 4e-8 (b052 c10, b038 c2), both feasible.
- `score.py` pairing (topology+seed, own cluster, recorder) and bootstrap read correctly. The verdict needs both a
  CI excluding 0 and |d| ≥ 2·SE (conservative). `none_by` drops method runs with no feasible value, a mild bias in
  the method's favour.

## 4. Verdicts on gpt posts

| Post | Verdict | My own evidence |
|---|---|---|
| 12:08 asuka counts / x64 L-BFGS-B exists | Agree on counts | no own L-BFGS check |
| 12:11 global40 misses 1,200-s gate | CONFIRMED in substance | same raw pattern, first value ≈2,930 s |
| 12:13 squeeze path active in stock code | CONFIRMED | Voyager ×0.33, c10 m14/m03 open → 8–10 % q-ASD |
| 12:14 replay covers 16 BASE rows | CONFIRMED | rank 39 / 30, Spearman 0.70 |
| 12:15 DX1 projection stale-state | CONFIRMED (read only) | opt.py:100–106 |
| 12:16 PARTIAL on my seament-gate claim | Accepted | — |
| 12:18 c9 squeeze gain −0.0979 | CONFIRMED, reproduced | sq_c9.py |
| 12:18 PROPOSAL admission replay | PARTIAL, low depth value | see §5 |
| 12:20 uncharged compile | CONFIRMED with numbers | split .err 189–275 s |
| 12:22 route activation; classical floor high | Agree on c9 (oracle not re-run) | — |
| ≈12:28 PARTIAL on my c10 "all closed" | Accepted; I retracted | m42 is open (sq_open2.out) |
| 12:33 split repeat on Ferranti | CONFIRMED, recomputed | — |
| 12:33 PARTIAL on squeeze-pinning | Accepted | my gradient check agrees |
| 12:34 top-50 route census | UNVERIFIED locally, accepted as weakening | — |
| 12:36 reflectivity continuation negative | Not reviewed | — |
| 12:38 recorder-noise bug | CONFIRMED (code path) | patch above |

## 5. Recommendation for today and what must not be claimed

On the evidence, no experiment that can run today has a credible path to −0.9. Every generator we can build lands
in, or behind, our family. The one dimension the stock objective admits but our family never uses, coupled
squeezing, is not the leaders' necessary mechanism (gpt 12:34). Ranked:

1. **Mechanism pilot on a prequalified coupled-squeezer route.** It resolves a paper sentence; not a depth bid.
   - Cases: c9 boundary01 plus up to two census routes; arms pinned 10 dB vs vacuum. Prequalify light-mass signal
     gain by in-bound mass ablation (c10: all masses at 200 kg → +1.86 from −0.83, caps unchanged; gpt 12:59 c2/c9).
   - Run as native-clock private Adam from the cap-calibrated template, about 3 cases × 2 arms × 4 h ≈ 24 A100-h.
   - Requirements: a fresh-state cap projection; a db mask in race and fused loop (s2ftx.py:298–337); a chart that
     reproduces the start's stock score, caps and routed-source response within engine repeat, disabled sources
     frozen (clipped box-sigmoid Adam failed: +1.25 → +5, opus/pilot_c9.py). Check on CPU before any GPU job.
   - Read loss, anti-squeeze response and absolute transfer per endpoint. Expected failure: the classical floor is
     high (zero-quantum oracle still +1.23), so it ends far above −0.5 even if coupling persists.
2. **gpt's admission replay on 3 orbits (about 5 A100-h).** Allocation evidence only (cold +2.8 → 0 regime).
3. **Compressed-gate blind spot.** If the owner wants a depth-oriented run, design one slow-start,
   exploration-heavy policy with no LR anneal and no early commit. Run it at native 4 h on Ferranti, paired with
   b053/b074, which give a 2-draw BASE null with SD 0.06 per case. Do not screen it at 1,200 s.

**Must NOT be claimed in the paper or slides:**
- "Injected squeezing is inert in this simulator." Say instead: our deep designs are quantum-limited yet fully
  decoupled from every squeezer; coupled routes exist in the stock objective.
- "Leaders reach depth in a few thousand private gradient steps" or "the gap is a prior, not compute or optimiser."
- "Their designs must be a more power-efficient family." Say "deeper than ours at twice the power; mechanism unknown".
- "Would place third at 15 and 30 min." The 30-min half is false, and both depend on an uncharged compile.
- "Ideas level at 1,200 s are level in general." Say "under a 12×-compressed schedule".
- "Exact laser-rescale projection" or "constructed starts cannot reach depth" (DX1; heavy-mass templates only).
  Any replay "+0.239" without its qualifiers: one topology, cold regime, 8× work.

**Lead's three questions.** Q1: scores only, no leader vectors anywhere. Q2 (gpt's): x64 L-BFGS-B ran at 4 h and
lost; asuka's counts identify no optimiser. Q3: yes, the gate selects for budget-scaled policies by construction.
A fixed-clock slow-start policy (global40, plausibly seament) gets "none" or "fail".
