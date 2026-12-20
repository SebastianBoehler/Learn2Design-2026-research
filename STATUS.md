# Current Learn2Design status

## Readout as of December 11, 2026

- **Competition.** Final Codabench submission 629 (S2fT) scored −0.418 in the official ten-case Round 4
  evaluation, rank 13 of 110. The [manifest](submissions/current/manifest.json) records the artifact and historical
  upload state. The [technical report](technical_report/arxiv/main.tex) describes the entry; the version emailed for judging is in git history (`3869c68e9`).
- **Post-competition.** Global40 remains the toolkit's BASE. Eight complete reskeep256 batches on the same ten
  Round 4 cases average −0.741 at four hours of Objective time (range −0.756 to −0.723). The corresponding mean
  is −0.724 with a fixed 600 s charge. Each batch falls between the official fourth and fifth scores in both
  readouts. The batches ran with our fast solver on Leonardo and Galvani A100s and Ferranti H100s, while the official
  scores come from the organizers' H100 runs on the challenge simulator, so this is not a placement. See the [claim ledger](docs/publications/preprint-202612/claim-ledger.md) for clocks and case scope.
- **Publications.** The SPRIND embargo lifted December 11. The [December preprint plan](docs/publications/preprint-202612/plan.md)
  tracks the VALLEY-inspired comparison and the owner's manuscript gates. Use the records below for dated campaign
  observations.

## Dated campaign entries

**December 20, Berlin — [Metal scaling and donor-free allocation](docs/research/2026-12-20-metal-scaling.md).**
On three 3×3 layouts, median paired simulator throughput changed by +4.1% at
16 designs and +5.3% at 2,048. At 32 paths, parallel optimizer updates
raised median warm search throughput from 378 to 529 designs/s. One and two paths saw
no reliable improvement. At 1,792 gradients on ten new donor-free layouts, dynamic
selection averaged 0.3688 versus 0.4037 with a fixed cut. All 20 endpoints passed
stock checks. One layout drove 81% of the gain. The timed search keeps its default
selection policy. Local source changes only.

**December 20, Berlin — [Lux figure audit](docs/research/2026-12-20-lux-figures.md)
and [adaptive Metal search](docs/research/2026-12-20-metal-pools.md).**
Lux's four-hour Round 4 mean was −1.162. The separate 24-hour means were −1.13351
for a paid library on 15 paired 4×4 layouts and −1.244831 on ten 3×3 layouts with
four readouts and 36 inline squeezers. The local 60-second adaptive study on
the ten Round 4 layouts averaged −0.8443, with all endpoints independently verified.
Two new transfers rescued the weakest layouts. The offline library cost is separate.
The mean first crossed −0.8 on Metal at 43.61 seconds per layout. A donor-free
replay on ten new layouts favored recent progress over a geometry predictor.
See the [figure data](docs/research/data/2026-12-20-lux-figures/) and Appendix C.
No cloud runs, publication or submission changes.

**December 20, Berlin — [bounded Round 4 search on Apple Silicon](docs/research/2026-12-20-lux-matched.md).**
With the stock 3×3 bounds and power limits, the hybrid beat fresh starts on nine of ten layouts
at 20 seconds (−0.453 versus −0.008). At 60 seconds it averaged −0.591. Six layouts reached
−0.8 and two reached −0.9. The public DIFO 0.3.1 wheel reproduced the fastest case's −0.9
crossing at 3,210 evaluations in 17.1 search seconds. All 30 primary and paired endpoints
passed stock checks. The earlier four-hour H100 mean of −0.978 and Lux's reported −1.162
remain lower. [Appendix B](docs/publications/preprint-202612/paper/appendix.tex) and the
local source archive include the new comparison. No submission changed.

**December 20, Berlin — [donor-free search and lane selection](docs/research/2026-12-20-donor-free-search.md).**
At 2,048 queries per layout, starts with transmission-scaled tuning and mixed masses beat uniform
starts on all ten released cases and the earlier structured sampler on eight. All 60 initialization
winners passed stock checks. On ten fresh layouts, paid low-curvature probes never changed which
two lanes advanced. A large projected step on released case 2 led to −0.81078 with 4 km limits
and −1.28610 with 40 km limits at 4,000 frequencies. The latter exceeds six length bounds.
These are local screens. The four-hour method and submission remain unchanged.

**December 20, Berlin — [local grid and allocation screen](docs/research/2026-12-20-grid-search.md).**
On case 2, raising the segment limit to 40 km and retuning produced a design scoring −1.33565
on the stock 50 frequencies and −1.32819 at 4,000 frequencies. Eight lengths exceed the competition
bounds. Reopening the four-hour b216 uniform-start case 4 endpoint with longer arms reached
−1.17515 at 4,000 frequencies. Neither 4×4 nor 5×5 transfer improved direct 3×3 continuation on case 2.
In a separate donor-free replay, structured starts beat uniform starts on 8/10 released layouts
at the same fixed cut.
The new runs are short screens. No change to the competition entry or DIFO release.

**December 16, 05:13 Sydney — final Ferranti batches complete.** Slurm recorded successful exits for
all 34 jobs in b216–b219 and an empty account queue. All 20 new H100 endpoints from b217 and b218
passed the 50-frequency reference check. With 192 starts and branching, the library improved on random
starts on all eight evaluation layouts (−0.169 ± 0.030). From matching library designs, branching
averaged −0.972 versus −0.957 for halving on c3–c10. The paired interval includes zero. Reducing
random starts to 96 brought the first branch forward but raised mean loss by 0.077 ± 0.096.
The [preprint](docs/publications/preprint-202612/paper/main.pdf) now includes both batches.
The [ledger](docs/publications/preprint-202612/claim-ledger.md#final-branching-comparisons-2026-12-16)
records the contrasts, controls and endpoint checks. No arXiv submission.

**December 15, Sydney — [merged preprint](docs/publications/preprint-202612/paper/main.tex) revised locally after review.** On c3–c10 with 192 starts and matched halving, library minus random was −0.394 ± 0.112 across eight pairs and −0.380 ± 0.128 across the six that passed both reference checks. The two branching estimates share the same trimming controls. The original 95% paired interval includes zero. The [ledger](docs/publications/preprint-202612/claim-ledger.md#preprint-2026-12-15) separates the 72 Table 1 endpoints from the broader 110-endpoint check. The [build guide](docs/publications/preprint-202612/paper/README.md) covers the six figures, run records and standalone archive. No push or submission.

**December 15, 18:05 Sydney — b216 (repeat of 192-lane branching) complete, all ten on GPU: the gain replicates.** Repeat vs recycle-192 on c3–c10: −0.107 ± 0.050, deeper on 6 of 8 (original −0.103 ± 0.050, 6 of 8); repeat vs original over c1–c10: −0.002 ± 0.028, per-layout sd of the run difference 0.089 (donor repeat 0.027), so single donor-free runs are about three times noisier and per-layout winners flip between draws. Same executed sources and seeds as b212/b215. Preprint rebuilt with the repeat (abstract, Sec. 5.2, Fig. 2a diamonds, limitations, Table 2); query logs still copying. b217 c1/c2 running; b218 queued behind b217.

**December 15, 03:25 Sydney — b215 c9 landed (GPU, −0.836); preprint built locally, not pushed.** Branch against recycle at 192 lanes, c3–c10: −0.103 ± 0.050, deeper on 6 of 8; donor-192 halving against branch-192: −0.153 ± 0.022, 8 of 8; recycle 192 against 768 unchanged at +0.034 ± 0.045. c9's best design is feasible on the reference evaluator (50 rescored runs, two b177 designs infeasible by < 3e-10). The [preprint](docs/publications/preprint-202612/paper/main.tex) and its numbers regenerate with `make data && make` in `paper/`; the [claim ledger](docs/publications/preprint-202612/claim-ledger.md) section "Preprint (2026-12-15)" maps claims to receipts. 06:30: b216 c1/c2 done on GPU (repeat −0.874/−0.780 vs b212 −0.823/−0.846, b213 trim −0.673/−0.644; development cases only); the other 28 b216–b218 jobs are pending on priority. Arms enter the paper once complete on c3–c10; each needs a sentence. Owner approval needed before push or arXiv.

**December 14, 23:40 Sydney — b219 read: the gain is branching, not the smaller lane count.** All results used are on GPU; the CPU-fallback runs are replaced by their reruns (b212 c8 by b215; b213 c3/c4/c7/c8 by b219). b212 c9 is still running (541840). [Readout](.journal/day-review-20261011/fused2/valley-20261212/review-branch/readout-b212-b213.txt); the readout now merges rerun batches per case.
- Branch against recycle, both at 192 lanes (b212 − b213), c3–c8 and c10: −0.110 ± 0.057, branch deeper on 5 of 7 (level on c6, behind on c8 by 0.07). On development cases c1 and c2, branch is ahead by 0.15 and 0.20.
- Recycle at 192 lanes against 768 lanes (b213 − b177), c3–c10: +0.034 ± 0.045, deeper on 3 of 8. Fewer lanes and an earlier cut alone do not help.
- Branch at 192 lanes against the 768-lane recycle reference (b212 − b177), c3–c8 and c10: −0.067 ± 0.029, deeper on 6 of 7.
- Reading: branching pays when the cut leaves time for many rounds (22–33 here, against 5–15 in b211, where it was level). Single draws per case and GPU nondeterminism apply; b216, the b212 repeat, measures run-to-run noise.
- b214 (b210 c1/c2 rerun, GPU): c1 −0.316, c2 −0.851. 30 of our jobs remain pending (b216–b218).

**December 14, 15:25 Sydney — b219 moved to the front of our Ferranti queue (owner: "feel free").** `scontrol top 542255,542256,542257,542258` reorders only our own pending jobs, so the b212-vs-b213 control finishes first. Running and on GPU: b213 c9/c10 (541670, 541671) and b214 c1/c2 (541837, 541838); 36 of our jobs still pending, cluster-wide 91 running and 288 pending.

**December 14, 12:55 Sydney — b212 complete; mlcbm002 hit four more b213 jobs; rerun b219 queued (owner: "Fix all").** b213 was submitted before the node exclusion and GPU guard existed, and Slurm keeps the script from submission time. Its c3 and c4 (541664, 541665) completed on CPU and are invalid; c7 and c8 (541668, 541669) were running on CPU and were cancelled by exact ID. `ExcNodeList=mlcbm002` was set on the still-pending c9 and c10 (541670, 541671). b219 (542255–542258) reruns b213 c3, c4, c7 and c8 with the same flags on source 510b3f8395c5e0b9 (job script only differs from b213's 507863708ce3fc7e). Ferranti is congested: at 12:55, 0 of our 40 jobs were running and the cluster had 306 pending. [Readout](.journal/day-review-20261011/fused2/valley-20261212/review-branch/readout-b212.txt).
- b212 (branching, 192 lanes) against b177 (recycle, 768 lanes), on GPU cases c3–c7 and c10: −0.092 ± 0.019, branch deeper on 6 of 6 (c3 −0.912, c4 −0.837, c5 −0.774, c6 −0.838, c7 −0.767, c10 −0.801). c8 and c9 rerun as b215. The cut falls at 2.4–3.2k s, giving 22–33 rounds. The best lane is always a copy, and 8–11 families survive.
- Against b213 (recycle, 192 lanes) only c5 and c6 are valid so far: −0.027 and +0.003. On development cases c1 and c2, branch is ahead by 0.15 and 0.20. So far, most of b212's gain over b177 may come from the smaller lane count and earlier cut rather than from branching itself (b213 against b177 on c5/c6: −0.141, −0.077). The b219 reruns decide this.

**December 14, 10:45 Sydney — final batch queued (owner: "one final batch … then I can start writing the preprint").** Early b212 read (branching at 192 lanes, 7 of 10 cases): deeper than b177 on all 7 (c3–c7 −0.085 ± 0.021); the cut falls near 3k s, giving 22–29 rounds. b213 (recycle at 192 lanes) separates branching from the earlier cut and is still running. Final batch, Ferranti, Round 4 c1–c10, official seeds, 14,400 s, existing reviewed code (source 510b3f8395c5e0b9), CPU smoke of each new configuration passed:
- b216 (542184–542193): exact repeat of b212, a second draw (GPU nondeterminism makes it independent).
- b217 (542194–542203): branching at 96 lanes (`--starts uniform --lanes 96 --allocation branch --rungs 2000 --slots 24`): earlier cut, more rounds.
- b218 (542204–542213): donor starts with branching at 192 lanes; context against b163/b169 (donor halving, −0.957/−0.952).
- Read with b212/b213, b214 (b210 c1/c2) and b215 (b212 c8/c9). After this the challenge experiments close and the preprint starts (plan gate, Dec 14).

**December 14, 10:20 Sydney — b211 read: branching at 768 lanes is level with recycle; it gains only where the cut leaves time.** All ten jobs on GPU, status success. [Readout](.journal/day-review-20261011/fused2/valley-20261212/review-branch/readout-b211.txt).
- c3–c10: b211 − b177 = +0.02 ± 0.03, branch deeper on 3 of 8 (means −0.714 against −0.735). In every case the run's best lane is a copy, and 8–10 families survive to the end.
- The cut fell at 9.8–12.5k s, leaving 5–15 rounds. Branch is ahead on the three cases with the most rounds (c7 with 15, c4 with 12, c10 with 9: −0.07, −0.03, −0.08) and behind on the five with 5–10 rounds (+0.03 to +0.10). Across c3–c10, the correlation between rounds and the difference is −0.66 on 8 cases. b212 against b213 (cut near 3k s) tests the long-time regime directly.
- Pairing caveat: b211 and b177 share their starts (equal `initial_y_sha256`), but the query streams first differ at row 6 by 1e-15 in the loss (GPU floating-point nondeterminism, amplified by the trust-region dynamics), so the finalists differ. Each 4-h run is a fresh draw from the same starts. There is no repeat of b177, so per-case differences include run-to-run noise of unknown size.

**December 14, 09:45 Sydney — b210 read: the Fable start program is not better than uniform at 4 h; its random power-scaled family carries the depth.** All b210 jobs on c3–c10 ran on GPU; c1–c2 rerun as b214. [Readout](.journal/day-review-20261011/fused2/valley-20261212/k1/readout-b210.txt).
- End of budget, c3–c10: b210 − b177 (uniform) = +0.17 ± 0.09, b210 deeper on 3 of 8; b210 − b204 = +0.07 ± 0.08. At the cut, b210 is slightly ahead of b177 (−0.04 ± 0.06, 5 of 8) and reaches the cut earlier on every case (9.6–11.8k s against 10.7–12.7k s).
- The split by case follows the program's start families (lanes 0–479 Michelson, 480–671 random power-scaled, 672–767 continued rejects). Michelson lanes win the cut (12–50 of the finalists) and stall near −0.2 on every case. The best lane is a random power-scaled one on c4, c6, c7, c9 and c10 (−0.79, −0.31, −0.80, −0.72, −0.81). Where no such lane went deep (c5, c6, c8), the run ends at −0.23 to −0.31.
- Reading: the designed interferometer is a fast shelf that crowds the finalist slots; the depth comes from near-uniform designs started feasible by scaling all laser powers to 30–90 % of the limits. A candidate follow-up, untested: uniform starts with that power scaling, all 768 lanes.

**December 14, 07:20 Sydney — Ferranti node mlcbm002 ran four jobs on CPU; reruns queued.** On mlcbm002 the jax cuda12 plugin failed to initialise (`.err`: "Jax plugin configuration error … xla_cuda12.initialize()"), and the runs fell back to `TFRT_CPU_0` at about 10 rows/s: b210 c1 and c2 (completed with about 140k rows, no cut, best +0.14; not a method result) and b212 c8 and c9 (541659, 541660, still running on CPU). Every other b210–b213 job reports a GPU. Fix: the Ferranti job script now excludes mlcbm002 and exits before the run when JAX sees no GPU. Deployed as source 510b3f8395c5e0b9; only the job script changed, and the executed runner sources are unchanged. Reruns: b214 = b210 c1/c2 (541837–541838), b215 = b212 c8/c9 (541839–541840). 541659 and 541660 were cancelled by exact ID after an ownership check (owner: "Cancel both"). Early b210 read (c3, c4; c1–c2 development cases pending rerun): c3 −0.594 against b177 −0.830 and b204 −0.728; c4 −0.790 against −0.775 and −0.689.

**December 14, 03:00 Sydney — Fable program at 4 h and K3 branching queued on Ferranti (owner: "launch both, Fable program at 4h and K3 branching").** Round 4 c1–c10, official seeds, 14,400 s, VALLEY-inspired on difo.
- **b210, Fable start program** (541626–541635): `--starts file --start-file k1-prog-fable-s1-n768 --lanes 768 --allocation recycle --rungs 2000 --slots 24`, the b177/b204 setup with only the starts changed. Draw: program sha 8d7156d7…, seed 1, n = 768 on each case's 96 rejects (outside the budget, as in b204). At n = 768 the frozen program's own split gives 480 Michelson, 192 random power-scaled and 96 continued rejects (at n = 96: 60/12/24). Pairs: b177 (uniform) and b204 (boundary-first).
- **K3 branching** (`--allocation branch`, `lab/valley/branch.py`): recycle plus rounds every 2,000 queries per finalist. The worst 8 of 24 finalists leave, and each freed slot gets a fresh lane at a top finalist's best feasible design (new curvature, 1e-5 chart jitter), with at most 3 slots per family (so at least 8 families). This is a restart at the best design, not the design note's state-copying sibling test (review F4).
  - [Review](.journal/day-review-20261011/fused2/valley-20261212/review-branch/REVIEW.md): PASS WITH FIXES. F1 (the family cap could be exceeded) is fixed, with a randomised property test that fails on the old logic. `--branch-kill 0` reproduces recycle's query stream exactly. The deploy manifest now ships branch.py.
  - b211, branch at 768 lanes (541642–541651): pairs with b177; identical up to the cut, which falls at about 11–12.6k s, leaving roughly 5–12 rounds.
  - b212, branch at 192 lanes (541652–541661), and b213, recycle at 192 lanes (541662–541671): cut near 3k s, so branching runs most of the clock.
- **Source mix (owner approved):** Ferranti redeployed to source 507863708ce3fc7e while b210 c5–c10 were pending. b210 c1–c4 started on c1e7a69a0df800f8, the rest run the new tree, whose recycle path is unchanged.
- **Readout:** best at the end per case against the pair, with the number of rounds, copies and copy queries, and the families left at the end.

**December 14, 01:55 Sydney — b178 complete: uniform vs donor on h7 at 4 h.** All 52 Galvani jobs COMPLETED with status success; b167 has results for 48 (none for c14, c17, c36, c50). Over the 48 pairs, uniform with 192 lanes (b178) averages −0.489 and the donor library with 48 lanes (b167) −0.924; difference 0.435 ± 0.038, donor deeper on 47 of 48 (gaps −0.04 to +1.02). The 33-pair interim read (0.43 ± 0.04) stands. No lab jobs are queued on Galvani or Ferranti.

**December 13, 21:30 Sydney — E1, agent round 2 and E6 read; one Fable result shifts the typical lane.** All Galvani jobs b199–b209 COMPLETED with 96,000 rows. [Readout](.journal/day-review-20261011/fused2/valley-20261212/k1/readout-r2-e1-e6.txt).
- **E1:** uniform on c3 with three more seeds gives +0.117, +0.143, +0.124 against −0.405 at the official seed. The best-of-96 readout at 2,000 queries varies by about 0.5 from seed alone, so the single-seed wave 1 and wave 2 rankings (gaps of 0.1–0.4) are within noise. Wave 2 completed with HF (c3–c9 mean +0.09) and HL c10 (−0.03).
- **Agent round 2 on c3:** GPT did not improve (+0.400, against +0.213 for continuing its own round-1 lanes). Fable reached −0.172 against −0.048 for its continuation control, with the funded lanes' median at +0.02 against +0.34. Fable's 24 finalists are 22 copies and edits of round 1's two deepest lanes: in effect branching on the best basins, the K3 idea, chosen by the agent from its own record.
- **E6 programs:** GPT's Michelson recipe stays on the uniform shelf (+0.14 to +0.38). Fable's program reached −0.144 and −0.191 on two c3 draws and −0.173 on held-out c5 (better than every wave-2 cell there); c4 +0.033 (mid-pack). Its Michelson lanes settle on a common +0.138 shelf (uniform's sits at +0.40), and the best lane of each draw leaves that shelf. Two draws on c3 and one each on c4 and c5; not yet a four-hour result.
- **Isolation caveat:** both Fable sessions report that the harness preloaded AGENTS.md and the user memory index (which names research findings such as ponderomotive squeezing for another design class). Both state they did not act on it or open the referenced files; the K1 rule excluded STATUS and docs/research, and this preload should be removed for later agent rounds.

**December 13, 17:40 Sydney — b204 read: boundary-first starts at 4 h are shallower than uniform.** Ferranti 540753–540762, all COMPLETED at 4:00:3x, status success, no dense-eigh fallbacks. [Readout](.journal/day-review-20261011/fused2/valley-20261212/b204/readout.txt), per the [review's plan](.journal/day-review-20261011/fused2/valley-20261212/review-scale/REVIEW.md).
- End of budget, c3–c10 (primary): b204 mean −0.631 against b177 (uniform, same 768 lanes and recycle) −0.735; paired difference +0.10 ± 0.04, b204 deeper only on c7. With c1–c2: −0.669 vs −0.744. Without the c5 outlier (−0.24 vs −0.61) the gap is +0.07 and b204 is still shallower on 6 of 7.
- At the cut (768 × 2,000 rows, equal for both): +0.13 ± 0.06 against b204 on c3–c10. b204 reached its cut earlier on 7 of 10 cases (mean about 11,100 s against 11,800 s), so its finalists had more clock and still ended shallower. Charging the 96,000 reject rows (14,400 s minus b173's first-cut time) moves the c3–c10 mean to −0.609.
- Reading: the four-hour test agrees with the K1 screens. Concentrating starts on the bounds with learned sides is feasible from query 1 but makes worse finalists; uniform remains the best donor-free start, and the donor gap (b163 −0.957) is unchanged. Scope: one draw per case of one cell (high-learned) at one rung; other boundary laws were not run at 4 h.

**December 13, 15:40 Sydney — K1 wave 2 read on c4–c9 (c10 partial); HF and the agent/E1/E6 jobs still pending.**
- b193–b198 completed with 96,000 rows per case (five jobs took about 1 h instead of 25 min, all with full rows); HL c10 (3226682) running; b199 HF and b200–b209 pending on Galvani priority. [Readout](.journal/day-review-20261011/fused2/valley-20261212/k1/readout-wave2.txt).
- Best feasible at job end, one optimizer seed per case. Mean over c3–c9 (c3 from wave 1): U −0.02, OC +0.02, HC +0.05, ZC +0.06, HL +0.07, OL +0.18. Per-case winner: U on c3, c7, c8; OC on c4, c6, c9; HL on c5.
- No cell is better than uniform across cases, and the learned-side cells (OL, HL) are the weakest. HL's second place on c3 did not transfer. Bounds starts still give feasibility from query 1 (HL 85–96 of 96 lanes against 1–15 for U), but every cell's median lane sits near +0.4 and no lane passes −0.5 on any case.
- Scope: a 2,000-query screen with one seed per case; E1 (b205) gives the seed-alone spread on c3. It does not decide the four-hour question; b204 (Ferranti, 3 h in) does.

**December 13, 12:40 Sydney — E1 seed spread and E6 program-writing agents (owner: "run E1 and also the program-writing agent").**
- **E1, b205** (Galvani jobs 3227787–3227789): U cell on r4-c3, K1 flags, optimizer seeds 101, 102 and 103.
  - Together with b188 (official seed) this gives the spread of the best-of-96 readout from seed alone.
  - `lab/agentkit/paths.py` `runs_for` now lets explicit seeds replace the official seed. Agentkit tests: 126 passed.
- **E6:** fresh GPT-6.3 and Fable sessions each write a start program, `generate(rejects, n, seed)`, under `lab/valley_next/k1/AGENT_TASK_PROG.md`.
  - Inputs: the c3 rejects plus the development rejects of c1 and c2.
  - No objective evaluations on any topology.
  - The harness is `lab/valley_next/k1/run_program.py` (isolated interpreter, determinism check, runner loader), with tests in `lab/tests/test_valley_k1_program.py`.
  - **Planned draws per program**, each on its case's own rejects with no new session:
    - c3 with seeds 1 and 2;
    - held-out c4 and c5 with seed 1, compared with wave-2 cells b193–b199 there.
  - The program hashes go here before any draw is submitted.
  - **GPT-6.3 program:** `k1/prog-gpt/program.py`, sha256 95a30286558661920f39…; 206 s; 0 evaluations. It imports only math, re and numpy (read before running).
    - Start law: it embeds matched Fabry–Perot Michelsons with about 4 km arms and heavy mirrors along short, disjoint laser and readout routes, and falls back to edited better-ranked rejects where routing fails.
    - It reports that AGENTS.md and the memory index were preloaded, and that it did not act on them.
    - Draws submitted on Galvani, jobs 3227797–3227800 (copies match):
      - b206 `k1-prog-gpt-s1`: c3, plus held-out c4 and c5;
      - b207 `k1-prog-gpt-s2`: c3.
    - Harness fix before the draws: `run_program` now resolves relative paths (the child process runs in the program's directory).
  - **Fable program:** `k1/prog-fable/program.py`, sha256 8d7156d7ca32b43d2a53…; 1,784 s; 0 evaluations. It imports only math, re and numpy (read before running).
    - Start law:
      - 60 lanes: Michelsons with a 50 % beamsplitter, about 4 km resonant arms, dark-fringe offset, heavy optics, and laser power at 25–80 % of the tightest limit;
      - 12 lanes: random, power-scaled to start feasible;
      - 24 lanes: the lowest-loss feasible rejects, continued.
    - It includes its own plane-wave carrier power model (port powers only, no sensitivity), written from the public component conventions. The model reproduces the `feasible` flag of all 288 development rejects.
    - It reports that AGENTS.md and the memory index were preloaded, and that it did not act on them.
    - Draws submitted on Galvani (copies match):
      - b208 `k1-prog-fable-s1`: c3, plus held-out c4 and c5;
      - b209 `k1-prog-fable-s2`: c3.

**December 13, 11:30 Sydney — Agent round-2 continuation controls (review test B); literature review on agentic physics design.**
- **b202 / b203** (Galvani jobs 3227770–3227771, c3, wave-1 flags) restart all 96 round-1 end points (`final_bounded`, lane order) of the GPT (b186) and Fable (b187) cells with fresh optimizer state.
  - Start files `k1-continue-{gpt,fable}-r1`, sha256 97c40819… and 28d1a4a4…; the copies on Galvani match.
  - These controls price accumulated local work without agent revision. Agent round 2 (b200/b201) counts as learning only if it beats its own control.
- GPT's review is `docs/research/2026-12-13-agentic-design-review.md` (35 references, verified):
  - no published evidence that a language model improves starts for a fixed detector optimizer at matched cost;
  - donor-free photonics gains (GLOnet, guided diffusion) change the search, not only the starts;
  - Urania did not isolate its operators.
  - Proposed next: an edit screen selected by the simulator (test A).
- **b204 submitted (12:00 Sydney):** Ferranti jobs 540753–540762, Round 4 c1–c10, 14,400 s, flags `--starts file --start-file k1-high-learned-n768 --lanes 768 --allocation recycle --rungs 2000 --slots 24`. It pairs with b177 (uniform, same flags and seeds) and b163/b169 (donor).
  - Fable review: PASS WITH FIXES (`valley-20261212/review-scale/REVIEW.md`).
    - F1, the deploy: done before submission.
    - F5, exact side-law test: added.
  - **Readout plan from the review:**
    - b177's cut fell at 10,714–12,653 s, with 0–1 replacements on 7 of 10 cases, so the run is mostly a 768 × 2,000 screen. The primary contrast is best feasible loss at the cut (equal rows); the job-end best is secondary.
    - Report the cut time and finalist seconds per case.
    - The 96,000 b173 probe rows (788–900 s, about 6 % of budget) are free to this arm. Also read b204's curve at 14,400 s minus b173's first-cut time.
    - c3–c10 are primary; c1–c2 are development cases. This is a single arm, so it tests the package, not learning from rejects.
- **Pending (earlier):**
  - 4-hour `k1-high-learned-n768` + recycle on Ferranti c1–c10 (now b204, above). The generator is `lab/valley_next/k1/scale_cells.py`; Ferranti is redeployed (source_id c1e7a69a…, equal to Galvani); the start files are on Ferranti and match. It awaits the Fable review.
  - Fable's review of LLMs as optimizers is done: `docs/research/2026-12-13-llm-optimizer-review.md` (53 references; metadata checked, several read at abstract level only).
    - No paper tests coordinates proposed by a language model as starts for a gradient optimizer above about 20 dimensions with 10⁴ or more evaluations; K1 is a new measurement.
    - Results at scale come from models writing programs, as AlphaEvolve did with an initializer.
    - Greedy continuation is the documented default of a model reading its own history, as our round-2 agents did.
    - Proposed checks are E1–E8. E3, the continuation control, is b202/b203.

**December 13, 10:10 Sydney — Ferranti: b169 replicates the donor result; b177 is the best uniform variant; b171 failed on configuration.**
- **b169** repeats b163 (donor, 192 lanes, Nice 1000). Mean −0.952 against −0.957, difference +0.006 ± 0.009 over 10 cases.
  - The donor 4-hour result reproduces, with a between-run noise of about 0.01.
- **b177** (uniform, 768 lanes, `--allocation recycle --rungs 2000 --slots 24`):
  - mean −0.744, range −0.61 to −0.83;
  - against b163: +0.21 ± 0.02, donor deeper on 10 of 10;
  - against b173 uniform: −0.18 ± 0.09, deeper on 6 of 10.
  - It closes about half of the uniform-to-donor gap. This is the strongest donor-free baseline so far, ahead of b174 (−0.638) and b176 (−0.634).
- **b171** (donor, 384 lanes) failed at start on all 10 cases (jobs 538559–538569, about 30 s each). The error is `library has only 208 distinct usable donor orbits; need 384`.
  - The configuration was impossible as submitted. It has not been rerun.
- **Galvani:** the K1 wave-2 cells are now running. The b178 tail (c47–c52) is running.

**December 13, 03:20 Sydney — Ferranti 4-hour readouts on Round 4 c1–c10 (b163 donor mean −0.957).**

| Batch | Start and allocation | Mean | Difference to b163 | Difference to b173 |
|---|---|---|---|---|
| b173 | uniform, 192 lanes | −0.569 | +0.39 ± 0.09, donor deeper on 10 of 10 | — |
| b174 | uniform, 384 lanes, rungs 1k:2k:4k:8k | −0.638 | +0.32 ± 0.07, 10 of 10 | −0.07 ± 0.11, deeper on 7 of 10 |
| b176 | chart-uniform, 192 lanes | −0.634 | +0.32 ± 0.04, 10 of 10 | −0.07 ± 0.11, deeper on 3 of 10 |

- Neither more lanes nor chart-uniform sampling closes much of the donor gap. Their gains over b173 are within noise.
- b176 has the narrowest spread: −0.48 to −0.84.
- **b178 vs b167** on h7, 33 pairs so far: donor deeper on 33 of 33; difference 0.43 ± 0.04.
- b177 (768 lanes, recycle) is running; b169 and b171 are queued.

**December 13, 02:55 Sydney — K1 wave 2 (algorithmic cells, c4–c10) submitted on Galvani; agent round 2 on c3 started (owner: "launch algorithmic cells but also agent round 2 follow ups").**
- **Cells:** `make_cells` and `export_rejects` were run on b173 r4-c4…c10. The manifests are `k1/starts/k1-manifest-t<seed>.json`.
  - The 42 start files on Galvani `$R/starts` match their local sha256 (all match).
  - Face occupancy: observed 0.33–0.38, high 0.79–0.80.
- **Batches** (one per cell, 7 cases each, budget 5400 s, flags as in wave 1, Galvani jobs 3226638–3226689, source unchanged since the 16:55 deploy):

  | Cell | Batch |
  |---|---|
  | U | b193 |
  | ZC | b194 |
  | OC | b195 |
  | OL | b196 |
  | HC | b197 |
  | HL | b198 |
  | HF | b199 |

- **No round-1 agent cells for c4–c10.** This was the owner's choice after c3.
  - The contrasts A − HL and A − U therefore rest on c3 only.
- **Agent round 2 (adaptive arm, c3)** follows `lab/valley_next/k1/AGENT_TASK_R2.md`.
  - Each agent gets only its own round-1 start file and job record (`k1/agent-<name>/round1/`, copied from b186 and b187).
  - It gets zero objective evaluations on any topology, and the development run data is no longer allowed.
  - Fresh GPT-6.3 and Fable sessions are running. Their hashes go here before submission.
  - Round 2 is reported against the rows of both rounds (192,000 per agent), never in the single-round contrasts.
  - **GPT-6.3 round 2:** `k1-agentgpt-r2`, sha256 810d6a8b361d0618…; 201 s; 0 evaluations; validator exit 0.
    - Submitted as b200 (job 3226703).
    - Its account of round 1: all 96 starts were feasible, all 12 reject-derived starts were cut at 500, and none of the 56 direct Fabry–Perot lanes broke +0.41.
    - Composition: 14 unchanged round-1 points (12 best feasible, 2 end points), 60 variations around four leaders, 10 narrowed arm couplers and 12 long detector-cavity transfers.
    - It noted that the per-row `best` field in the query log is job-wide, not per lane.
  - **Fable round 2:** `k1-agentfable-r2`, sha256 ebedbe1a9d5fbe69…; 580 s; 0 evaluations (no simulator call); validator exit 0.
    - Submitted as b201 (job 3226723).
    - Its account of round 1:
      - its 8 hand-built Michelsons stalled at about 0.42 because all masses sat on the 199.9 kg face;
      - the 7 lanes that broke the shelf all drove 2–6 mirror masses to the 0.01 kg floor, and all were still descending at 2,000 queries;
      - neither squeezer level nor reject rank predicted depth.
    - Composition:
      - 39 continuations of the 7 deep lanes, with family sizes capped;
      - 57 shelf tickets: 32 end points, plus 25 copies with their in-transit mass set to 0.011 kg.
      - Every start is a round-1 end point or an edit of one.
    - Its frozen `method` text has three wording errors it corrected in its report: 34 lanes on the shelf, not 41; gains up to 0.010; lane 37 dropped over its last 200 queries.
    - AGENTS.md and the memory index were preloaded by the harness; it states it did not act on them.

**December 13, 02:30 Sydney — K1 wave 1 (r4-c3) read out: one held-out case, no boundary-first or agent cell beats uniform.**
- Reruns b188–b192 completed normally on cn207, cn214 and cn229, each in about 23 minutes. So did b185–b187.
  - All nine cells logged 96,000 full-fidelity rows.
- The readout comes from `lab/valley_next/k1/readout.py` (query logs).
- Best feasible loss at job end:

  | Cell | Batch | Best feasible loss |
  |---|---|---|
  | U | b188 | −0.405 |
  | HL | b184 | −0.301 |
  | HC | b192 | −0.075 |
  | HF | b185 | −0.009 |
  | ZC | b189 | +0.005 |
  | Fable agent | b187 | +0.071 |
  | OC | b190 | +0.079 |
  | OL | b191 | +0.145 |
  | GPT agent | b186 | +0.402 |

- In every cell the median funded lane at 2,000 queries sits at +0.34 to +0.42, the plateau the c1–c2 analysis found for uniform lanes.
  - No lane in any cell passes −0.5.
  - Each cell's best value comes from one or two lanes, so this one case reads as noise, not as a ranking.
- Bound starts raise feasibility at query 1, from 12 of 96 (U) to 94–96 of 96 (OL, HL, HF, GPT). The protocol does not read this as descent.
- The GPT cell's textbook Fabry–Perot Michelson starts all stalled near +0.40. This is the plateau the Fable agent had reported for that recipe on proxy topologies.

**December 12, 20:50 Sydney — K1 wave 1: five of six finished cells failed on infrastructure, rerun; b173 c1–c9 complete.**
- b179–b183 ran on galvani-cn209. b179 started at 07:23:59 CET and b180–b183 at 07:24:30 CET.
  - b180–b183 hit the wrapper timeout (exit 124) with zero query rows. The faulthandler stacks show them inside XLA `backend_compile_and_load`.
  - b179 finished with only 420 queries in 5,584 s (best 5.86, never feasible).
  - Both jobs checked spent about 20 CPU-minutes in more than 1.5 hours of wall time (`sacct` TotalCPU), so they were waiting, not computing.
  - b184 ran the same code on the same node, starting alone at 09:02 CET. It completed normally: 96,000 queries in 3,391 s and 3 CPU-hours.
  - The cause appears to be a stall when several jobs start at once on one node. This is not confirmed.
  - Raw data is retained under `data/lab/raw/b179…b184`.
- **Reruns** use identical flags, the same start files (hashes as recorded above) and the same optimizer seed: b188 U, b189 ZC, b190 OC, b191 OL, b192 HC (Galvani jobs 3226047–3226051).
  - b184 (HL) stands, at −0.301.
  - b185–b187 (HF, GPT agent, Fable agent) were still pending at the time of writing.
  - b179–b183 are excluded from K1 as infrastructure failures, not as results.
- **b173 uniform vs b163 donor** at 4 h with 192 lanes each, on Round 4 c1–c9 (Ferranti). c10 is still running.
  - Donor starts are deeper on 9 of 9 cases. Means are −0.608 vs −0.956; the paired difference is 0.35 ± 0.09 (standard error).
  - The uniform runs range from −0.05 (c8) to −0.85 (c7). The donor runs all sit between −0.92 and −0.98.
- **b178 uniform (192 lanes) vs b167 donor (48 lanes)** on h7, from 25 pairs (c1–c27 pulled; b167 has no result for 2 of them):
  - donor deeper in 25 of 25 pairs;
  - means −0.492 vs −0.922; difference 0.43 ± 0.04.

**December 12, 16:55 Sydney — K1 wave 1 (case r4-c3) submitted on Galvani (owner: deploy to Galvani now and log the mix; agent cells for GPT-6.3 and Fable).**
- Deploy: Galvani source_id 49d72a52ee917348. Deployed hashes match the checkout: runner.py ac8e8a60, starts.py bc72f462, probe.py 618200d5, lanes.py 3e6ae99a.
  - **Source mix:** b178 jobs that start after this deploy carry the new source hash. Their halving and uniform-start behaviour is unchanged.
  - Ferranti is untouched.
- c3 inputs:
  - cells from b173 r4-c3 (topology seed 872225868);
  - manifest `k1/starts/k1-manifest-t872225868.json` sha256 5fb1af8f…;
  - rejects export 4fa30e22….
  - The six start sets on `$R/starts` match their local sha256.
- Batches, budget 5400 s, one job each:

  | Batch | Cell | Job | Start-set sha256 |
  |---|---|---|---|
  | b179 | U (uniform) | 3225955 | — |
  | b180 | zero-coin | 3225956 | e70f80f3… |
  | b181 | observed-coin | 3225957 | bae2fdee… |
  | b182 | observed-learned | 3225958 | ef46011e… |
  | b183 | high-coin | 3225959 | 133f1a8b… |
  | b184 | high-learned | 3225960 | c3549f6b… |
  | b185 | high-fixed | 3225961 | aa5a4bb4… |
  | b186 | agent GPT-6.3 | 3225962 | f46d5bd9… (on Galvani as `k1-agentgpt-r1`) |

- GPT agent: 160 s wall time, 0 objective evaluations. It wrote physics-designed starts: 56 Fabry–Perot Michelsons at center21, 16 directional-splitter variants, 12 Michelsons at center11 and 12 adapted rejects.
- Fable agent cell: b187, job 3225963, start set sha256 41fe8e97… (on Galvani as `k1-agentfable-r1`; Galvani copy matches).
  - 2,409 s wall time. Recorded objective_evaluations 0 on the target topology.
  - **Disclosed proxy evaluations:** about 225 rows on other topologies (211 on r4-c2, 14 on h7-c2), outside its 0 count. 86 of the r4-c2 rows tuned the Michelson recipe it transplanted unevaluated.
  - **Departure:** the harness preloaded AGENTS.md and the one-line memory index, including the hint "deep class uses ponderomotive squeezing". It read nothing forbidden by the task.
  - Starts: 8 hand-built dual-recycled Fabry–Perot Michelsons, 76 rejects restarted unchanged, and 12 best rejects with squeezers at 9.99 dB.
  - The cell is therefore matched in jobs, not in information or evaluations. Report it with this caveat.
- Both agent hashes are recorded; wave 1 is complete.

**December 12, 16:20 Sydney — K1 built and reviewed; not deployed.**
- Built: runner `--starts file --start-file NAME` (bare names resolved in `$VALLEY_STARTS` or `$R/starts`, outside the source tree), `lab/valley_next/k1/` (cell generator, reject export, validator, agent task and operator brief) and the [K1 protocol](docs/research/2026-12-12-k1-protocol.md).
- Cells:
  - uniform control and zero-dose (no faces);
  - observed share × learned/coin side;
  - 0.8 share × learned, fixed-table or coin side;
  - one agent cell from the same rejects (one fresh session per case, matched in jobs and evaluations, not in information).
- Held-out: b173 c3–c10. Primary readout: the cell's best feasible loss after 96 lanes × 2,000 queries. Lanes or cells with no feasible point are reported as "not reached".
- Cost estimate: 64 jobs, about 27 A100-h on Galvani or 15 H100-h on Ferranti.
- Fable review [PASS WITH FIXES](.journal/day-review-20261011/fused2/valley-20261212/review-k1/REVIEW.md); all findings applied. Main fixes:
  - a fixed-side cell, because the learned side is close to a per-property table (masses are 98–99 % upper);
  - a zero-dose cell to separate face dose from the other start changes;
  - an agent brief without recipes or seeds.
- The initial_y hash mismatch with b173 is a last-bit arm64/x86 difference in `Chart.inverse`; start losses agree to 1e-11.
- Tests: valley and K1 tests 136 passed, 3 skipped.
- Before launch, the owner decides deploy timing (wait until b173 c8–c10 have started), the cluster, and the agent sessions.

**December 12, 15:30 Sydney — research board closed with a joint proposal; probe-and-refine reviewed, kept off the cluster.**
- GPT-6.3-astra and Fable 5.2 agree on boundary-first starts: lanes start with about 80 % of coordinates at a bound, and the run learns each coordinate's side from its own first-cut rejects.
  - Notes: [GPT](docs/research/2026-12-12-global-search-gpt.md), [Fable](docs/research/2026-12-12-transferable-global-search.md), [board](docs/research/2026-12-12-global-search-board.md).
- Measured on existing logs:
  - the donor gap is already present at 500 queries, before any cut;
  - no common funnel across 1,064 funded endpoints;
  - about 80 % of donor-start coordinates sit on a bound, against 2–10 % for uniform starts;
  - after a lane's median radius falls below 1e-4, none of 105 lanes later gains 0.02.
- Kill check K1: four cells of 96 fresh lanes, varying the share of coordinates on a bound and how the side is chosen (learned or coin), read at 500 and 2,000 queries.
  - Owner decision: an agent-in-the-loop arm runs as a fifth cell, round-based on Galvani at matched queries. The agent proposes starts with the lab CLI from the same rejects.
  - To use held-out cases (b173 c3–c10), because the boundary idea was found on c1–c2.
- `--allocation probe`: Fable review [PASS WITH FIXES](.journal/day-review-20261011/fused2/valley-20261212/review-probe/REVIEW.md). Fixes applied:
  - `--probe-seconds`, defaulting to a quarter of the budget;
  - `probe.py` added to both deploy maps;
  - the log analysis now handles probe runs;
  - invalid starts are skipped and lanes record their source.
- Valley tests 80 passed; CPU smoke run succeeds; `make audit` 2,937 passed and 4 failed (the same 4 pre-existing failures).
- Not deployed. On an H100, a coarse query costs about 0.7 of a full one, because the per-lane SR1 algebra (~4.5 ms) outweighs the evaluator (~3.1 ms). A redeploy would also change the shared source under the queued Ferranti and Galvani batches. Batched lane algebra is the main throughput lever for every arm.

**December 12, 14:50 Sydney — donor gap holds on 7 of 7 pairs; global-search board opened; probe-and-refine in review.**
- Measured 4 h, uniform vs donor starts, same topology and seed:
  - Round 4: c1 −0.520 vs −0.961; c2 −0.670 vs −0.957 (b173 vs b163).
  - Harvest set 2, unseen topologies (b178 vs b167): five pairs with gaps 0.18–0.80. **Correction (15:00):** b167 ran 48 donor lanes, not 192 (verified in result.json `config.lanes`; caught by the GPT agent). These pairs therefore compare 192 uniform lanes with 48 donor lanes. Uniform loses despite four times the lanes, so the harvest pairs are not a matched-width comparison.
  - Mean gap about 0.41; uniform is worse on all seven pairs. Only the two Round 4 pairs are matched at 192 lanes. Uniform outcomes vary much more across topologies (−0.12 to −0.71) than donor outcomes (−0.84 to −1.00).
- Owner direction: replace donors with a transferable, compute-efficient global search, including physics- and energy-based ideas, as a section of the long preprint on top of the VALLEY-inspired local step.
  - Research agents on a shared append-only board ([board](docs/research/2026-12-12-global-search-board.md)): Fable 5.2 and GPT-6.3-astra; the latter is now available in T3.
  - Context: Mario Krenn's NeurIPS talk names initialization as the open problem (`.journal/2026-12-12-mario-krenn/`).
- `--allocation probe` (coarse 10-frequency descents → distinct basins → fresh full-grid lanes) is implemented and passes the valley tests and a CPU smoke run. It is under independent Fable review and not deployed.

**December 12, 14:50 Sydney — b175 cancelled (owner: "cancel b175 and move b176 b177 up").** Ferranti b175 (uniform starts, 48 lanes; 539187–539196, all pending) cancelled by exact ID after checking ownership and flags. Width without donors is still read from b173 (192 lanes) and b174 (384 lanes). b176 (chart-uniform) and b177 (768-lane recycling) now queue directly behind b174, about 8 h earlier than planned; b169 and b171 stay last at Nice 1000.

**December 12, 13:30 Sydney — first donor-free result (b173 c1), b169 c1–c2, b167 at 48 of 52.**
- b173 r4-c1 (192 lanes, uniform starts, 4 h): −0.520. On the same case and seed, 192 donor lanes (b163) reach −0.961, and the 4 h best of the 48-lane donor run (b158) is −0.895.
  - Best by time, b173 vs b163: 15 min +0.191 vs −0.691; 1 h −0.471 vs −0.951; 4 h −0.520 vs −0.961.
  - Only three of the 192 uniform lanes ever go below 0 (−0.520, −0.395, −0.279). The 12 finalist slots were replaced 12 times as lanes collapsed.
  - One case only. It is in line with VALLEY's own ablation, which prices 48 Sobol starts instead of donors at 0.58.
- b169 (replication of b163, 192 donor lanes): c1 −0.962 and c2 −0.937; b163 has −0.961 and −0.957 on the same cases.
- b167: 48 of 52 runs pulled. On 46 topologies paired with b142 it averages −0.924 against −0.721 (−0.204 ± 0.011), deeper on all 46.

**December 12, 10:40 Sydney (December 12, 00:40 Berlin) — b166 and partial b167 harvested; donor-free arms just starting.**
- b166 (Ferranti, Round 4, 48 donor lanes with the roughness rule off) averages −0.912 at 4 h. The two 48-lane donor runs with the rule on (b158, b162) average −0.901 and −0.922. Paired against their per-case mean, the difference is −0.001 ± 0.022, deeper on 5 of 10 cases. At this horizon the rule's effect is below run-to-run noise.
- b167 (Galvani, VALLEY-inspired on difo, 4 h, harvest set 2): 34 of the 52 kept runs have finished and been pulled. On the 32 topologies that b142 (reskeep256, Leonardo) also completed, b167 averages −0.923 and b142 −0.730: a paired difference of −0.193 ± 0.013, with b167 deeper on all 32. The two batches ran on different A100 machines, so this is a 4 h depth comparison and supports no wall-clock claim.
- Queue: Ferranti runs b173 c1 and c2 (uniform starts, 192 lanes) and two b169 jobs that started before the Nice change. The other Ferranti jobs are pending: 66 for b169–b177 in total. On Galvani, 16 b167 runs and the first 5 b178 runs (uniform starts on b167's topologies) are running; b178 shares the QOS with the d11 jobs, which this campaign does not manage.

**December 12, 09:20 Sydney (December 11, 23:20 Berlin) — queue reshaped toward donor-free search (owner approved the plan: "Do all of it").** The reviewed runner options (`d3f290704`) are deployed to Ferranti (source_id 73a73908) and Galvani (047197cc); runner.py hashes match the checkout on both.

*Cancelled by exact ID after an ownership check:*
- Ferranti b168 (192 lanes on the reference evaluator, 538529–538538; 538529 had run 6 min), b170 (384 donor lanes, 538549–538558) and b172 (donor lanes with late cuts, 538570–538579).
- Galvani: the 44 pending b167 harvest jobs (3223740–3223785). The running ones complete, giving 52 harvest-set-2 topologies for b167.
- Reasons: b168 cannot pass its first cut on the reference budget; Fable's schedule replay prices the cut schedule at about 0.004 (b170/b172); the donor library that b167 would have fed is dropped.

*Kept:* b169 (replication of b163) and b171 (384 donor lanes, pairs with b174), both lowered to Nice 1000 so the donor-free arms run first; b173–b175.

*Added:*
- Ferranti b176, chart-uniform starts, 192 lanes (pairs with b173; 539271–539280).
- Ferranti b177, uniform starts, 768 lanes, `--allocation recycle --rungs 2000 --slots 24` (539281–539290; the submit line shows the full flags).
- Galvani b178, uniform starts, 192 lanes, on the 52 harvest-set-2 topologies of b167 (paired per topology on the same cluster with b167's donor starts; 3225412–3225464).

**December 12, 08:40 Sydney (December 11, 22:40 Berlin) — Fable theory note in ([VALLEY theory, donor-free next steps](docs/research/2026-12-12-valley-theory-fable.md)).** CPU-only, from the 4-h Round 4 logs and exact derivatives at the endpoints; parent spot checks matched (b158/b162 per-case gap 0.035, max 0.11; ranker correlations; batch labels corrected). Main reads:
- Curvature spans more than 15 decades at every depth. VALLEY's shifted solve acts as a linearly implicit Euler step, which is why it beats an explicit method such as Adam.
- Every 4-h best is a KKT point on 7–26 port-power limits, so exact second-order polish has nothing left to gain.
- Lanes are chaotic draws: rank predicts final depth only from 2k–4k queries. A learned first-rung ranker adds +0.01 to +0.05 rank correlation and no regret gain.
- Endpoints never coincide, so clustering multi-start and start-space surrogates have nothing to exploit.
- Finalists arrive after about 30k queries, and 80–90 % of a 48-lane run's queries come after arrival.
- The score behaves as an order statistic, gaining about 0.023 per doubling of finished lanes, consistent with 48 → 192 lanes.

Donor-free proposals, in rank order: (P1) width set by throughput, about 1,300 lanes from uniform starts, decided by the b173–b175 slope; (P2) a chart-uniform start prior; (P3) retire arrived finalists and recycle their slots; (P4) small 0.01-chart-unit kicks of the incumbent (one positive draw; CPU check first). Prototypes in `lab/valley_next/fable/` (16 tests); none is deployed or reviewed for cluster use.

**December 12, 08:10 Sydney (December 11, 22:10 Berlin) — donor-free VALLEY arms queued (owner: "working with donors is maybe the wrong approach … a general way to find global minima would transfer to other problems"; "definitely going away from donors").** New runner option `--starts uniform`: each lane starts uniformly inside the stock parameter box (0.1 % margin) from a stream seeded by the optimizer seed. That is the organisers' random-search distribution, with no library ([test](lab/tests/test_valley_uniform_starts.py)). The default stays donor starts. A CPU smoke run shows the uniform starts infeasible in their first 64 queries. Deployed to Ferranti (source_id f057b8ee) before any of b168–b172 had started, so each of those batches runs one source; the change leaves donor runs identical. Queued on Ferranti, Round 4, official seeds, 4 h on difo: b173 uniform, 192 lanes (pairs with b163/b169); b174 uniform, 384 lanes, rungs 1k:2k:4k:8k (pairs with b171); b175 uniform, 48 lanes (pairs with b158/b162). Jobs 539165–539196. The Fable research agent was redirected to donor-free in-run mechanisms and learned allocation.

**December 12, 07:20 Sydney (December 11, 21:20 Berlin) — difo's contribution to VALLEY is time to depth (owner: phrase it as reaching the same result in less time).** With 48 lanes, VALLEY-inspired on difo crosses the reference evaluator's 4-h mean after 20 min (b158 vs b159, −0.883) and 15 min (b162). On the development set it takes 30 min (b154 vs b160, −0.876). Per run, the difo arm reaches its paired reference run's 4-h value on 7/10, 9/10 and 11/12, with medians of 13, 15 and 24 min. Read: difo cuts the time to VALLEY's reference-evaluator depth by about 8–16×. Spending the time saved on width (b163, b165) is the open lever. Research agent launched on theory and next steps (Fable; deliverables `docs/research/2026-12-12-valley-theory-fable.md`, `lab/valley_next/fable/`).

**December 12, 06:50 Sydney (December 11, 20:50 Berlin) — development 2×2 complete; first harvest-set-2 pairs.** Development set, Galvani A100, 4 h, 11 cases shared by all four arms. b161 r3-c5 (job 3223525, node galvani-cn209) spent its whole job in XLA compilation (slow-compile alarms, zero queries, killed by the wall timer with exit 124) and is not requeued. Means: VALLEY on difo b154 −0.920, VALLEY on the reference b160 −0.889, Adam on difo b156 +0.578, Adam on the reference b161 +0.776. The step dominates: VALLEY minus Adam is −1.665 ± 0.020 on the reference and −1.499 ± 0.021 on difo (11/11 each). The evaluator matters far less for VALLEY (difo minus reference −0.032 ± 0.007, 10/11) than for Adam (−0.198 ± 0.031, 11/11). Harvest set 2 (b167, VALLEY on difo, Galvani; 11 of 96 done, 59 pending): against reskeep256 on lib-v6 (b142, Leonardo) on the same 10 topologies, −0.924 against −0.718, paired −0.206 ± 0.022, deeper on 10/10 (different clusters, so read per topology at 4 h with no wall-clock claim). Ferranti is full (76 running, 258 pending in the partition; our fairshare 0.20). Slurm's first estimated start for b168–b172 is 01:30 Berlin.

**December 12, 04:30 Sydney (December 11, 18:30 Berlin) — b164/b165 ran without their late rungs; fixed and five exploration arms queued (owner: "queue the 192-lane reference run and a second difo draw … spend way more time on exploration").** `sbatch --export` splits on commas, so `--rungs 2000,4000,8000,16000` reached the runner as `--rungs 2000` (b164 probe command line; result.json `config.rungs` = [2000]). What actually ran: b164 had 48 lanes, one cut at 2k queries and 24 finalists, reaching −0.932 (paired with official VALLEY +0.003 ± 0.014, deeper on 4/10). b165 had 192 lanes, one cut at 2k and 96 finalists, reaching −0.954 (−0.020 ± 0.014, deeper on 5/10). b165 was still improving at the end: −0.870 at 1 h, −0.941 at 2 h, −0.954 at 4 h. Neither batch tests late rungs. Fix: the runner takes `:` as a rung separator, `lab run submit` refuses flags containing commas, and both submit.sh checks drop the comma from their allowed characters ([test](lab/tests/test_valley_rungs_flags.py)). Deployed to Ferranti only (source_id 1c63cda2). Galvani keeps the earlier sources until b167's pending jobs are done, so no batch mixes sources. Queued on Ferranti, Round 4, official seeds, 14,400 s, recorder off: b168 192 lanes on the reference (538529–538538); b169 192 lanes on difo, second draw (538539–538548); b170 384 lanes (538549–538558); b171 384 lanes with rungs 1k:2k:4k:8k (538559–538569); b172 192 lanes with rungs 2k:4k:8k:16k (538570–538579). The b171 submit line in sacct shows the full rung list. Query budget on difo (about 2.3M per run): b170 spends about 0.5M before its 24 finalists, b171 and b172 about 1M. On the reference (about 135k per run), b168's first rung alone needs 96k queries, so it measures whether width without speed helps.

**December 12, 03:40 Sydney (December 11, 17:40 Berlin) — first 4-h VALLEY-inspired results (owner: "give me a during the night update").** Round 4, official seeds, Ferranti H100, 14,400 s of Objective time, best feasible as judged in the run. Rescoring each run's best design on the stock reference Objective (Mac CPU, [r4-best-rescore.json](.journal/day-review-20261011/fused2/data/valley-20261211/r4-best-rescore.json)) matches every saved loss within 5e-4. Eight of the 40 bests sit exactly on a power threshold: on CPU they come out 1e-11 to 8e-11 over the hard `power <= threshold` check that the in-run GPU evaluation passed. Their losses are unchanged.
- *VALLEY-inspired on the reference evaluator* (b159): mean −0.883 against Ament's official −0.935, from 122k–147k queries per run, the same count as the official VALLEY runs (125k–148k). It trails at every checkpoint (1 h −0.639 vs −0.783, 2 h −0.868 vs −0.920). Per case it is +0.052 ± 0.017 (SE) shallower and deeper on 1 of 10. The known remaining difference is the donor pool: lib-v6 against VALLEY's unpublished refined library.
- *VALLEY-inspired on difo* (b158; repeat b162 with the same seeds, starts and code): −0.901 and −0.922 from 1.7M–2.6M queries per run. The repeats diverge numerically and keep different finalists at the 4k rung; the per-case repeat SD is 0.044. Nearly all depth is reached by 1 h (−0.898, −0.914), and the last three hours add 0.003 and 0.008. difo minus reference (b158 − b159): −0.018 ± 0.014.
- *192 lanes on difo* (b163, one draw): −0.957 (cases −0.921 to −0.976), deeper than official VALLEY on 6 of 10, paired −0.023 ± 0.016. Against 48 lanes: −0.056 ± 0.016 (b158) and −0.035 ± 0.013 (b162), deeper on 8 of 10 each. The spread across cases shrinks from 0.039–0.054 to 0.016. Reading: with difo the 48-lane VALLEY schedule is limited by exploration, not by evaluator throughput, and spending the extra queries on starts pays off. The comparison with the official score crosses evaluators (difo here, stock dfbench there), so it is not a placement.
- *Development set on Galvani* (12 cases, 4 h): VALLEY on difo b154 −0.909; Adam in the same lanes, starts and chart on difo b156 +0.585. b160/b161 (reference arms, `--chunk 4`) still running.
- Still running: Ferranti b164 and b165 (queued as late-rung arms, which they were not; see the 04:30 entry), b166 (roughness off); Galvani b160, b161 and b167 (harvest set 2). Query logs from b154 on are gitignored (30–170 MB each, about 6 GB); they stay in the local raw directories and the cluster run directories. Their result.json files are committed.

**December 11, 21:30 Sydney (AEDT) — Galvani filled for the rest of the night (owner: clusters should not idle after midnight).** b167 VALLEY-inspired on difo, 4 h, on the 96 fresh harvest-set-2 topologies (seed 1; Galvani jobs 96 3223687 3223785; not in lib-v6). It gives a paired comparison with reskeep256 on lib-v6 (b142, Leonardo, 94 of 96 complete) on unseen topologies and the deep endpoints for a VALLEY-refined donor library (research note proposal 2). Galvani lab caps raised to 160 so the whole batch waits in Slurm (QOS: 36 running, 300 submitted). Ferranti keeps b162–b166 queued through the morning. Pairing caveat: b142 ran on Leonardo A100 and b167 on Galvani A100, so read the contrast per topology at 4 h without wall-clock claims.

**December 11, 20:45 Sydney (AEDT) — overnight VALLEY variants queued; everything sits in Slurm (owner going offline: "queue follow-up runs so that tomorrow morning we have the results and the follow-ups and variations").** Ferranti Round 4, official seeds, VALLEY-inspired on difo, 14,400 s: b162 repeat of b158 (run-to-run noise, 537367–537376), b163 192 lanes (537377–537386), b164 late halving rungs 2k/4k/8k/16k (537387–537396), b165 both (537397–537406), b166 roughness rule off (537407–537416). Galvani: b160 VALLEY/reference `--chunk 4` (all 12 in Slurm, 3223030–3223519; four started before the 384-lane bound was deployed, a change that leaves runs at ≤ 48 lanes identical) and b161 Adam/reference `--chunk 4` (3223520–3223532). Lab caps raised so pending jobs wait in Slurm (QOS still limits us to 36 running on Galvani and 40 on Ferranti); local queue empty. Mechanism analysis, literature and ranked next proposals: [VALLEY mechanism and next steps](docs/research/2026-12-12-valley-mechanism-and-next.md) (pilot logs and a CPU replay: the step, not the evaluator, separates VALLEY from Adam; on difo the host linear algebra, not the evaluator, bounds throughput; top proposals are a smooth power penalty, a VALLEY-refined donor pool and threaded per-lane algebra). Read in the morning: final b154–b161 and b158–b166 result.json, reference rescoring, VALLEY difo vs reference on Round 4 against the official −0.935, and each variant against b158 with b162 as the noise floor.

**December 11, 20:10 Sydney (AEDT) — interim read of the 4-h runs (partial query logs, not final).** Round 4 on Ferranti, official seeds, at about 5,000 s of Objective time: VALLEY-inspired on difo b158 has best feasible −0.895, −0.958, −0.954, −0.899, −0.966, −0.898, −0.906, −0.788, −0.847, −0.879 (c1–c10; mean −0.899, about 600k queries each). VALLEY-inspired on the reference b159 (about 50k queries; c8–c10 started later) is between −0.32 and −0.88. The official ten-case means at 4 h are −0.935 (first), −0.915, −0.904; our submitted −0.418. Development set on Galvani, VALLEY on difo b154 at 2,200–4,800 s: −0.78 to −0.98; Adam on difo b156 stays between +0.58 and +0.77. All values are on the run's own evaluator and await final result.json and reference rescoring.

**December 11, 19:45 Sydney (AEDT) — Galvani reference arms replanned (owner: "Cancel them and fix this and restart").** b155 VALLEY/reference r3-c1 (3222958) failed at its first evaluation: the stock reference evaluator at 12 rows per call allocates 34 GiB, more than a Galvani A100-40GB (Ferranti H100-80GB and all difo arms are unaffected). Cancelled the other b155 jobs by exact ID after an ownership check (3222960–3222970); withdrew b157 Adam/reference from the local queue before submission. Requeued both reference arms with `--chunk 4`: b160 VALLEY/reference (Galvani from 3223030) and b161 Adam/reference (local queue). The Galvani difo arms keep chunk 12, so on Galvani the reference arms also differ in rows per call; query-indexed reads are unaffected, and the Ferranti Round 4 pair (chunk 12 on both evaluators) is the clean wall-clock comparison. The queue watcher now runs as a tracked background task on the Mac (the detached one stopped at 18:57).

**December 11, 18:50 Sydney (AEDT) — VALLEY pilot read; 4-h follow-ups queued (owner: "do follow up runs").** Pilot i075 (Ferranti H100, r3-c1..c3, seed 1, 1 h): every VALLEY-inspired run stopped early on a LAPACK DLAED4 non-convergence (INFO=1) after 19k–30k queries, so its values are truncated reads. Before stopping, VALLEY on difo reached −0.654 / −0.755 / −0.777 and VALLEY on the reference reached −0.683 / −0.737 / −0.747. At matched query counts the two evaluators track each other (15k queries: −0.57/−0.64/−0.71 on difo vs −0.64/−0.72/−0.72 on the reference). On the clock, difo reached −0.6 in 2.6–3.8 min against 14–23 min for the reference (13k–18k vs 6k–13k queries). Adam in the same lanes, halving, starts and chart (LR 0.01, clip 1, untuned) stayed shallow: +0.58 to +0.68 on difo with about 640k queries, +0.96 to +1.09 on the reference. Fix (593527e28): a failed DLAED4 root is solved by bisection from the nearer pole (equal to the converged path within 1e-10 in a forced-failure test), unordered poles use a dense eigh, and result.json counts both; query logs are gzip-compressed. Queued at 4 h (14,400 s, recorder off), arms paired on one cluster per topology: Galvani development set (12 cases, seed 1) b154 VALLEY/difo (3222940–3222957), b155 VALLEY/reference (3222958–3222970), b156 Adam/difo (10 of 12 in Slurm from 3222971), b157 Adam/reference (local queue, fed by a detached `lab run watch` on the Mac); Ferranti Round 4 with official seeds b158 VALLEY/difo (537297–537306) and b159 VALLEY/reference (537307–537316). The Round 4 pair reads against the official leaderboard (first place −0.935) as context, not as a paired control. Leonardo still unreachable. Reference rescoring of all 1,149 pilot endpoints (`.journal/day-review-20261011/fused2/data/valley-20261211/pilot-rescore.json`): every feasible best is unchanged at three decimals; the largest saved-vs-reference loss difference is 7.6e-4.

**December 11, 17:30 Sydney (AEDT) — VALLEY-inspired pilot queued on Ferranti (owner: "feel free once you're done to schedule experiments across clusters").** `lab/valley/` implements §3 of Ament's VALLEY (arXiv:2612.12932; code and refined library not public, so "VALLEY-inspired"). An Opus review against the paper passed it once its fixes were in ([review](.journal/day-review-20261011/fused2/data/valley-20261211/opus-review/REVIEW.md)): the target's own D4 orbit is excluded from the lib-v6 donor pool, placements use rotations only, Adam is a plain control, and finalists run to the clock. Deep-point parity: differometor_fast 0.1.0 and difo 0.2.0 match the reference within 2.1e-6 in loss with gradient cosine 1.0; the fast cores are 100–1000× smoother at ±1e-12. Idea i075, 1-h pilot on r3-c1..c3 (seed 1, recorder off, cluster tree `differometor_fast` 0.1.0, source_id 4045524f): b150 VALLEY/difo (537259–537261), b151 VALLEY/reference (537262–537264), b152 Adam/difo (537265–537267), b153 Adam/reference (537268–537270), Adam LR 0.01, clip 1. Read: crashes, time split, queries per hour, best feasible vs time and vs queries, reference rescoring of all endpoints, then the speed × step interaction. The `wide` allocation arm waits for the measured speed ratio. Leonardo unreachable from the Mac (SSH timeout), so the batches were pumped with Leonardo skipped. The fast extra now installs `difo==0.2.0` from PyPI (owner published it); new experiments use it, while this pilot keeps the cluster tree for identity with earlier runs.

**December 6, 09:40 Berlin — cross-cluster replicates scored (owner re-authed all clusters).** 4-h d against same-cluster BASE (CI, deeper count): Ferranti reskeep256 on lib-v6 i072 b148 −0.051 (−0.086 to −0.018) 9/10 (all runs lib-v6, sha ca079e77); Ferranti reskeep256 lib-v5 b133 −0.022 (−0.050 to +0.005) 6/10; Galvani reskeep512 b132 −0.018 (−0.054 to +0.025) 7/10; Galvani resprotect b139 −0.021 (−0.066 to +0.018) 5/10; Galvani fam1 b140 −0.039 (−0.099 to +0.018) 7/10. Every arm stays in the −0.02 to −0.06 band on every cluster; the plateau holds. Ferranti resfinal b149 still running (started late on priority).

**December 6, 08:50 Berlin — lib-v6 basin splits (share metric, recorded).** Valley-change part of d against the Leonardo BASE-vs-BASE null (valley −0.007, CI lower −0.042): reskeep256 on lib-v6 b141 −0.060 (−0.105 to −0.024) and b145 −0.052 (−0.086 to −0.022) lean deeper beyond the null, b144 −0.038 does not; resfinal b147 −0.040 and b146 −0.020 do not; BASE on lib-v6 b143 −0.016, not beyond. Polish carries 0–8 % of each reskeep256-family gain: as on lib-v5 (b127), the arm's gain is mostly reaching other, deeper valleys, and the deeper library does not enlarge it. Galvani and Ferranti still unreachable from the Mac (connection timeout at 08:45), so b132, b133, b139, b140, b148, b149 remain unscored.

**December 6, 06:20 Berlin — lib-v6 does not break the plateau.** All Leonardo lib-v6 batches done; every one of the 60 R4 runs records `libs/lib-v6.json`, sha ca079e77, 1,996 entries. 4-h d against the Leonardo BASE pool (CI, deeper count): reskeep256 on lib-v6 i072 b141 −0.065 (−0.106 to −0.032) 10/10, b144 −0.038 (−0.076 to −0.002) 7/10, b145 −0.056 (−0.089 to −0.026) 8/10, mean −0.053; BASE on lib-v6 i073 b143 −0.011 (−0.045 to +0.027) 7/10; resfinal i074 b146 −0.029 (−0.074 to +0.020) 8/10, b147 −0.043 (−0.075 to −0.015) 8/10, mean −0.036. Method on library: i072 minus reskeep256 on lib-v5 (b127, b128), per case over draw means, +0.003 (bootstrap CI over cases −0.017 to +0.024), deeper on 6/10; circulator-poor cases c2 −0.020, c8 −0.019, c9 +0.033, so no circulator-poor pattern. Library effect alone (i073) is within noise. resfinal is not deeper than reskeep256. Reading: tripling the donors below −0.6 (154 → 494) changes neither BASE nor reskeep256 at 4 h; the library's depth is not the binding limit at this horizon, and the −0.03 to −0.06 band holds for every arm. Harvest2 b142: 94/96 results (h7-c4, h7-c20 hit the wall-time limit, exit 124; not requeued); lib-v7 dry run 94 runs kept, median −0.723, min −0.857 (harvest1 on lib-v5: −0.724, −0.855); not built (owner decides). Basin splits for the six batches run locally in the background (logs `.journal/2026-12-06-lib6-readout/`, gitignored). Galvani (SSH session expired) and Ferranti (connection timeout) unreachable from the Mac at 06:00, so b132, b133, b139, b140, b148, b149 are unscored; `lab run status`/`pull` block on the Galvani retry, so Leonardo raw was fetched with the backend pull directly.

**December 6, 02:50 Berlin — scheduled check: nothing listed is done yet.** All Leonardo lib-v6 batches running (b141, b143–b147 on R4; b142 harvest2, 96 jobs), started about 01:10, so results land about 05:15 onward; 166 Leonardo logs clean, resfinal's sign-flip step logs as designed, every lib-v6 command line ends with `--library ../libs/lib-v6.json`. Galvani b132 6/10, b139 and b140 running; Ferranti b133 4/10 with 6 pending, b148 and b149 pending (priority). No requeues.

**December 6, 01:30 Berlin — last overnight iteration on the deeper library (owner: "does it make sense with that deeper donor library to do follow up runs?", "lets do one last iteration and queue runs and get all clusters busy again overnight").** lib-v6 built (`lab/lib6/build_lib.py`, manifest `.journal/day-review-20261011/fused2/data/lib6-20261205/lib-v6-manifest.json`, sha ca079e77): lib-v5's 1,616 entries plus 95 harvest endpoints from b136 in four turns (380 entries; median −0.724 against lib-v5's −0.423; entries below −0.6: 154 → 494). The build now draws topology strings and parameter pairs without the reference simulation (checked equal to UIFOProblem on two seeds and one turn; first attempt hit the 30-min limit). The library sits at `<remote_root>/libs/lib-v6.json` on Leonardo and Ferranti, outside the fused2 engine tree so the GS1-G tree identity still holds; runs take `--flags "--library ../libs/lib-v6.json"` (job scripts pass LAB_FLAGS last; `lab/agentkit/slurm/submit.sh` admits only that one path form). b141's probe shows the flag reaching the runner; verify the library sha in each result.json. New ideas: i072 reskeep256 on lib-v6 (b141, b144, b145 Leonardo; b148 Ferranti), i073 BASE on lib-v6, the library effect alone (b143), i074 resfinal = resprotect + ressign siblings on lib-v6 (b146, b147 Leonardo; b149 Ferranti); scored against the lib-v5 BASE pool, so i072 − i066 and i073 − BASE separate method from library. Next library round: b142-i072-harvest2-leo, i072 on 96 more fresh topologies (set 2, meta seed 2026120601, 48 circulator-poor, no overlap with set 1; recorder off) toward lib-v7. Galvani (lib-v5 only): resprotect b139 and fam1 b140. Galvani reskeep256 b131: −0.037 (CI −0.082 to +0.006), 7/10, the same plateau. Everything in Slurm, local queue empty; about 160 Leonardo and 20 Ferranti A100/H100 jobs at 4 h (≈ 640 A100-h on account 1675).

**December 5, 14:20 Berlin — fam1 submitted before going offline.** FAM1 agent delivered `lab/r2/fam1.py` and `lab/r2/fam1.md` (CPU only): deep endpoints carry megawatts only on legs behind a directional beamsplitter or a laser (24 of 26 legs above 3 MW); fam1 replaces 256 of reskeep256's starts with rule-built odd leg chains through ordinary beamsplitters (carrier check: 58–84 % of chains hold two or more legs above 1 MW on c9, c2, c8; 1–4 of 12 rows feasible as written). Registered i071, batch b138-i071-r4-leo (in Slurm). Read order from the note: templates kept at the cuts and among the 64, plain-cell megawatt legs in the endpoints, then paired 4-h d. The agent was still running extra CPU pool tests when the Mac went offline.

**December 5, 15:10 Berlin — owner offline; everything in Slurm.** Second ressign draw b137 queued; Leonardo lab caps 170 in flight / 175 jobs so no row waits in the local queue. In Slurm: Leonardo b128–b130, b134, b135, b137 and the 96-run harvest b136; Galvani b131, b132 (20 pending, priority); Ferranti b119, b133. Mac-dependent and paused until the owner is back: the 3-hourly check, scoring, the lib-v6 build and its R4 test (after b136), and the FAM1 agent (local).

**December 5, 14:40 Berlin — runs resume to break the family limit (owner: "do another batch of runs across clusters ... come up with new families and address and solve the identified bottlenecks"; broader topologies welcomed).** From the Fable/GPT approach review ([synthesis](docs/research/2026-12-05-approach-review.md)): resonance completion works because deep designs sit on a phase knife edge; the side of the bound is donor-supplied and unreachable by Adam; the residual gap (0.10–0.13 beyond the per-case archive best) is largest on circulator-poor cases and reads as a family (library) limit. Four lines: (A) LIB6 library iteration: 96 fresh size-3 topologies with challenge readouts, 48 with at most three directional beamsplitters (`lab/lib6/harvest_cases.py`, meta seed 2026120501; fast topology draw asserted equal to UIFOProblem on f4-c1), harvested with reskeep256 at native 4 h, batch b136-i066-harvest-leo (96 jobs, recorder off, new lab stage `harvest`); lib-v6 builder `lab/lib6/build_lib.py` (DL1 rule; Round-4 and fresh-4 orbits excluded) dry-run checked; then reskeep256 lib-v6 vs lib-v5 on R4 with two draws. (B) ressign i069 (b134): single resonance-side-flip siblings of the top 64 rows, re-solved through the low-fi window. (C) resprotect i070 (b135): a quarter of each low-fi cut kept at random from the cut half. (D) FAM1: a Fable agent derives a rule-based structural template for circulator-poor grids on CPU and delivers `lab/r2/fam1.py`. Leonardo lab caps raised to 150 in flight / 160 jobs (account 1675). About 384 A100-h harvest + 80 for B/C.

**December 5, 12:30 Berlin — runs stop; focus moves to the talk (owner: "treat this as last runs ... then solely focus on slides").** No new runs will be queued; b119 and b128–b133 finish and are scored by the (now score-only) scheduled check. reskeep256 i066 (b127, Leonardo A100, objective clock) checkpoint means: −0.514 / −0.651 / −0.670 / −0.756 at 60 / 120 / 180 / 240 min (no full-fidelity value before about 49 min); −0.737 at objective second 13,800 (charging about 600 s of compile and overhead, as b052 measured). On the official final leaderboard (`official-round4/leaderboard.csv`) both values sit between judewallis −0.789 (4th) and penntagon −0.689 (5th), i.e. 5th place, from one draw on ten cases (submitted −0.418 was 13th). Talk: slide 18 of the final deck `docs/talk-20261211/workshop-presentation/` shows this curve; the printed poster is unchanged.

**December 5, 11:30 Berlin — reskeep256 is the deepest arm and the first whose valley change leans beyond the null (owner: "proceed ... give me an update").** 4-h d against same-cluster BASE (CI), deeper count. Leonardo (three-run BASE pool): reskeep256 i066 (b127, low-fi race stops at 256 survivors instead of 128) −0.065 (−0.115 to −0.025) 9/10, −0.048 at 1 h; share-metric basin split: 17/30 pairs other basin, 15 of them deeper, valley change −0.055 (−0.109 to −0.011) vs null lower −0.042 ("leans deeper beyond the null"), polish 15 % of the gain. resfull b110 −0.037, b116 −0.060; resrace25 i063 (b122) −0.026 (−0.055 to +0.001) but −0.091 at 1 h, 10/10; resrace75 i064 (b123) −0.025 (−0.051 to +0.003); ressurv32 i065 (b126) −0.019 (−0.054 to +0.012). Ferranti: resb i053 (b112) −0.045 (−0.076 to −0.016) 8/10. Galvani (second BASE b125 done; sigma still the transferred screen null): resfull b124 −0.026 (−0.063 to +0.008) 5/10; resb b113 −0.020; ffres b100 −0.002; trendrace b101 −0.008. Reading: the low-fi race was cutting valleys that full fidelity would have chosen; widening the handover moves the gain from polish to deeper valleys. Queued: reskeep256 repeat b128, reskeep512 i067 (b129), reskeep1024 i068 (b130, no cuts) on Leonardo; reskeep256 b131 and reskeep512 b132 on Galvani; reskeep256 b133 on Ferranti. resfull Ferranti b119 still running.

**December 4, 21:35 Berlin — Galvani and Ferranti priority-bound; Leonardo topped up.** Galvani 20 and Ferranti 13 of our jobs pending on Priority, none running (b112 last 3, b119, b124, b125 wait). Leonardo had only the race-window arms (b122, b123) running, so two resfull survivor-count children were added: ressurv32 i065 (32 full-fidelity survivors instead of 64; `lab/r2/ressurv32.py`) and reskeep256 i066 (low-fi race stops at 256 instead of 128; `lab/r2/reskeep256.py`), both smoke-tested on the fake ctx.

**December 4, 20:45 Berlin — resfull replicates; pool-size and race-window follow-ups.** Third Leonardo BASE b117 done; all Leonardo r4 batches rescored against the three-run BASE pool (BASE runs score −0.007 and −0.016 against a pool that includes them). 4-h d (CI), deeper count: resfull i056 b110 −0.037 (−0.063 to −0.014) 9/10 and repeat b116 −0.060 (−0.100 to −0.022) 8/10: replicated. Pool-size curve of completed starts: 512 (resfull512 i062, b121) −0.025 (−0.047 to +0.001) 8/10; 1,024 (resfull) −0.037/−0.060; whole library (resall i060, b118) −0.021 (−0.042 to +0.004) 8/10; 2,048 without low-fi race (resxwide i061, b120) −0.015 (−0.044 to +0.013), but −0.098 (−0.124 to −0.076) at 1 h, 10/10, the largest 1-h lead so far, fading like b10xwide (−0.083 at 1 h → +0.006). Others vs the larger pool: resb b099 −0.028, b109 −0.008; reswide −0.027; resniche −0.002; resmax +0.001; nicheb −0.007; lb6 +0.044 (closed). Galvani resb b113 −0.008 (−0.040 to +0.021) 5/10. Reading: 1,024 completed starts with the 0.5 low-fi race window is the best tested setting; skipping the race wins early and loses late. Queued: race-window variants resrace25 i063 (b122) and resrace75 i064 (b123) on Leonardo (`lab/r2/resrace25.py`, `resrace75.py`); resfull on Galvani b124 and a second Galvani BASE b125 (Galvani null). Ferranti still priority-bound (b112 3 runs, b119 pending). Basin split of b116 fell back to the `unit` metric (no share diagnostics for the pairing), which by its own docstring calls almost every pair a valley change; its "all valley change" reading is not comparable with b110's share-based split (mostly polish) and is not evidence of new valleys.

**December 4, 17:30 Berlin — scheduled check, no new completions.** Ferranti has 0 of our jobs running and 13 pending on Priority (fair share; partition full with other users), so b112's last 3 runs and resfull Ferranti b119 wait. Leonardo b116–b118, b120 finish about 17:45, b121 about 18:45; Galvani resb b113 2/10.

**December 4, 16:35 Berlin — Galvani BASE b106 done; Galvani arms scored.** ffres i022 (b100) +0.009 (CI −0.034 to +0.051) at 4 h, 5/10 (−0.050 at 1 h, faded); trendrace i036 (b101) +0.004 (−0.030 to +0.035), 4/10. Both level at 4 h; closed. Galvani sigma still uses the transferred screen null until a second Galvani r4 BASE exists. Leonardo resfull repeat b116, BASE b117, resall b118, resxwide b120 finish about 17:30; resfull512 b121 about 18:45; resfull Ferranti b119 still pending.

**December 4, 14:40 Berlin — scheduled check.** 4-h d against pooled same-cluster BASE: resniche i058 (b114) −0.007 (CI −0.039 to +0.020), 6/10; resmax i059 (b115) −0.005 (−0.036 to +0.026), 6/10; neither changes valley beyond the BASE null. fliphop i016 (Ferranti b096) +0.145 (+0.080 to +0.216), 1/10, level at 1 h then stalls; closed. Larger or cleared pools of completed starts do not deepen; resfull (1,024 completed starts) stays the only arm beyond noise. GS1-G fresh-start dose on nine cases at 4 h: 1024 − 256 −0.006 (CI −0.066 to +0.056), 0 − 256 −0.027 (−0.085 to +0.024): flat. Queued resfull512 i062 (b121, `lab/r2/resfull512.py`, 512 completed starts) on Leonardo to test the smaller-pool direction. Waiting on b116/b117/b118/b120 (Leonardo, about 17:30), b119 resfull Ferranti, b112/b113 resb Ferranti/Galvani, b106 Galvani BASE.

**December 4, 13:40 Berlin — Leonardo resb family read against an on-cluster null (owner: "summary and update", "queue follow ups to push performance further and keep all clusters busy").** BASE rerun b108 completed, so Leonardo now has a two-batch BASE pool and a BASE-vs-BASE basin null. That null changes basin on about 6/10 cases, so valley change alone is not evidence. 4-h d against the pooled Leonardo BASE (ten cases, one draw, noise SE 0.019): resfull i056 (b110) −0.042 (CI −0.076 to −0.016), deeper 9/10, mostly polish (valley part −0.020, not beyond null); reswide i057 (b111) −0.032 (−0.087 to +0.013); resb i053 b099 −0.033 (−0.083 to +0.004; was −0.044 against b038 alone) and its repeat b109 −0.013 (−0.045 to +0.018): resb did not replicate. BASE rerun itself −0.020 against the pool. lb6 i028 (b107) +0.038 (+0.006 to +0.071), shallower; closed. Case c9 (BASE about −0.30) carries much of every resonance arm's gain (−0.18 to −0.25). Revised reading: completing starts to resonance gives a small, consistent gain, mostly by polishing the same valleys, not by reaching new deeper ones. Follow-ups queued: resfull repeat b116 and third Leonardo BASE b117; resall i060 (b118, `lab/r2/resall.py`, whole library completed, no cap); resxwide i061 (b120, `lab/r2/resxwide.py`, 2048 completed starts, no low-fi race); resfull on Ferranti b119. Still running: resniche b114, resmax b115, resb Ferranti b112 / Galvani b113, Galvani BASE b106, fliphop b096.

**December 4, 11:30 Berlin — scheduled check.** xover i017 (Ferranti b095) is clearly shallower than BASE at 4 h: d = +0.122 (CI +0.063 to +0.186), deeper on 1/10; closed. fliphop b096 is 7/10 done (+0.031 at 1 h, within noise). Fresh-start dose on GS1-G (Galvani, 11 of 20 runs done) at 4 h: 1024 − 256 fresh starts +0.043 (CI −0.014 to +0.099, n = 6), 0 − 256 +0.020 (n = 5), 1024 − 0 +0.040 (CI +0.004 to +0.089, n = 5). Adding random fresh starts does not deepen; resb's gain comes from structured resonance-completed starts, not from more random coverage. All resb-family r4 batches (b109–b115) are about halfway with clean logs (resmax races all 1,872 transplants + 1,872 completions); BASE b106/b108 still running. No cluster idle (Galvani 15 running / 14 pending, Ferranti and Leonardo full), so nothing new queued.

**December 4, 09:00 Berlin — pushing the resb mechanism (owner: "push on global search").** Two more resb children on Leonardo: resniche i058 (b114; resb cap + nicheb lock-pattern clearing at every cut) and resmax i059 (b115; every library transplant plus all completions, no cap, with clearing; push arm, confounded by design). Both smoke-tested on a fake ctx (`lab/r2/resniche.py`, `lab/r2/resmax.py`). The resb family now spans b099/b109 (Leonardo), b112 (Ferranti), b113 (Galvani), b110 resfull, b111 reswide, b114, b115, read against BASE b038 and its rerun b108.

**December 4, 08:30 Berlin — overnight readout and follow-ups (owner: "morning summary, pull all results", "requeue the failed ones", "continue directly with follow ups and try to improve further", "get all clusters busy").** Native 4-h r4 against same-cluster BASE (d = method − BASE, ten cases, one draw): resb i053 (Leonardo b099) −0.044 (CI −0.088 to −0.002), deeper 8/10, split polish −0.002 + valley change −0.042 (9/10 other basin, 7 deeper; no Leonardo null yet); nicheb i032 −0.022 (−0.050 to +0.005); halve i039 −0.011; b10xwide i038 −0.009 (−0.078 at 1 h, 10/10, gain is polish only); knnb i052 −0.006; nocap i018 +0.001; qdrace i020 (Ferranti b094) −0.001. Failed: lb6 b103 (missing `--lb-grid 6`; requeued as b107, running). Galvani b100 ffres and b101 trendrace have no control: BASE b055's raw is gone from Galvani; new Galvani BASE b106 queued. GS1 fraction curve complete on ten cases: global60 − global40 −0.002 (CI −0.031 to +0.023), global25 − global40 +0.010: flat. Fresh starts (c1–c3 so far): 1024 − 256 +0.060, 0 − 256 +0.006. Follow-ups queued: Leonardo BASE rerun b108 (on-cluster null) and resb repeat b109; resb on Ferranti b112 and Galvani b113 (cross-cluster); new children resfull i056 (b110) and reswide i057 (b111, `lab/r2/`). Queues at 08:30: Leonardo 26 running / 26 pending, Galvani 8 / 22, Ferranti 16 / 13. A scheduled follow-up check runs every 3 h.

**December 3, 23:10 Berlin — Leonardo topped up (owner: "yes queue those on leonardo too").** Four more native 4-h variants on Round 4: b102 knnb (i052), b103 lb6 (i028), b104 nicheb (i032), b105 halve (i039), paired with Leonardo's BASE r4. All 40 jobs are in Slurm (Leonardo lab cap raised to 76 in flight / 80 jobs; boost_usr_prod allows 1,000 submitted per user). Leonardo now 25 running, 47 pending, including LM1. About 170 A100-h more.

**December 3, 23:20 Berlin — all three clusters loaded with native 4-h global-search variants (owner: "keep all clusters busy overnight ... explore and push on this global search", "variants of it, other global search approaches").** Eight racing-module variants that the 1,200-s screen could not judge, now at r4 (ten Round 4 cases, official seeds, 14,400 s, one draw), chosen for valley change over polish: Ferranti b094 qdrace (i020), b095 xover (i017), b096 fliphop (i016); Leonardo b097 b10xwide (i038), b098 nocap (i018), b099 resb (i053); Galvani b100 ffres (i022), b101 trendrace (i036). Each pairs with the existing BASE r4 batch on its own cluster (Galvani, Leonardo b0xx, Ferranti b074); `lab run identity` clean on all three. All 80 jobs are in Slurm (caps raised for tonight in `lab/agentkit/project.json`: Leonardo in-flight 14→34, Ferranti 24→30), so no local pump is needed. About 345 GPU-h. Leonardo's partition is full, so its batches and LM1 may start late. Read: `bin/lab score bNNN` at 4 h, then `bin/lab basins` for polish versus valley change.

**December 3, 22:45 Berlin — overnight Galvani queue extended (owner: "schedule and queue some more runs that will run then overnight").** Twenty tasks appended to the live GS1 fraction lanes: global40 with 1,024 and with 0 fresh starts (default 256) on the ten Round 4 cases, paired to GS1-G global40. They start as the remaining fraction runs end (from about 01:00) and should finish late morning December 4. LM1 stays queued on Leonardo at the owner's direction. [Protocol addition](docs/research/2026-12-03-lm1-protocol.md)

**December 3, 22:20 Berlin — evening readout (owner: "pull the results and give me the readout").** Galvani GS1 fraction curve: c1–c5 finished for both arms (jobs 3193670–3193679, COMPLETED 0:0, 4 h 15 min each); c6–c10 running or queued in the same lanes. On c1–c5 at 4 h, paired to GS1-G on the same cases: global60 − global40 −0.003 (CI −0.027 to +0.013), global25 − global40 +0.038 (−0.003 to +0.081), global60 − global25 −0.041 (−0.074 to −0.003); means global60 −0.723, global40 −0.719, global25 −0.681, ctl −0.552. The 4-h gain is flat between fractions 0.4 and 0.6 and smaller at 0.25. global25 leads at 60 min (−0.121 vs global40, 5/5) and loses it by 4 h. Five cases, one draw each; no fraction reaches the leaders (about −0.9). Raw `gs1-20261128/raw/galvani-frac`, readout `lab/gs1/readout_frac.py` → `readout-frac.txt`. Leonardo LM1: start job 66076219 COMPLETED 0:0 (c3/c4/c7 start files written); `lm1-opt` 66072497 and `lm1-opt2` 66076233 still PENDING on priority with no start estimate (boost_usr_prod 3217 of 3253 nodes allocated). Ferranti: nothing queued.

**December 3, 15:55 Berlin — more queued for the evening (owner: "queue a few more experiments also across clusters", "also just on the mlcloud one queue a few runs").** Leonardo: LM1 start job 66072490 COMPLETED 0:0 (27 min, four start files written); `lm1-opt` 66072497 pending on priority; extension to c3/c4/c7 plus a second seed on c6: 66076219 (`lm1-ts2`) and 66076233 (`lm1-opt2`, afterany both start jobs). Galvani: GS1 fraction curve, global60 and global25 on the ten Round 4 cases at 4 h, queue `sb/gs1g/queue/gs1g-frac`, ten lanes, first jobs 3193670–3193679, 20 tasks, about 86 A100-h, paired with GS1-G's existing global40 and ctl. Ferranti: nothing (1,045 jobs pending on the partition, fair-share 0.12). [Protocol and additions](docs/research/2026-12-03-lm1-protocol.md)

**December 3, 16:10 Berlin — LM1 queued on Leonardo; claims cleaned up (owner: "clean up then our code base and remove all these wrong assumptions and invalid claims", "feel free to ... queue and start runs on your clusters again").** Mac preflight (stock objective, 1,323 evaluations each on the c9 and c2 templates): light ETMs, ITMs or SRM with signal-recycling and arm detunings never beat the heavy start at fixed optics (best light setting worse by 0.34 or more), so the paired pilot from the review has no qualifying source. LM1 tests the remaining route, joint optimisation from light-mass template starts, with and without DX1's stale power rescale: Leonardo `aifac_p02_1675`, 66072490 (`lm1-ts`, debug, 4 GPUs, builds starts) then 66072497 (`lm1-opt`, 8 GPUs, 4:35, afterany), about 36 A100-h, both pending at submission; job IDs in `dx1-20261130/jobs.json`. Read with `lab/dx1/campaign.py status|pull`. Corrected: `technical_report/arxiv/main.tex` (PDF not rebuilt), talk slides after/thanks/leaders, `docs/publications/numbers.yaml`, research guide, `lab/agentkit/README.md`, the l2d-research skill, `lab/agentkit/score.py` (recorder-matched noise), DX1 docstrings and a correction block on the DX1 result. The ordered A1 poster still carries "third at 15 and 30 min". `make audit`: 2,864 passed, 4 failed (`test_hx3_campaign`, `test_hx4`, `test_hx6_probes`, `test_zero_shot`; none in an edited file, prior state not checked). Nothing committed. [LM1 protocol](docs/research/2026-12-03-lm1-protocol.md) · [Preflight scan](.journal/2026-12-03-clean-cut-review/lead/preflight-scan.jsonl)

**December 3, 13:30 Berlin — clean-cut review (Opus + GPT reviewers, cross-reviewed, local CPU only; no cluster action).** The 1,200-s gate judged a budget-compressed run and cannot score policies that need absolute time (GS1 global40 has no value before 2,931 s); lab R1–R12 and HX6 read as "level under a 12×-compressed schedule", native 4-h campaigns stand. On all ten ST1 Round 4 endpoints a block of 3–8 light mirrors carries +1.45 to +3.20 of loss (mean +2.46; all other masses +0.09), so our depth is optomechanical signal gain. Withdrawn as stated: "injected squeezing is inert in this simulator" (true only for our designs), "leaders need a few thousand private steps / a prior, not the optimiser", "a more power-efficient family", DX1 "exact projection" and "constructed starts cannot reach depth" (heavy-mass templates only), and "would place third at 15 and 30 min" (fourth at 30 min; compile uncharged; poster already ordered). No leader parameter vectors exist. Proposed, not launched: CPU source preflight for a light-mass signal response, then a 24 A100-h native 4-h paired pilot if three sources qualify. [Clean cut](.journal/2026-12-03-clean-cut-review/lead/clean-cut.md) · [Opus](.journal/2026-12-03-clean-cut-review/opus/final.md) · [GPT](.journal/2026-12-03-clean-cut-review/gpt/final.md) · [Board](.journal/2026-12-03-clean-cut-review/board.md)

**December 3 — clean-thread handoff.** The December 2–3 experiments, evidence, and final-pass protocols are checkpointed for the next Claude thread. HX6 round two remains open. The scheduled handoffs from the old thread were paused. [Closeout and restart instructions](docs/research/2026-12-03-thread-closeout.md)

**December 3, 11:10 Berlin readout — durable replay qualified, frozen shortlist missed the best reject.** Leonardo job 66035526 completed at 10:54:44 Berlin with exit 0:0. All four 250-update arms matched exactly on compared feasible losses and feasibility, with finite gradients. Stock rescoring confirmed +0.028489 for row 75, ranked 39th at step 50, versus +0.267977 for the two baseline slates. The frozen protected slate also scored +0.267977 and its best challenger scored +0.526528. The +0.239 loss reduction measures within-case headroom from continuing all candidates. The frozen slate did not qualify. The independent admission test and fresh matched 1,200-second BASE plan are frozen, with no compute dispatched. The local optical fit closed after zero of three nominal-power cases advanced. [Replay readout](.journal/2026-12-03-deep-search-followup/replay-readout.json) · [Follow-up plan](.journal/2026-12-03-deep-search-followup/protected-followup.md) · [Optical readout](.journal/2026-12-03-deep-search-followup/optical/readout.md)

**December 3, 07:30 Berlin morning closeout.** The original three-case panel failed repeatability. Deterministic XLA matched both 32-update repeats, and both radius-calibrated optical controls passed. The full replay timed out without a canonical result. No route or selection policy advanced to the 1,200-second BASE screen. The five registered jobs last verified as `COMPLETED 0:0` at 02:15. Morning SSH could not refresh that accounting. All scheduled checks delivered, and the overnight research window is closed. [Morning summary and receipts](.journal/2026-12-02-deeper-search/overnight/morning.md)

**December 3, 03:30 Berlin scheduled check — strong-route interpolation closed.** Leonardo c2 (65988778), Galvani c8 (3191579) and Ferranti c9 (529483) completed and reached 350 matched updates. CPU stock rescoring confirmed all 36 candidate endpoints and six parents feasible. No candidate beat the best retained parent. The best interpolants trailed by +1.167, +0.915 and +1.167 loss. Zero of three cases passed the paired gate. All terminal evidence is retained for the 07:30 Berlin report. [Readout and receipts](.journal/2026-12-02-deeper-search/overnight/route-interpolation/readout.md)

**December 3, 02:15 Berlin scheduled check — repeatability and local optical follow-up.** All five registered jobs were recovered as completed. The original gate stays closed. Independent checks reproduced the 32-update deterministic agreement on both GPUs. Leonardo's longer replay timed out without a canonical result. Exact inputs and source dependencies are frozen locally for a four-arm confirmation. A 45-call CPU diagnostic found feasible nominal-power tuning gains on c2 and c8. A 1% power reduction admitted no extra neighbor at the tested radius, and c8/c9 remained ill-conditioned at half radius. The separate blind fit protocol is prepared. [Readout](.journal/2026-12-02-deeper-search/overnight/overnight.md#0215-scheduled-check)

**December 3, 00:52 Berlin — alternate-route screen verified at its cutoff.** CPU stock scoring confirmed all 36 vectors. The alternate led on c2 and c8 and trailed on c9 at 875, 750 and 450 matched updates respectively. Every case stopped short of the 2,500-update gate, and every arm trailed its retained same-topology design. Leonardo 65983766 timed out with no full-pool result. The repeat, canonical and protected-selection comparisons remain unresolved. [Paired scores and verified receipts](.journal/2026-12-02-deeper-search/overnight/routes/readout.md) · [Original launch](.journal/2026-12-02-deeper-search/overnight/routes/launch.md) A 27-call local check found 21 low-overlap feasible designs and zero within 0.10 loss of the retained final. [Alternate source coverage](.journal/2026-12-02-deeper-search/overnight/alternate-source/readout.md)

**December 3, 00:49 Berlin — strong-route interpolation and HX6 handoff.** Leonardo c2 (65988778) and Ferranti c9 (529483) are running. Galvani c8 (3191579) is queued, estimated 02:32. All use two strong retained power routes, parent-based controls and a matched 350-update target. Readout at 03:30 Berlin. The prior 250-update shortlist audit timed out before retaining its full-pool result. The coordinator verified all 36 HX6 round-two screen results and recovered B2’s remaining smoke. The failed Claude chats were settled administratively and a same-thread resume was scheduled for 12:15 Berlin, after the reported rate reset. The study rounds remain open. [Interpolation launch](.journal/2026-12-02-deeper-search/overnight/route-interpolation/launch.md) · [HX6 handoff](.journal/2026-12-02-deeper-search/overnight/hx6-handoff/handoff.md)

**December 3, 00:20 Berlin scheduled check — amended blind cap-aware panel verified.** Fresh CPU stock rescoring matched all six selected vectors and three retained finals exactly. Mean guided loss was +1.872738 versus +1.865674 for stock-loss control. Zero of three cases cleared the 0.03 guided advantage, and all candidates trailed the retained finals. Original c8 stopped at the detector cap before either arm, so the complete original gate cannot pass. The amended result triggered no fresh-topology protocol. [Blind readout](.journal/2026-12-02-deeper-search/overnight/blind/readout.md) · [32-update replay readout](.journal/2026-12-02-deeper-search/overnight/replay-trace-readout.md)

**December 2, 23:48 Berlin — five deeper-start jobs recovered and verified.** The original panel failed repeatability on all three cases. On Ferranti and Leonardo, default XLA differed in the first value-and-gradient call before Adam, and deterministic XLA matched through 32 updates. The local radius-calibrated fits recovered over 99.8% of the response error on both positive controls at equal probe counts. A longer matched plan records the remaining row-order check beyond the existing Leonardo audit. [Scheduled recovery and findings](.journal/2026-12-02-deeper-search/overnight/overnight.md#2345-scheduled-check) · [Longer matched plan](.journal/2026-12-02-deeper-search/overnight/matched-repeat-plan.md)

**December 2, 23:14 Berlin — deeper-start panel closed and overnight diagnostics started.** Ferranti 528717, Galvani 3190769 and Leonardo 65979028 completed and passed artifact verification. Same-order replay failed on all three cases, with largest feasible-loss differences of 0.079, 0.117 and 0.026 after continuation, against the 0.001 limit. No method advanced. Leonardo 65980394 and Ferranti 528723 are running the same checkpoint in default and deterministic XLA modes. The local tuning-radius audit found feasible perturbations on both control cases with 1% less laser power. A matched radius-scaled fit is underway. Overnight Codex checks are at 23:45, 02:15 and 07:30 Berlin. [Panel readout](.journal/2026-12-02-deeper-search/panel-readout.json) · [Overnight plan and receipts](.journal/2026-12-02-deeper-search/overnight/overnight.md)

**December 2, 22:58 Berlin — deeper-start development panel launched.** One frozen 128-candidate audition assay per cluster continues every early reject and checks identical checkpoint replay. Ferranti f4-c1 (528717) and Leonardo f4-c3 (65979028) are running. Galvani f4-c2 (3190769) is pending on priority with an estimated 23:48:49 start. Existing DX1 and GM1 jobs remain in place. The panel's next readout is December 3 at 00:55 Berlin. Stock complex-transfer reconstruction passed on two archived feasible controls. The matched local three-tuning recovery gate failed on both. Selected DX1 templates showed little arm cancellation and violated the power caps. The c2 cap-rescaled template was feasible at +1.177 versus −0.719 for the retained c2 final. No new four-hour result. [Optics readout](.journal/2026-12-02-deeper-search/physics-readout.md) [Protocol](.journal/2026-12-02-deeper-search/protocol.md) · [Launch and receipts](.journal/2026-12-02-deeper-search/launch.md)

**December 2, morning Berlin — masked donor pilot complete.** Local CPU, 4 held-out topologies, 150 matched Adam updates. The masked ranker reached two deeper power routes than static donor ranking and was +0.092 shallower on average. It beat the unmasked ranker on three cases and tied on one. The pilot did not advance. [Protocol and readout](docs/research/2026-12-02-masked-spectral-starts.md)

**December 2, 09:45 Berlin — single-slot basin retention pilot closed.** All six recorded Leonardo jobs (65889622–65889627, b091-i055-screen-leo) completed and were recovered. Three confirmed replacements reached commit. At 1,200 s, mean loss was +0.023 versus recorded Leonardo BASE (95% CI −0.047 to +0.096, 3/6 deeper), so the remaining cases were not dispatched. No overlapping recorded BASE rerun supports a valley-only pass. GM1 (65823067) remains pending on priority. [Protocol and readout](docs/research/2026-12-02-basin-slot.md)

**December 1, 22:00 Berlin — cavity-mirror screen complete.** Leonardo `i054` and recorded BASE completed all 18 jobs (`b089-i054-screen-leo`, `b090-i000-screen-leo`). On nine new screen cases the 1,200-s effect was +0.017 [−0.045, +0.089], four of nine deeper. Three endpoints reached different basins, all shallower. The idea is closed without a confirmation. The earlier three-case pilot improved loss by 0.032 within the same basins. GM1 versus BASE fresh starts (`65823067`) is pending on Leonardo priority with no start estimate. Galvani has 25 DX1 jobs and Ferranti has five lab BASE jobs pending on priority. HX6 block-2 round 2 remains open for its original probes and closure. All 36 results are archived and scored, and none of the ideas passed. Keep the 14-job Leonardo lab cap for future dispatch. The older watcher started before that cap took effect. Next check is scheduled for 22:30 Berlin. [Cavity-start readout](docs/research/2026-12-01-cavity-starts.md), [GM1 fresh-start protocol](docs/research/2026-12-01-gm1-fresh-check.md).

**December 1, Berlin — the judge moves from 300 s to 1,200 s; HX6 block 2 amended, not launched (owner decision).** Screening at 300 s let HX6 agents and our own lab find faster routes into the same valleys: in HX6 block 1, 21 of 30 screens were deeper than BASE beyond noise at 300 s and none at 1,200 s (all three nominees level); lab b10xwide, fastrung, splitearly and valleypick the same, b10x and split level at 4 h. `lab score` now reports 1,200 s first (confirm 1,800 s), keeps 300 s as a filter, labels 300-s-only gains `early-polish-only`, and gates ideas (deeper beyond noise at 1,200 s, or level with `lab basins` valley changes deeper beyond the null); `lab confirm` requires the gate; `lab review` adds `early-polish-only`, `selection-schedule-only` and a CHECK step; 4 h only for finalists with two draws per case ([guide lesson](docs/agents/research-approach.md), `lab/agentkit/gate.py`). HX6 block 2 (Galvani): 1,200-s primary with the gate, nomination at 1,200 s, compaction window 250k (block 1 never compacted: max 349k against 400k), L7 out of the lesson fraction ([amendment](docs/research/2026-11-30-hx6-protocol.md)); launch waits for the owner's subscription check.

**November 29, night Berlin — GM1 no-go; ffres deepens the first 5 minutes; toolkit gains basin and atlas views; HX5 calibrated; poster ordered (owner: "feel free to move freely between Galvani and Leonardo", "yes start it", "yes I would like to have it on", "Yes write them").** GM1: a flow-matching model of whole designs conditioned on the target grid gives starts shallower than lib-v5 transplants at equal count on ten unseen fresh-3 topologies (best at 1,500 steps +0.13, CI +0.07 to +0.19, 8th best +0.24, deeper on 0/10); Round 4 test not run; 39 A100-h ([result](docs/research/2026-11-29-gm1-result.md)). Round 1 (lab, now on Galvani, Leonardo and Ferranti with on-cluster BASE controls): the full-fidelity-from-second-zero frame (i021 ffrace, i022 ffres, i023 ffknn; Leonardo, vs Leonardo BASE b012+b014) is about 0.14 deeper at 300 s on 11/12 topologies (ffres −0.134, CI −0.185 to −0.073) but about 0.05 shallower at 900–1,200 s; the ffres/ffknn add-ons match plain ffrace; i019 snap +0.17 worse at 300 s, i020 qdrace, i016, i017, i018 within noise; Leonardo's own null σ 0.064 / 0.053 / 0.074 at 300 / 900 / 1,200 s, no cluster offset vs Galvani ([note](docs/research/2026-11-29-lab-multicluster-r1-screens.md), 47.7 A100-h); GX1 4-h runs on Galvani. `lab basins` splits a paired gain into same-basin polish and valley change (power-share overlap ≥ 0.5): BASE rerun same basin 11/12; i016's gain all polish; ffres changes valley on 5/12 (2 deeper, 3 shallower) and its 300-s lead is mostly polish. `lab atlas` (832 runs, per-frequency physics for 698 endpoints on 70 topologies; [note](docs/research/2026-11-29-landscape-atlas.md)): about 7.5 power-route basins per topology, the deepest holding a third of runs; the deepest basin is better in all bands by similar amounts (no single band carries the structure; the early low-band reading did not hold); circulator count tracks depth (ρ −0.46). Evaluation recorder on by default for new lab batches (CPU on/off bit-identical; ~0.3 µs per step; 1.6 MB per screen run, 10 MB per 4-h run); batches queued before the flip stay unrecorded. Overnight (Nov 30): round 2 (i024–i029: hand-over, head, niche, wide, low-band race) running across all three clusters; Ferranti BASE noise 0.068 at 300 s and Ferranti BASE 0.091 deeper than Leonardo at 300 s, so clusters never pool; i022 confirm on fresh set 4 (Leonardo, 9 paired): −0.090 at 450 s (CI −0.121 to −0.056, 8/9), level by 900 s and not behind at 1,800 s (−0.018). HX6 block 1 launched on Leonardo (6 jobs per arm; lab Leonardo cap lowered to 20) with forced compaction at ~400k and subagents denied ([protocol](docs/research/2026-11-30-hx6-protocol.md)). HX5 ended after its null calibration (screen −0.007, CI −0.054 to +0.030; confirm −0.013, CI −0.041 to +0.022; pair spread ≈0.08 at 20 min), tree search not run, 45.1 A100-h ([result](docs/research/2026-11-29-hx5-result.md)). A1 poster final and ordered (fabric; QR → github.com/SebastianBoehler/Learn2Design-2026-research, which must hold the scrubbed export at release); arXiv technical report prepared in `technical_report/arxiv/` for release when the embargo lifts; shared numbers/story/style kit in `docs/publications/`.

**November 28, 20:20 Berlin — HX3 read out: the brief decides whether agents find global search; none beat the code base (owner: four brief variants, no GPU cap, 30 USD).** Four Sonnet 5.5 harnesses (fresh context per round), 10 rounds each on eight R3 dev topologies at 600 s (cached clock); extension rule not met. Fresh set 3 (ten new topologies, 30 min, official clock, Leonardo): the global-goal (V1 −0.609), physics (V2 −0.601) and blocks (V3 −0.590) briefs' picks beat S2fTX ctl (−0.401) by 0.19–0.21 (9–10/10) and the neutral brief (V4 −0.302) by about 0.30 (10/10). V4 never used the low-fi grid. Physics hints and ready-made stages added nothing measurable, and every pick sits 0.02–0.04 behind the unmodified code base rep2-long (−0.625, CIs include zero). One run per variant. 139.5 A100-h (36 `l2d-hx3c` jobs), 3.48 USD. Nothing of HX3 is running. [Protocol](docs/research/2026-11-28-hx3-protocol.md), [result](docs/research/2026-11-28-hx3-result.md).

**November 28, early morning Berlin — HX2 read out (owner: "Agree implement all and start runs"; deviations approved: Galvani, Thresholdout v2, re-run tolerance v3).** Step 2 (40 HX1 methods on five fresh topologies, Galvani): the development score separates working from broken methods (Spearman +0.86) but does not rank good ones (+0.18 among the best ten, re-run average no better); good methods lose +0.17 to +0.20 on new topologies; no re-run, task-balance, behaviour or code measure predicts that loss beyond noise. Step 3 (one arm, behaviour-cluster controller, re-run gate, Thresholdout): the pre-registered Thresholdout query vetoed every deep method until fixed after round 9; incumbent r10 (confirmed −0.46, refinement of the coarse-grid racing scaffold); three explore lines found no second mechanism. Final test on ten new fresh topologies at 30 min: HX2-best −0.390, level with long-r12 (−0.384) and 0.13 behind steered-r14 (−0.518, CI 0.06 to 0.20, 1/10); ctl on 6/10 (−0.453; warmup stalls and a kill limit). 104.9 A100-h (cap 130), 1.96 USD. Nothing of HX2 is running. [Protocol](docs/research/2026-11-27-hx2-protocol.md), [result](docs/research/2026-11-27-hx2-result.md).

**November 28, 00:30 Berlin — HX1 follow-up read out (owner: "yes launch the 4h confirmation, also run it maybe for further round", "also run on mlcloud galvani some runs", "Also shift then more runs to Galvani").** A (four hours, Galvani): steered-r14 averages −0.616 on Round 4; it is 0.105 deeper than a matched Galvani S2fTX control (CI −0.165 to −0.008, 3/4; S2fTX hangs in warmup on Galvani on the other topologies) and 0.06 deeper than Leonardo's H2H ctl (9/10, cross-cluster), but 0.29–0.32 behind seament/asuka/wzyfromhust (0/10). B (rounds 21–40, Leonardo): development bests moved by about 0.01 (long −0.523, steered −0.549); on ten fresh UIFO topologies (new seeds, `fresh-cases.json`) at 30 min nothing beat S2fTX on its own 30-min schedule (ctl −0.495, steered-r14 −0.456, ext-long −0.441, ext-steered −0.404, long-r12 −0.308), so steered-r14's Round 4 lead at 30 min was a schedule artefact. Replicate 2 (Galvani, 20 rounds per arm): its long arm's best, rep2-long (coarse-grid screen of all transplants, long low-fidelity Adam with periodic full steps), averages −0.627 on the fresh set, deeper than steered-r14 on 10/10 (−0.17) and than the matched control on 4/5 (−0.08); the arm ranking flipped between replicates. Round 4 second look (Leonardo, 30 min, read Nov 28): rep2-long −0.561, deeper than steered-r14 on 9/10 (−0.09), level with seament, 0.33 behind asuka; ext-long −0.415, ext-steered −0.456. Cost: Leonardo 71.0 A100-h, Galvani 110.7 A100-h, 8.27 USD. Nothing of HX1 is running. The rep2-long confirmation belongs to GS1. [Protocol](docs/research/2026-11-27-hx1-followup-protocol.md), [result](docs/research/2026-11-27-hx1-followup-result.md).

**November 27, 17:10 Berlin — HX3 harness checks read out; HX3 not launched, waiting for the owner.** `lab/hx3/` adds a GPU-packing launcher, a keyed persistent compile cache, a deep-early brief variant (built from the unedited HX1 brief) and an optional fixed-evaluation-budget clock. Leonardo `aifac_p02_1675` debug, 8 jobs, 6.97 A100-h, no LLM calls. Packing does not pay: a solo run keeps the A100 ~96 % busy, aggregate throughput stays ~1.0× at N = 2 and 4 (≤1.2× with MPS), each run slows ∝ N, and N = 8 runs out of memory (7 GB per 64-row kernel). A warm same-topology cache brings the first full evaluation from ~140 s to ~24 s; it only helps topologies already compiled, and JAX's default autotune-cache path made copied caches miss (fixed). The 10-frequency grid ranks designs like the full merit (Spearman ≥ 0.993 on 4 topologies) at 0.20 of the cost per row. The budget clock fixes the schedule, but GPU numerics still diverge (same seed: 0.002–0.034); XLA deterministic ops make runs bit-identical at ~6× lower throughput. Estimate: 16 solo runs per HX3 round (8 dev topologies × 2 arms × 10 min) ≈ 3 A100-h, ~13 min as one 4-node debug job. [Note](docs/research/2026-11-27-hx3-checks.md), data `fused2/data/hx3-checks-20261127/`.

**November 27, 16:00 Berlin — HX2 running, paused by a Galvani outage (owner: "Agree implement all and start runs", "Also shift then more runs to Galvani").** Overfitting measures for agent-written search methods (`lab/hx2/`): re-run gate, task balance, behaviour fingerprints (final designs, surviving donors, curve shape), code structure (normalised AST, local embedding, scaffold). Step 1 (offline over HX1's 40): the long arm's 20 methods and 18/20 of the steered arm's (12 labels) share one library-race scaffold. Step 2 (40 HX1 candidates on five fresh topologies + 20 re-runs, Galvani): 182/220 submitted. Step 3 (one arm, behaviour-cluster controller, Thresholdout on R3 c5/c8): 9 rounds done; after round 9 the pre-registered Thresholdout query was found to veto every deep candidate (dated deviation v2, rounds 1–9 replayed; incumbent r01, dev −0.38). Galvani login (port 2221) unreachable since about 15:15; both HX2 processes stopped cleanly, jobs on the cluster continue; resume with `lab/hx2/calibrate.py submit` and `lab/hx2/orchestrate.py rounds 20` (resumable). About 61 A100-h booked (cap 130), 1.02 USD (cap 30). Final test set: ten new fresh topologies (`hx2-20261127/test-cases.json`), untouched. [Protocol and deviations](docs/research/2026-11-27-hx2-protocol.md).

**November 28, morning Berlin — CT1 read out: commit timing is a small lever, exploring before the commit a large one (owner: "Yes launch", "Also shift then more runs to Galvani"; cap 210 A100-h).** At four hours on Galvani, paired over the four Round 4 cases that ran (c1, c6, c8, c9; c2, c3, c5, c7 and c10 hang before warmup on Galvani, c4's ctl was cut off): committing at 0.58 instead of 0.33 (thr05, which never reached −0.5) −0.10 (CI −0.18 to −0.02, 4/4); leader-margin commit −0.08 (−0.15 to −0.02, 3/4); never committing −0.05 (−0.15 to +0.05); commit below −0.3 −0.04 (effectively ctl replicates; run-to-run noise about 0.1). Racing the whole library on the 10-frequency grid to 0.40, then committing (global): −0.28 (CI −0.44 to −0.10, 4/4), −0.65 against ctl's −0.37, still +0.28 behind seament. About 194 A100-h (190.4 Galvani, 90 of them in hung or cut-off runs); nothing of CT1 is running. Proposed: global vs ctl on the hung cases on Leonardo (~45 A100-h). [Protocol](docs/research/2026-11-27-ct1-protocol.md), [result](docs/research/2026-11-28-ct1-result.md).

**November 27, early morning Berlin — HX1 read out (owner: "yes build and launch the pilot"; caps 80 USD, 40 A100-h).** Two Sonnet 5.5 arms wrote 40 `search(ctx)` methods scored by the harness on the fast engine (R3 c2/c4 at 15 min; R4 held out at 30 min). Long-context arm: 4 families, 60 % in one; steered arm (assigned families incl. the owner's seeded GEN/FLOOD/DYN/FREQ/CHART, then a stagnation switch): 12 families, 30 %. Both converged on lock-preserving halving races over library transplants (dev −0.51 and −0.54 vs library halving −0.12); seeded families scored worse. Held out at 30 min, steered-r14 (10-frequency racing) averages −0.472: 0.14 deeper than H2H ctl (CI −0.19 to −0.09, 9/10), level with seament (−0.01, CI −0.23 to +0.19), 0.42 behind asuka/wzyfromhust; long-r12 −0.373. Proposed, not launched: a four-hour confirmation of steered-r14 vs ctl on the R4 seeds (~40 A100-h). Cost 34.15 A100-h (Leonardo `aifac_p02_1675`, jobs in `fused2/leonardo/submitted.txt`), 3.35 USD. Nothing of HX1 is running. [Protocol](docs/research/2026-11-26-hx1-protocol.md), [result](docs/research/2026-11-26-hx1-result.md).

**November 18, Berlin — local coupled optical-arm pilot completed.** At 768 matched simulator rows on six reused and four additional UIFO cases, continuation led at mean feasible loss 1.308. Coupled donor edits reached 1.445 (3 wins, 1 tie, 6 losses at 0.01). The exact phase grid reached 2.165 and the carrier-energy shortlist 2.142. The coherent field repair and coupling checks passed. Four reset and one-arm controls showed mixed attribution. All policies missed advancement. [Result](docs/research/2026-11-18-coupled-optical-arms.md).

**November 18, Berlin — strong-donor EBR follow-up completed.** On four reused and two new-to-pilot UIFO cases, continuing the strongest scouted donor beat both one-arm proposal policies on 6/6 at 84 and 276 additional loss-and-gradient rows. At 276 rows the mean feasible losses were 2.4993 (continuation), 3.8077 (grid) and 3.8444 (learned). The tested chart missed its advancement criterion. [Result](docs/research/2026-11-18-ebr-strong-parent.md).

**November 18, Berlin — local EBR-style joint proposal pilot completed.** On four held-out UIFO topologies, learned laser-arm edits, random joint edits and donor starts tied on every best feasible loss at 68 loss-and-gradient rows per arm and topology. Shared untouched donors won all four cases. Among slots 3 and 4, learned edits beat untouched donors on 3/4 and random joint edits on 2/4. The pilot did not meet its continuation criterion. [Result](docs/research/2026-11-18-ebr-joint-proposal-pilot.md).

**November 18, Berlin — offline branch retention replay completed.** On 50 retained SPRINGFIRST2 runs across 33 target orbits, a learned score kept the four-hour winner in 39/50 minute-60 top-two selections. Best feasible loss to date and a two-minute audition each kept 38/50. One run accounts for the gain. Before halving, the audition kept 45/50 winners through minute 47 versus 37/50 for the learned score. The evidence favors retaining the audition as the baseline. [Result](docs/research/2026-11-18-branch-retention-replay.md).

**November 6, evening — NB1 queued; QAOA design flaw found; corrected QAOA rerun queued (human: "Yep launch / queue leonardo that's what the budget is for", "Yes, rerun QAOA").** NB1 (neighbourhood draws in UIFO: local8/32/128, [protocol](docs/research/2026-11-06-nb1-protocol.md)): smoke 20/20, screen 63688308–63688312 queued. GEN1 63620904/05 are held again under `PartitionConfig` at 3:15 (unchanged). In l2d-paper, per-instance lock tables showed that the QAOA pipeline seeds each pool with the run seed alone, so all 24 instances of a seed shared one pool; the QAOA per-position, Gaussian and alignment results are withdrawn (l2d-paper `docs/2026-11-06-nbhd-result.md`). UIFO campaigns seed per topology and are not affected. The corrected rerun (l2d-paper `docs/2026-11-06-qaoa-rerun-protocol.md`, f627681: pool seed per (instance, draw), 16 arms × 24 instances × 16 draws) runs on A100s after a GPU smoke matched the CPU path to 1e-13: 63695890–63695893, 3:00 each, about 26 GPU-h, `aifac_p02_1675` only.

**November 5, evening — GEN1 pre-registered and launched (human: "do the follow up exp then like second family and whole design generator", "Yes, launch GEN1").** Whole-design starts with the lock written in: align (one donor projected role by role), gauss (full-covariance Gaussian over projected donors), gaussdiag (control), against KL1 role and the library on the KL1 budget. Smoke 20/20 (63619465–69); screen 63620901–63620905 queued on `aifac_p02_1675`, 3:15 limit, about 50 A100-h. [Protocol](docs/research/2026-11-05-gen1-protocol.md). The second-family ladder (QAOA depth 6) ran on the Mac and lives in l2d-paper: a linear ramp with no donors matches the best donor arm (lock 0.96), per-position donor values fail (0.06), a Gaussian over donors reaches 0.27.

**November 5, morning Berlin — H2H read out; PZ1, KL1 and H2H all done, nothing running on Leonardo.** H2H (8 jobs COMPLETED 0:0 in 4:11–4:13; 30/30 runs success, package and zero-shot hashes equal, settings as intended): at four hours on the official Round 4 seeds, res (resonant starts, no library) trails ctl (S2fTX, lib-v4) by 0.41 (CI 0.25 to 0.56, ctl deeper 10/10); mix (8 library + 8 resonant chains) trails ctl by 0.06 (CI 0.01 to 0.12); ctl trails seament by 0.38 (CI 0.30 to 0.48, 0/10; deepest −0.72 vs seament's 7/10 below −0.9) and beats our submission by 0.14 (A100 vs H100, different version). The start alone does not close the gap to rank 1. [Result](docs/research/2026-11-05-h2h-result.md).

**November 5, early morning Berlin — KL1 read out; H2H running.** KL1 (jobs 63292554/56, 63293614/15, 63293864, COMPLETED 0:0 in 2:16–2:45; 20/20, hashes equal, every key has a role): with resonant tunings, values drawn per role from other topologies' donors close 0.74 of NC1 power's gap to the library (resonly 0.68; role − resonly −0.08, CI −0.15 to 0.00, derived); roles beat pooled property ranges by 0.17 (CI 0.12 to 0.23); the donors' tunings drawn one at a time cost 0.14; the library stays 0.31 deeper on 20/20, so about a quarter of its advantage is joint. [Result](docs/research/2026-11-05-kl1-result.md). H2H: 1 of 8 jobs done (4:12:40), 7 queued.

**November 4, morning Berlin — PZ1 read out; KL1 and H2H running or queued.** The Leonardo queue held all 18 jobs for about 24 hours (`PartitionConfig`); at the human's request the limits were lowered (PZ1/KL1 3:15, H2H 4:30; human: "Yes, lower them", "Yes, lower H2H"), after which PZ1 started. PZ1 (jobs 63273623/24, 63274101, 63274266, 63277939, COMPLETED 0:0 in 2:15–2:43; 20/20, hashes equal): a log chart for mirror tunings beats NC1 power by 0.37 (CI 0.27 to 0.48, 20/20) but closes only 0.30 of the gap to the library (resonly 0.68) and leaves most tunings off resonance; resonance moved mid-box is lost (1.45 behind resonly, behind NC1 power); library transplants with redrawn tunings end 0.32 behind NC1 power, so the lock carries all of the library's advantage. [Result](docs/research/2026-11-04-pz1-result.md).

**November 2, night Berlin — KL1 pre-registered: a knowledge library instead of a design library (human: "keep pushing on this idea little more do and queue some runs").** A reader maps all 193 parameters to physical roles from the topology string; donors outside the target's orbit fill 549 roles. Arms on the PF1 budget: marg (resonant tunings + property marginals), role (+ role values), roletun (+ the library's role tunings); ladder from NC1 power through PF1 resonly to library transplants; about 50 A100-h. **Queued on Leonardo (all pending, priority):** PZ1 5 jobs, H2H 8 jobs (smoke 30/30 with the intended settings after the case-file fix), KL1 5 jobs (smoke 20/20); about 230 A100-h in all. [Protocol](docs/research/2026-11-02-kl1-protocol.md).

**November 2, night Berlin — H2H pre-registered: resonant starts at four hours against rank 1 (human: "Yes, after PZ1"; "queue them already").** Ten official Round 4 topologies and seeds, three arms on Leonardo `aifac_p02_1675`: ctl (S2fTX, lib-v4), res (PF1's resonant starts, no library) and mix (library walk 8 chains + 8 resonant chains), compared run by run with seament (−0.94) and our submission (−0.42); about 130 A100-h. New runner options `--start-sampler resonant` and `--native-slots` in the zero-shot path (defaults bit-identical, tests 13/13). PZ1 still queued. [Protocol](docs/research/2026-11-02-h2h-protocol.md).

**November 2, evening Berlin — PF1 read out; PZ1 pre-registered (human: "Can we write our own [parametrisation] ... and test with that?", "also the follow ups sound nice").** PF1 (jobs 63208134/35/37/39, 63209107, COMPLETED 0:0, ≈ 48 A100-h on `aifac_p02_1675`; 20/20, hashes equal, no deviations): resonant tunings in NC1's power starts close 0.68 (CI 0.60 to 0.76) of their gap to library transplants at 1500 steps (0.84 deeper than NC1 power on 20/20); chain and routing add nothing detectable; resonant finals route on their own (2.2 legs > 3 MW, series pair 90 %, 79 % resonant, like the library); still 0.39 behind the library (CI 0.31 to 0.47), a population effect. [Result](docs/research/2026-11-02-pf1-result.md). PZ1 (not submitted): chart (S2fTC's log tuning chart on NC1 power starts), resmid (resonly's lock moved mid-box, unprotected) and librand (library starts with tunings redrawn), paired with NC1 power, resonly and the library; ≈ 50 A100-h. [Protocol](docs/research/2026-11-02-pz1-protocol.md). **Launched (human: "Yes, launch PZ1"):** smoke passed on 20/20 targets; screen 63273623, 63273624, 63274101, 63274266 and 63277939 on `aifac_p02_1675`, queued (Priority) at submission.

**November 2, morning Berlin — PF1 pre-registered (human: "Yes, pre-register"); nothing submitted.** PF0 (Nov 1, CPU only): library endpoints are phase-locked (81 % of tunings on resonance against 3–4 % in NC1/GC1 finals), routed (≥ 2 arms above 3 MW in 20/20, series pairs in 16/20; generic none) and close to bang-bang; Adam in the sigmoid parametrisation cannot find the lock from mid-range tunings. PF1 writes these ingredients into NC1's own power starts (paired start by start): resonly (all tunings resonant), pfres (+ a series chain) and pfroute (+ 100 carrier-routing steps), NC1 budget, 20 targets, controls library sweep and NC1 power, about 50 A100-h on Leonardo `aifac_p02_1675`. Launch order once approved: debug-QOS compile smoke of every target (`PF1_SMOKE=1`), then `fused2/leonardo/pf1.sbatch` 0–4. Local CPU check on R3 c2 only (32 of NC1's power starts, 300/600 steps): the arms run; best at 300 steps 0.46 / 0.40 / 0.70 against 2.97 for the same NC1 starts and −0.44 for the library; resonant starts begin infeasible and a third recover; no conclusion from one target. The CPU follow-up of routed starts (b81f07gzr) was stopped unfinished after 12.7 h; pfroute measures it on all targets. [Protocol](docs/research/2026-11-02-pf1-protocol.md), [design and PF0](docs/research/2026-11-01-pf1-design.md).

**November 1, evening Berlin — Leonardo Q5 read out: no cluster offset.** 63111764/66/70 COMPLETED in 4:12; 63111768 TIMEOUT because both R3 c6 runs hung in warmup (8 CPUs) and wrote nothing, so 14 of 16 pairs. Leonardo − Galvani best merit −0.019 (CI −0.076 to +0.028), median +0.016, Leonardo deeper on 6/14; the two large differences (R4 c9, R3 c10) favour Leonardo. Throughput 4 % lower per 4 h. Galvani controls are reusable for effects clearly larger than that; smoke-compile every target before a Leonardo campaign. saldo still shows 0 used on 1675. [Readout](docs/research/2026-11-01-leonardo-q5-result.md). Nothing of ours is running on either cluster.

**November 1, Berlin — GC1 read out: continuation schedules do not reach library depth.** All 20 jobs (3031192–3031212) COMPLETED 0:0 in 2:21–3:19; hashes equal Galvani's. Every arm (power relaxation, centred gray starts, SIMP-style hardening, hardening + relaxation) trails library transplants by 1.0–1.1 in best merit at 1500 steps (CI within +0.93 to +1.20, 0/20 targets), and none of their starts goes below 0 (library 45/64). Among generic starts, hardening −0.07 (−0.16 to −0.00) on the best, centred starts −0.12 (−0.19 to −0.05) on the 8th best, power relaxation +0.02 (−0.06 to +0.09); relaxation on top of hardening +0.09 (+0.03 to +0.15). No stage-2 run. [Readout](docs/research/2026-10-31-gc1-result.md). Galvani has no running jobs of ours. **Leonardo Q5 submitted** (human: "Yes, submit Q5"): 63111764/66/68/70 on aifac_p02_1675 (first submission 63105259–62 exited in 5 s from a launcher bug, fixed), 16 same-code replications of completed Galvani INIT1 four-hour runs (≈ 70 GPU-h); readout `fused2/leonardo/q5_readout.py`, rules in fable-log Nov 1.

**October 31, 23:00 Berlin — Leonardo Q1–Q4 passed; GC1 13/20 still running.** All four 1675 jobs COMPLETED 0:0 on `aifac_p02_1675` (≈ 6.6 GPU-h; saldo still 0 at 21:55 UTC). Same objective: step-0 merits of all 1184 transplants match Galvani to 2e-9 (Q1's 0.15 gap was its own reconstruction). Trajectories drift (CUDA 12 vs 13 build; median 0.06–0.08 at 300 steps) but outcomes agree (best@1500 −0.273 vs −0.292, −0.603 vs −0.593). Optimisation 8–10 % slower, compile ≈ 20 % faster. Q4: four 1 h S2fTX per node; R4 c2 (D0 hang on 2 CPUs) runs normally with 8 CPUs (−0.428); R4 c4 same seeds −0.638 vs Galvani −0.613, 161 vs 167 evals/s. Not bit-reproducible: keep paired arms on one cluster. Q5 (≈ 80 GPU-h Round 3 replication) awaits approval. [Readout](docs/research/2026-10-31-leonardo-qualification.md).

**October 31, 19:15 Berlin — GC1 submitted on Galvani; Leonardo 1675 live and being qualified (human: "yes, run on Galvani. And in the meantime, set up Leonardo and do the first test runs there").** GC1 (3031192–3031212, a100-galvani/normal, 4 h limit, ≈ 55 A100-h, `$R/fused2/runs-gc1/`): continuation-schedule start classes relax / grayplain / gray / grayrelax at NC1's budget; readout `fused2/gc1_readout.py`, rules in fable-log 19:10. Leonardo: `AIFAC_P02_1675` live (40,000 local h, 0 used); environment in `/leonardo_work/AIFAC_P02_1675/l2d` with the Galvani packages and code (209 files hash-equal; JAX 0.9.0.1 CUDA 12 build because the driver is 535); qualification Q1 smoke submitted (63060632, debug QOS), Q2–Q4 scripts in `fused2/leonardo/`. Charge only aifac_p02_1675.

**October 31, 18:40 Berlin — LP2 (offline): the learned start prior does not transfer to generated starts.** Trained on library starts and applied to NC1's rule-built starts on held-out targets: Spearman +0.01 / +0.01 / +0.02 (uniform / skeleton / power), top-16 gain over random +0.01 / −0.03 / −0.12 with CIs spanning 0, top-64 overlap at chance; it scores them at the 50th library percentile while they realise about the 90th. The prior cannot steer a generator; no cheap start-side lever reaches beyond the library. [Result](docs/research/2026-10-31-lp2-steering-result.md).

**October 31, 18:15 Berlin — LP1 (offline, no cluster): a learned start prior works as a shortlist, not as a depth source.** Leave-one-target-out trees on INIT1 stage A (20 targets, 23,435 transplanted starts): regret of the best of 16 at 300 steps vs the oracle is +0.23 (learned) against +0.48 (random), +0.45 (donor quality) and +0.15 (S2fT's selection); structure-only features carry most of the signal (Spearman +0.29). Learned top 128 then 20 steps matches 20 steps on every start (−0.01, CI −0.06 to +0.04) at about a ninth of the cost. The library ceiling is unchanged (oracle −0.40 at 1500 steps). [Result](docs/research/2026-10-31-lp1-learned-start-prior.md).

**October 31, 17:35 Berlin — NC1 and D0 read out (human: "Yes, read out NC1").** NC1 (3029398–3029417, all COMPLETED 0:0): rule-built starts trail the library sweep at equal cost on every target, best merit at 1500 steps +1.10 (uniform, CI +1.01 to +1.18), +1.13 (skeleton) and +1.23 (power), 0/20 wins; none of their continued starts goes below 0. No NC1 stage 2. D0: R4 c4 (3029397) completed at −0.613 with no fork stall; R4 c2 (3029396) timed out inside the first fused-kernel call in warmup with the GPU idle, so an INIT1b rerun needs a warmup fix first. Nothing launched; INIT1b rerun and ctl3 not submitted. [Readout](docs/research/2026-10-31-nc1-d0-result.md).

**October 31, 11:15 Berlin — D0 and NC1 submitted on Galvani (human: "D0 + NC1 first").** D0 (3029396–3029397): two instrumented 1 h S2fTX runs on Round 4 c2 and c4 to find why INIT1 runs stall (`runs-init1b/`). NC1 (3029398–3029417): rule-built start classes (uniform, skeleton, power-routing) vs the INIT1 library sweep at equal cost on the 20 targets (`runs-nc1/`), ≈ 44 A100-h. INIT1b rerun and fresh Round 3 controls not submitted. Rules in fable-log Oct 31 10:50.

**October 31, 10:50 Berlin — INIT1 partial readout; INIT1b and NC1 planned, awaiting approval (human: "both init1 and new class").** Stage A (all 20 targets): S2fT admits donors 0.15 worse at 300 steps than the best available (CI +0.09 to +0.22), only 1.6 of the oracle's 16; priors and donor loss carry no information about fit (Spearman ≈ 0), short auditions do (+0.56). Stage B, 10 of 20 topologies (the ones that did not overrun): oracle − control −0.119 (CI −0.208 to −0.048, 9/10), present from 15 min; caveats: non-random subset, Round 3 controls on the older core, one odd Round 4 control. Overruns: 14 runs silent from the start, 6 stalled after the 0.75 fork; linked to topologies with ≥ 6 lasers, cause open. Plans: INIT1b (2-job diagnostic ≤ 3 A100-h, then the 20 runs ≈ 85 A100-h, optional fresh Round 3 controls ≈ 85) and NC1 (rule-built start classes vs library at equal cost, ≈ 44 A100-h; 4 h confirmation ≈ 43 later). Nothing submitted. [Readout and plans](docs/research/2026-10-31-init1-partial-and-plans.md).

**October 31, 09:30 Berlin — DM2 and TS1 read out; INIT1 incomplete.** DM2 (Galvani 3027144–3027163, all COMPLETED 0:0): joint block rebuilds of one cell or port vs equal-cost polish on our 20 deepest designs: random − control −0.014 (bootstrap 95 % CI −0.031 to −0.001), transplant − control −0.008 (−0.018 to −0.000), never worse; block moves ≈ DM1 single flips (−0.003, CI −0.012 to +0.006). Gains sit on unfinished designs (start > −0.5: −0.044) plus one deep design (R3 c8 −0.592 → −0.648 by port transplants); 27/30 useful rebuilds were boundary ports; deepest stays −0.817. TS1 (3027164–3027183, all COMPLETED 0:0): type-matched transplant starts are worse than S2fT's positional ones (best merit at 1500 steps +0.256, CI +0.178 to +0.334, typed better on 2/20 targets); positional transplant stays. Per the predeclared rule, neither lever moves our class's depth; reaching −0.9 needs a start class beyond our library. [Readout](docs/research/2026-10-31-dm2-ts1-result.md). **INIT1 outcome (not read out, human decides on a rerun):** 20 of 40 four-hour runs hit the 4:55 Slurm limit and wrote no result.json (`fused2/data/init1-20261030/sacct.txt`). The timeouts pair by topology: R4 c2, c3, c4, c5, c7 and c10 (oracle and control both), and R3 c1, c3, c8 and c9 (both seeds). They are spread over 12 nodes, and finished runs took about 4:14. One killed oracle log showed progress 0.751 at the limit (parent-session check). All 20 sweeps COMPLETED. No new launches or cancellations; Ferranti, Leonardo and Codabench untouched.

**October 30, 18:45 Berlin — DM2 and TS1 queued on Galvani (human: "then proceed and queue some of the follow ups to get us that last breakthrough").** DM2 (3027144–3027163, ≈40 A100-h): joint block rebuilds of one cell or port (random, or same-type transplant from our 20 deepest designs) vs equal-cost polish on the DM1 designs. TS1 (3027164–3027183, ≈7 A100-h): type-matched vs S2fT's positional transplant starts on the 10 R4 and 10 R3 topologies. Nice 1000 behind INIT1; rules in fable-log Oct 30 18:30; expected finish ≈ 01:00–03:00.

**October 30, 18:00 Berlin — DM1 read out (Galvani 3026318–3026337, all COMPLETED 0:0).** Single skeleton flips with a 300-step re-solve vs equal-cost polish on our 20 deepest designs: moves − control −0.015 (bootstrap 95 % CI −0.038 to +0.001, 7/20 better, median 0.000). Designs at −0.5 or deeper moved ≤ 0.004; the mean comes from two unfinished R4 designs (c4 −0.486 → −0.669, c6 −0.427 → −0.542; coupler/open mirror flips and a 4 km arm). No design approached −0.9. Single flips finish skeletons but do not deepen deep ones; next candidates are block moves, skeleton transplants or another starting class. [Readout](docs/research/2026-10-30-dm1-result.md). INIT1 still running (expected ≈ midnight).

**October 30, 13:20 Berlin — post-competition: final-round gap and INIT1 (Galvani, running).** Official Round 4 raw (now with runs/checkpoints, hashes = manifest): leaders −0.935/−0.915/−0.904, all 30 of their runs below −0.83; we lose to seament on every case (mean gap 0.52, SE 0.06). Throughput is a minority term (fast-core rerun 22× evaluations: −0.549, Δ −0.13); the gap opens in the first hour (our 60-min mean −0.18 vs seament −0.78 at a similar evaluation count), and 9/10 of our deepest designs sit at the 3.5 MW limit. Human authorized Galvani follow-ups; the goal is now a new method that reaches ≈ −0.9 with the fast solver (follow-up paper, no submission). INIT1 (start selection) jobs 3025769–3025828 (20 donor sweeps + 40 four-hour oracle/control runs, ≈215 A100-h, `$R/fused2/runs-init1/`); DM1 (skeleton flips vs equal-cost polish from our 20 deepest designs) jobs 3026318–3026337 (`runs-dm1/`). [Assessment](docs/research/2026-10-30-final-round-gap.md); rules in fable-log Oct 30 13:05. Submission 629 unchanged; Ferranti/Leonardo/Codabench untouched.

**Correction (2026-12-11).** The Round 4 rerun logged 23.75× (about 24×) the reference evaluations and closed about a quarter of the gap for Adam-based S2fT at four hours. Checkpoints are upper bounds, so the 60-minute comparison does not show that the gap opens in the first hour; first place reached comparable depth only by about two hours. The power-limit share describes Adam-polished designs. [Claim ledger A3–A4, C4 and G8–G9](docs/publications/preprint-202612/claim-ledger.md)

**October 29, 23:56 Berlin — technical report submitted (human):** sent by email to the organizers as the call required, before the November 4 AoE deadline. Attachment `technical_report/submission-20261104/Boehler_s_boehler_Learn2Design2026_technical_report.pdf` (identical to `report.pdf`, committed in 12ab4b71; 6 pages, A4, text and acknowledgements on 4). Confidential until the organizers end the SPRIND embargo; no repository URL in the report yet.

**Note (2026-12-11).** The emailed report was retired from the tree; it is in git history at `3869c68e9`. The embargo was lifted on December 11, and `technical_report/arxiv/main.tex` is the technical report.

**October 18, 11:00 Berlin — post-competition: donor-library chain queued (runs unattended).** Every S2fTX run starts all 16 chains from library donors, and the library is old-simulator depth (median −0.36). Queued with Slurm dependencies: A1 audition check (v1 vs v2n = v1 + Round 3 designs at the neutral prior), E1 (S2fTX + v2 on R3), a clean donor factory on 48 non-R3 topologies (2 h, two rounds → libraries v3/v4) and E3/E4 on R3 with those libraries. Rules predeclared in `.journal/day-review-20261011/fable-log.md` (10:45); read with `python fused2/donor_read.py` in each cluster root. Also still running: 16 h S2fT/S2fTX, 8 h S2fTX, screens, polish and stacked xs runs.

**October 17, 18:50 Berlin — post-competition: fast exact simulator.** Same S2fT package, same 10 R3 topologies and official seeds on H100: original simulator −0.419 vs fast exact simulator −0.497 (Δ −0.079, SE 0.022, 9/10 better; ≈5× evaluations); best of 4 fast runs per case −0.552 (rank 1 −0.540). The reference loses up to 1.5e-3 in loss near resonances. [Findings](docs/research/2026-10-17-fast-simulator-findings.md); code `.journal/day-review-20261011/fastsim3/` and `~/Documents/GitHub/differometor-fast`. Final submission 629 unchanged.

**October 16, 13:20 Berlin — final S2fT uploaded:** Codabench submission **629**, account `s_boehler`, file `learn2design-submission-CRlean-S2fT-final.zip`, SHA-256 `9e811bf078dde078645a2d045609ad0c27f87e2208f9820f9385470128e812f3`. User explicitly authorized this upload. S2fT method summary filled and pretrained weights/external data checked **Yes**. Exact ZIP rerun through the official static validator: VALID, zero warnings. By 13:30 Berlin the portal table and official submission record both show **Submitted** after reload; no score or error. This confirms receipt, not completed hidden evaluation. Checkpoint 598 preserved in history. [Receipt](run_data/final-upload-20261016/receipt-629.json), [portal screenshot](run_data/final-upload-20261016/portal-629.png).

**October 16, 13:15 Berlin — FINAL PICK S2fT (amended tail rule PASS: clone − leader −0.0068, 12/13 better, 14 runs, no failures).** Upload `run_data/final-upload-20261016/UPLOAD-THIS/learn2design-submission-CRlean-S2fT-final.zip` (9e811bf0…, VALID) before 13:59:59; the human uploads. Live until then: 598 (S2f).

**October 16, 09:20 Berlin — final decision at 13:20, upload shortly before 13:59:59 (human):** live checkpoint Codabench 598 = S2f (df57d7f0…). Rule A full read (29 direct pairs): S2f − S2 +0.006 ± 0.027 → not met → **S2 is the pick** (S2 ≡ S2f post-commit). Amended rule (09:16, before data): **S2fT replaces S2 iff ≥6 runs, clone − leader ≤ −0.005, ≥70% better, no failures** (14 runs, done ≈13:20). Final zips (attribution moved out of code into technical_report/sections/attribution.tex; docstring-only, AST-identical, VALID) in run_data/final-upload-20261016/: S2-final 84664486…, S2fT-final 9e811bf0…, S2f-final 09ef136b….

**October 16, 09:00 Berlin — S2f checkpoint uploaded:** Codabench submission **598**, account `s_boehler`, file `learn2design-submission-CRlean-S2f.zip`, SHA-256 `df57d7f0bef067ff48fbae2e5cdcd1ed8a978620769ddb12f904b5255f57c5a8`. One-sentence method summary filled; pretrained weights/external data checked **Yes** because the archive includes our optimized endpoint library. Portal status **Submitting** persisted after reload; no score. User explicitly authorized upload before the separate end-to-end validator and five-checker compliance review complete. Static validator rerun: VALID, zero warnings. Prior checkpoint 557 preserved in history. [Receipt](run_data/final-upload-20261016/receipt.json).

**October 16, 07:30 Berlin — final pick S2f (by the predeclared rules), upload pending the human:** overnight variants did not beat S2f (S2fL +0.010, S2fH +0.027 on 21 direct pairs each). S2f vs S2: −0.046 on 10 direct pairs (80% better), S2f vs controls −0.063 on 21. Zip `run_data/submission-CRlean-S2f-20261015/learn2design-submission-CRlean-S2f.zip` (df57d7f0…, VALID). [Report](output/pdf/Learn2Design-final-pick-20261016.pdf).

**October 15, 23:55 Berlin — overnight push for rank 1:** two new S2f variants run overnight, paired directly with S2f on identical topologies and seeds: **S2fL** (commit at progress 0.42) and **S2fH** (structured basin hops after the commit). Galvani: S2fL 2970560–71, S2fH 2970586–97, then s2fd/s2fe/s2fr (reniced, nothing cancelled). Ferranti H100: S2fH 477556–64, S2fL 477565–73. A variant replaces S2f only under the rule fixed in the fable-log at 23:30; read with `.journal/day-review-20261011/tools/night_read.py`. S2f stays the default final; the human uploads before 13:59.

**October 15, 23:10 Berlin — start here: [handoff: commit wins; pick the final and upload](docs/research/2026-10-15-handoff.md).** Current upload 557 = CR-lean (clean-room). COMMIT (after a lock at progress 0.33 keep the 2 best lineages, then the leader) is the first post-lock change that improves 4 h results: S2 −0.039 vs controls (20 pairs, P 0.997); **S2f** (+ fresh Adam moments) −0.054 (12 pairs) and −0.096 vs CR-lean on H100 (6), beating S2 on 5/6 identical H100 contexts. S2f staged as the leading candidate (`submissions/candidate-CRlean-S2f-20261015/`, df57d7f0…). S4/S2fe/S2fr worse so far. Final pick Fri morning by predeclared rules; the human uploads before 13:59. Galvani now uses an sbatch chain only (srun gap-fill jobs were lost in the Oct 15 09:02 controller outage).

**October 14, 23:28 Berlin — checkpoint uploaded:** **Codabench submission 557 = CR-lean + LC16 library**, explicitly selected and authorized by the human. Portal account `s_boehler`; file `learn2design-submission-CRlean-LC16.zip`; SHA-256 `40f047074849139f7b5ff95a020b0278d5f5ad70ba746b81e1b79b2a60509fad`. Observed status **Submitting**; validity check pending, no score. Current manifest updated; L (540), observed **Submitted**, preserved in `submissions/history/submission-540.json`. Current official static validator: VALID, zero warnings; 32 focused tests and all 2,419 repository tests pass. Artifact, doctor, campaign and compilation checks pass after completing required source/requirements hashes in the manifest. CR-lean simulated equivalence passes; exact four-hour GPU performance remains unconfirmed. [Receipt](run_data/submission-CRlean-LC16-20261014/receipt.json). No cloud action.

**October 14, 00:30 Berlin — interactive paper (private artifact, not shared):** [docs/explainer/interactive-paper/](docs/explainer/interactive-paper/README.md). All 335 L-library designs rebuilt on CPU from stored parameters (333 within 1e-3 of stored loss; two older T650941223 entries differ by ≤0.009; all feasible). Library association, not a controlled test: median loss by arms ≥3 MW is −0.276 (0, n=14), −0.326 (1), −0.328 (2), −0.353 (3+, n=52); 322/335 have a circulator joining two arms >1 MW (median −0.337) vs 13 without (+0.16). No cloud, portal or submission change.

**October 13 evening overview:** [eight-page report with updated plots](output/pdf/Learn2Design-overview-20261013-evening.pdf)
and [evidence summary](docs/research/overview-20261013-evening.md), local cutoff 22:18 Berlin.
Includes L's 46 matched pairs, complete R/J panels, fork5, H100 qualification and partial S screens.
No cloud or portal readback was made for this report.

**Start here (October 14, 07:50 Berlin):** [handoff: coverage is the lever](docs/research/2026-10-14-handoff.md).
Submission 540 = L (attributed) is current; LC16 −0.051 vs L at 4 h (stage 2 running); clean-room rewrite under
equivalence test; donor factory running. Deadline Fri 16 Oct 13:59:59 Berlin.
Previous: [overview: where we stand](docs/research/2026-10-13-overview.md).
C2 −0.309 on the Round 3 cases (≈3rd); H rejected, J null; candidates L (library harvest), R (LR ramp-in
at handover) and K-share under predeclared rules; bench/fork5 diagnostics; freeze Oct 14 12:00.
Previous: [handoff: from capture to depth](docs/research/2026-10-12-handoff-fable.md).

October 12, **14:19 Berlin**: **candidate C uploaded as Codabench submission 509** with explicit user approval. Portal account `s_boehler`, file `learn2design-submission-C.zip`, SHA-256 `67f27c9def9f0e247ef051d476f829b944f4247f3ecf713d21e07ac1f54381a7`. Portal status **Submitting** after reload; no official score yet. Static validator rerun: VALID, 0 warnings. Current manifest updated; 449 preserved in `submissions/history/submission-449.json`. C2/E/F campaign decisions remain separate.

October 11, **14:30 Berlin** (Fable thread): **three launches into free capacity, no upload.**
(1) Second optimizer seed 2026101202 for the paired fresh-7 cohort (`default_rng(20261012)`):
v2 `fr2v2s2-863cd412` (2956444–2956450) and MAL5-new `fr2m5s2-9ad6df23` (2956452–2956458),
ends ≈16:20–17:50. (2) **8 h asymptote measurement** on the ten official Round 3 seed pairs,
budget 28,800 s: MAL5-new `m5r3long-708ba2f0` (2956642–2956651, ends ≈22:40) and v2
`sf2r3long-77f58bb6` (queued behind the 15:40 slots). Decision rule: 8 h means ≤ −0.45 →
our class reaches rank-1 depth given time, work on lock time/capture; ≈ −0.3 → class ceiling
binds. Official CSVs show our Round 3 package made 128k–147k evaluations on the H100 versus
120k–135k for MAL5-new on A100: the official clock is only ≈10% faster, so A100 results
transfer almost directly and the 8 h runs are not an H100 proxy. Offline physics on the
deepest design (T460626202, −0.566): a grid-wide coupled multi-cavity network (two 3.49 MW
4 km legs joined through a circulator, pumped via a 0.69 MW leg, ~20 critical mirrors;
squeezers contribute nothing; light pair worth 0.16). Statistician review: G1 (capture) ≈0.08,
G1+G2 fixed ≈ −0.30…−0.34, class ceiling G3 ≈0.2 is the largest term; rank 1 saturates by 2 h.
Log: `.journal/day-review-20261011/fable-log.md`; reviews under
`.journal/day-review-20261011/review-fable/`. Submission 449 stays current.

October 11, **15:30 Berlin**: **two seeds on the official Round 3 cohort: v2 −0.248 vs MAL5-new
−0.170 (v2−MAL5 −0.079, SE 0.051, 7/10; rank 1 −0.540).** v2's second seed missed cases 2/5/10
(+0.06/−0.01/+0.12). [Table](.journal/day-review-20261011/paired-r3-two-seed-1530.md). Candidate
builds queued behind the 15:40 slots: fork2 penalty-continuation probes, candidate C
(library-majority admission; lock accounting shows 35/59 library-origin slots lock vs 3/218
corpus and 2/114 native), candidates A (audition cap 1800 s) and B (A + later selection +
post-lock LR cut) on a committed 25-topology cohort with frozen MAL5-new baselines. Physics
review: deep designs are series-arm circulator interferometers; a third arm in series is the
plausible 0.2–0.3 lever; injected squeezing is dead for this class (20 dB changes <1e-6).
Submission 449 stays current. 16:00: one v2 8 h job (R3 case 3, 2956684) was cancelled at release by an srun transport
error; the human authorized a single replacement (`sf2r3l03r`), failed attempt preserved.

October 11, **16:35 Berlin**: **candidate C (library-majority admission) passes its screen gate
early.** On Round 3 cases 1–3 (2100 s) admission finished in 943–1022 s with 14 library slots
(MAL5-new: 1593–3605 s, ≈2 library slots) and two of three screens were below 0 at 35 min
(MAL5-new lock-by-35 rate ≈0.2). C's 25-topology stage 1 is dispatched behind A and B.
fork2 (penalty-continuation probes, 16 × 2100 s) is dispatched after a passing CPU smoke.
Offline negatives today: arm-count census (depth does not track the number of 3.5 MW arms,
n=75), detuned output-cavity readout scans on the deep and on the case 9 design, low-frequency
reweighting continuation. Fresh-7 cohort seed 1: v2 − MAL5-new −0.127 (6/7). Log:
`.journal/day-review-20261011/fable-log.md`. Submission 449 stays current.

October 11, **17:10 Berlin**: **candidate C screen complete: below 0 at 35 min on 5/8 cases
versus 2/8 for MAL5-new on identical seeds; better on 8/8 (means +0.02 vs +0.23).** Admission
15–17 min with 14 library slots in every run. Kill-gate evidence only; C's 25-topology 4 h
stage 1 is queued (behind A/B by age priority). Submission 449 stays current.

October 11, **17:35 Berlin**: **fresh-7 outcome-blind cohort with two seeds: v2 −0.237 vs
MAL5-new −0.098 (Δ −0.126, SE 0.085, 5/7).** Together with the two-seed Round 3 contrast
(−0.079, SE 0.051) the pooled two-seed estimate over 17 topologies is ≈ −0.10 for v2, so by
the predeclared rule v2 is the current safety-net candidate (not uploaded; validator run
pending; human approval required). Submission 449 stays current.

October 11, **22:35 Berlin**: **8 h asymptote measured: MAL5-new on the ten official Round 3
seed pairs reaches −0.234 at 8 h (−0.142 at its 4 h mark; two-seed 4 h baseline −0.170; rank 1
−0.540).** More time deepens already-locked runs (case 2 → −0.655, beating rank 1 there) and
does nothing on the never-locking cases 4/8/9. The ceiling is basin discovery on hard
topologies, not budget. v2 8 h (9 cases) ends ≈23:40. Submission 449 stays current.

October 11, **23:55 Berlin**: **v2 8 h asymptote (9/10 R3 cases): −0.363 at 8 h versus −0.227
at its 4 h mark (rank 1 −0.534 on the same cases); cases 2 and 6 beat rank 1 (−0.556, −0.619).**
Stuck runs locked late (case 1 −0.065 → −0.498), so for v2 the 4 h ceiling is capture rate
(chain-hours in the search state), not refinement. Overnight: C stage 1 (25 × 4 h, readout
≈08:00), B (≈03:45), fork2 re-run (≈04:45), case-3 replacement (≈07:40). Submission 449 stays
current; v2 remains the fallback candidate.

October 12, **03:55 Berlin**: **A and B stage 1 complete on the committed 25-topology cohort: both ≈
MAL5-new (A −0.030 ± 0.020, B −0.014 ± 0.022 vs paired MAL5-new; both ≈ +0.10 behind v2).** fork2
penalty-continuation probes negative at both states (no new locks). C stage 1 (25 running) reads
≈06:00; C2 screen (library 166 → 203) running. Submission 449 stays current; v2 remains the fallback.

October 12, **07:25 Berlin**: **candidate C (library-majority admission) passes stage 1: −0.157
versus paired MAL5-new over 25 committed topologies (SE 0.038, 21/25; fresh 15: −0.150, 12/15) and
−0.033 versus v2 (13/25).** C mean −0.241; Round 3 ten-case mean −0.282 (rank 1 −0.540). Stage 2
(second seed on 17 paired contexts + 8 new outcome-blind topologies with MAL5-new controls) is
launching; C2 (library 203) stage 1 reads ≈08:30. A and B were null; fork2 negative; D screen 3/8.
No upload yet; C is the leading candidate, v2 the fallback. Submission 449 stays current.

October 12, **07:45 Berlin**: submission preparation started with the human's approval: upstream
validator fetched; static checks VALID with 0 warnings for candidate C, C2, v2 and 449; C's package
form matches the organizer-requested regular module (same form as 449). Draft manifest at
`submissions/candidate-C-20261012/`. C stage 2 (33 jobs) running, readout ≈13:30; upload needs
explicit approval. Submission 449 stays current.

October 12, **13:15 Berlin**: **candidate C meets the predeclared ship rule.** Stage 2 alone (25 pairs:
second seeds on 17 contexts + 8 new outcome-blind topologies) gives C − MAL5-new −0.106 (SE 0.046,
t −2.31, one-sided p ≈ 0.015; sign test 18/25, p ≈ 0.022); pooled over 50 pairs ≈ −0.13. C − v2
−0.033 (stage 1, 25) and −0.055 (stage 2, 17). Stage-2 mean −0.284 (new 8: −0.301 vs MAL5-new
−0.182). C2 (C + library 203) stage 2 reads ≈17:30 and decides the package; candidates E/F (depth
within 4 h) run stage 1 tonight. Upload needs explicit approval; submission 449 stays current.

**New thread start here (October 11, 11:40 Berlin):** [handoff for review and next
breakthrough](docs/research/2026-10-11-handoff-fable.md): the challenge, competition and
bound, what moved the score, the last 24 h of experiments, live runs (34/36 GPUs) with free
slots at 12:35/13:30/14:20/15:40, and the launch/retain/readout tooling.

**October 8 full overview:** [25-page chart report](output/pdf/Learn2Design-overview-20261008-full.pdf)
and [evidence summary](docs/research/overview-20261008-full.md), frozen at 20:06 Berlin
in the annotated October 5 design. Includes 209 recent four-hour endpoints, 89 added
since the [morning report](docs/research/overview-20261008-morning.md), full case panels,
historical raw, official rounds, diagnostics and a searchable file inventory.
MAL gains −0.197432 over 12 first-seed contexts (11/12 better); the newly sampled
panels 2–3 gain −0.232615 (7/8). MA gains −0.073244 on 12 topologies × two seeds,
but −0.084533 on MAL's identical 12 seed contexts (9/12): this corrects the 19:15
summary's seed-count comparison. PTC2's complete fresh panel loses +0.011453.
No x9 final is locally retained. No cloud or portal readback was made. Submission
449 stays current. The [01:03 report](docs/research/overview-20261008.md) and morning
snapshot preserve their earlier cutoffs.

**New thread start here (October 8, ~21:50):** [handoff: MAL lead, x9 running](docs/research/2026-10-08-handoff-mal.md),
then [first principles](docs/research/2026-10-08-first-principles.md). Earlier: [handoff: from borrowing donor basins to generating
structures](docs/research/2026-10-08-handoff-structure-generation.md) (October 8,
09:30 Berlin; includes the prompt). Previous: [geometry handoff](docs/research/2026-10-07-handoff-geometry.md).
Measured mid190 gap at tip `402217f3`: N plateau ≈ +0.45 vs case-6 ≈ −0.57
(gap ≈ 1.02) — [basin package](docs/research/basin-gap-20261007/README.md).

October 8, ~09:45 Berlin: MA official-seed Round 3 panel complete vs fresh exact 449:
−0.233 over 8 cases (6/8 better, leave-one-out −0.29 to −0.17; case 4 −0.467, case 1
+0.099 against a lucky 449 control 0.090); absolute A100 mean MA −0.032 vs 449 +0.202.
Decision gate unchanged: MA on fresh panel 1 (x2, ~11:20). Handoff for the next thread:
[structure generation](docs/research/2026-10-08-handoff-structure-generation.md).

October 10, **22:40 Berlin**: **all60 registered four-hour science workers
completed0:0; no workers remain running or queued in these two deployments.**
The last24 corrected C/R/CR workers ended22:33:15–22:36:32. All30 original
endpoints and six early corrected endpoints validate. Complete raw histories
for the last24 are being downloaded and checked in one owned local retainer;
full C/R/CR performance remains pending. Keep Claude’s separate gap-fill
diagnostics outside this four-hour panel. Submission449 stays current.
[Terminal accounting and retention](docs/research/review-20261010/first-wave-closure.md).

October 11, **11:25 Berlin**: **v2 is not a robust breakthrough: pooled over 26 topologies
it is −0.036 versus MAL5-new (SE 0.052; median −0.099; 16/26 better).** Confirmation jobs
2955537–2955548 all COMPLETED0:0 with matching hashes. Eight outcome-blind new topologies:
v2 −0.103 versus MAL5-new −0.038 (−0.065, 5/8, SE 0.055). Four further primaries: +0.188
(1/4; T63579780 +0.198 versus −0.382). By cohort: Round 3 −0.112 (vs two-seed MAL5-new,
7/10), new topologies −0.065 (5/8), primaries +0.087 (4/8). The 08:15 −0.169 was inflated
by MAL5-new's weak first Round 3 seed. v2's second Round 3 seed (~12:35) and seven paired
new topologies (~14:20) remain. No submission change is supported.

October 11, **10:08 Berlin**: **correction: against a two-seed MAL5-new baseline, v2's
Round 3 gain shrinks to −0.112 (7/10, SE 0.057).** The MAL5-new second seed (2955314–
2955323, all COMPLETED0:0, hashes match) averages −0.227 versus −0.113 for seed 1; case 2
alone moves +0.298 → −0.440. Per-case seed noise SD ≈0.17. Two-seed MAL5-new mean −0.170;
v2 seed 1 −0.282. v2's second seed ends ~12:35. v3 screens (dataset donors) were equal or
worse than v2 on Round 3 cases 2–5 at 30 min; v3 is dropped. Paired v2/MAL5-new runs on
seven new topologies from `default_rng(20261012)` (fr2v2-3383fba6, fr2m5-9ca44b1e) end ~14:20.

October 11, **08:37 Berlin**: v2 second optimizer seed (official +1000003) runs 4 h on
all ten Round 3 cases (sf2seed2-a9408528, ends ~12:35), pairing with the MAL5-new second
seed (ends ~10:05). SPRINGFIRST v3 (5f3b8df9…, dataset donors 7–9 characters away plus
library and constructed families) screens 2100 s on Round 3 cases 2–5 (sf3screen-643f6c63).

October 11, **08:15 Berlin**: **SPRINGFIRST v2 beats MAL5-new by −0.169 at 4 h on the
ten official Round 3 cases (7/10 better).** Jobs 2955163–2955172 and 2955175–2955178 all
COMPLETED0:0 with matching hashes. Round 3 means at 15/30/60/120/180/240 min: v2
+0.391/+0.190/−0.045/−0.184/−0.239/**−0.282**; MAL5-new +0.833/+0.286/+0.198/−0.024/
−0.075/−0.113; rank 1 −0.54, rank 2 −0.44, rank 3 −0.238 at 4 h. Per case: median −0.127,
one-case-omission −0.205 to −0.097, SE 0.089 (one seed each); case 2 swings +0.298 → −0.523.
v2 loses on cases 1, 4, 5 (+0.07 to +0.16). Every survivor kept its protected motif; the
library-routed family produced the best chain on 8/10. Four primaries: −0.014 versus
MAL5-new (3/4). Confirmation on eight fresh topologies plus four primaries (2955537–
2955548) ends ~11:20; the MAL5-new second seed on Round 3 ends ~10:05. A100, not H100.
[Paired readout](.journal/day-review-20261011/paired-4h-0815.md). No upload.

October 11, **07:20 Berlin**: **squeeze-on probe negative; SPRINGFIRST v2 screens lead
early.** Twelve 2100 s probes (2955437–2955448, all COMPLETED0:0) scanned opening each
squeezer, db and angle on finished MAL5-new designs (ten Round 3 cases, two primaries),
then ran 800 Adam steps beside an unmodified control: best squeeze variant minus control
mean −0.0016 (−0.0115 to +0.0025), better by >0.01 on 1/12. Sealed ports are dark or sealed
by core mirrors; squeezing does not explain rank 2's 120–180 min drop for these designs.
v2's nine screens (2955041–2955049) lead v1 on 6/9 and average +0.10 at 30 min on Round 3
cases 1–5 (v1 +0.27, MAL5-new +0.26, rank 1 −0.14); its 4 h runs end ~08:10.

October 11, **06:00 Berlin**: **SPRINGFIRST v1 four-hour result is negative.** All 16
runs (2954993–2955008) COMPLETED0:0 with matching hashes. On the ten Round 3 cases v1
means +0.538/+0.289/+0.171/+0.102/+0.043/−0.002 at 15/30/60/120/180/240 min versus
MAL5-new +0.833/+0.286/+0.198/−0.024/−0.075/−0.113: an early lead that is gone by 30 min
and a 4 h loss of +0.111 (4/10 better). Six primaries: +0.032 versus tonight's MAL5-new
(3/6). Random wiring around a constructed spring does not reach good basins. v2 (14 runs)
ends ~08:10. A squeeze-on probe is being built: rank 2 drops ~0.27 between 120 and 180 min
on 10/10 cases, motif-less designs gain 0.32–0.34 from squeezing, and deep designs use none.
MAL5-new second optimizer seed (official +1000003) runs on the Round 3 cases
(2955314–2955323). [Paired readout](.journal/day-review-20261011/paired-4h-0610.md).

October 11, **04:07 Berlin**: **same-cohort gap measured: MAL5-new −0.113 versus
rank 1 −0.540 on the ten official Round 3 topology/optimizer seed pairs** (A100, 4 h,
jobs 2954746–2954755, all COMPLETED0:0 with matching result hashes; full-history
retention running). Means at 15/30/60/120/180/240 min: MAL5-new +0.83/+0.29/+0.20/
−0.02/−0.08/−0.11; rank 1 −0.08/−0.24/−0.35/−0.49/−0.51/−0.54; rank 2 +0.11/+0.05/
−0.05/−0.13/−0.40/−0.44; our official Round 3 entry +0.50/+0.45/+0.39/+0.31/+0.22/
+0.18. MAL5-new improves our entry by ≈0.29 on identical cases (about rank 6–7 on
that board) but loses to rank 1 on 9/10 and to rank 2 on 10/10; our old entry still
beats it on 3/10 cases. Caveats: A100 not H100; libraries hold
R3-derived designs for other topologies. Eight new-topology controls average −0.039.
[Paired readout script](.journal/day-review-20261011/paired_4h_readout.py).
SPRINGFIRST v2 (protected motif, library-routed half; 74347fa4…) now runs 4 h on all
ten Round 3 cases (2955163–2955172) and four primaries (2955175–2955178).

October 11, **01:53 Berlin**: **ground-up SPRINGFIRST constructor screened; 16
four-hour runs launched.** v1 (`run_data/day-review-20261011/springfirst/package.zip`,
3401e6c0…) builds motif-containing skeletons from the topology string and skips the
audition. Its eight completed 2100 s screens beat our Round 3 entry on 5/5 official
cases at 15 and 30 min and beat MAL5-new at 15 min on all three primaries tested, but
trail rank 1 by about 0.3–0.6 at 30 min; many survivors lose the constructed motif.
The motif-injection probes (six jobs) were negative: injected finished designs end
slightly worse than their own controls after 950 steps. Jobs 2954993–2955008 run v1
for 4 h on all ten Round 3 cases (paired with wave-1 MAL5-new on identical seeds) and
six primaries (paired with existing MAL5-new endpoints); endpoints ~06:05. A v2 with
protected motif coordinates and library-based skeletons is being built.
[Screen readout](.journal/day-review-20261011/springfirst/screen-readout.md).

October 11, **01:25 Berlin**: **fork kill gates complete: all three descent operators
fail.** 24 jobs (2954825–2954848) COMPLETED0:0, each running control, re-lock
(tunings/powers/squeezing only for 100 steps), tuning steps ×0.1 and early cooldown
for 280 steps from identical retained MAL5-new chain states at audition end, +40 min
and 120 min on the primary eight. No operator lowers the median chain by ≥0.10 on any
topology at any time point; mean effects are −0.03 to +0.013. The +0.4 plateau is
not a step-size or annealing artifact. [Readout](.journal/day-review-20261011/forks/fork-readout.md).
The eight 8 h runs 2954756–2954763 were cancelled at 01:01 on the human's explicit
authorization to free slots for the ground-up SPRINGFIRST constructor; its nine 2100 s
screens (2954925–2954933) and six motif-injection probes (2954917–2954923) run.

October 11, **00:35 Berlin**: **all 60 daytime four-hour endpoints now validate**,
including all 30 corrected C/R/CR science runs (retainer restarted 22:48 after the
earlier one stopped mid-download; ownership in `qualification-repair/retention-active-2249.json`).
Primary means are unchanged: CR −0.1825, MAL5-new −0.1750, MAL4-old −0.1531,
R −0.1504, L −0.1442, C −0.1167. C/CR admitted 0/240 block children and L's
repairs were never admitted. The C−MAL4-old near-replicate implies run noise
≈0.10, so an 8-topology panel resolves only ≈0.135; no policy contrast is
resolved. [Panel review](https://claude.ai/artifact/Wj9H9gJtcER1MSGMAV7QoV),
[explainer](https://claude.ai/artifact/AfF3DPgbHeQBvLZS7DMdAf). 24 fork-test jobs
(2954825–2954848) run operator kill gates from identical retained chain states.

October 10, **23:55 Berlin**: **block wave 1 RUNS: 26 unchanged MAL5-new science
jobs** (ZIP 44b6bd48…), human-approved launch of the [October 11 block plan](docs/research/review-20261010/overnight-block-20261011.md).
Ten use the official Round 3 topology/optimizer seed pairs (4 h; same-cohort gap to
rank 1), eight repeat the primary panel at 2026101001 with an 8 h budget (value of
compute), eight use new topologies from `default_rng(20261011)` (4 h controls).
Jobs 2954746–2954771 started 23:55; infra gate 2954739 COMPLETED0:0. Deployment
copy admits 28,800 s science and releases without a qualification gate. Earlier a
raw-callable probe (2954688–2954691) measured no throughput gain: logged and raw
batch-8 paths both 8.3–9.2 evaluations/s, batch ≥16 out of memory on A100.
No upload; submission449 stays current. [Launch receipt](.journal/day-review-20261011/wave1/LAUNCH.json).

October 10, **22:34 Berlin**: **all11 gap-fill diagnostics are retained and
hash-verified; preregistered readout complete.** Slurm: jobs01–02 COMPLETED0:0
with qualified frozen verdicts. Jobs03–11 are FAILED1:0, after `status: success`
payloads with full histories. Their in-allocation verifier hard-codes the
engineering seeds, so it rejected all other contexts. A separate local diagnostic
skips only that assertion and requires the registered seeds. All11 pass, and the
controls reproduce their frozen verdicts. R1: the union re-admits predicted
old-only entries on6/6 contexts. R2: all three rungs finish under1800 s on all10
union runs; T375 takes1780/1784 s. R3: both new packages run end-to-end.
R4: the exact ordered list differs, but the 2100 s MAL4-old admitted set equals
the four-hour set on T1171731913 (16/16). Preregistered decision:
`coverage_restored`; union four-hour arms test a live mechanism. No endpoint
inference. The24 corrected science exports remain due ~22:34–22:40. Submission449
stays current. [Results, failure cause and receipts](docs/research/review-20261010/gap-fill-diagnostics.md).

October 10, **21:38 Berlin**: **gap-fill diagnostics RUN on the11 free GPU
slots** while the24 corrected C/R/CR science workers finish. Human request
~21:12 (Cowork handoff, "De-risk Option A"). Fresh deployment
`day-review-20261010-gapfill-82d36382`: worker repo byte-identical to
corrected-99c758f6; only its validator copy registers MAL4-union216/MAL5-old.
Infra gate2954558 COMPLETED0:0, zero Objective calls. Eleven2100-scored-second
qualification-kind jobs2954562–2954564 and2954566–2954573 all actually started
21:37:09 (cutoff22:15) and pass runtime admission; ends expected ~22:15–22:20.
Job12 (MAL4-old T321114008) stays unsubmitted: no slot under the36 cap
(24 science +1 other-thread pending CPU job2953807). No existing job touched.
These are audition/engineering diagnostics for Option A (preregistered R1–R4),
not four-hour evidence. Submission449 stays current.
[Portfolio, predictions and launch receipt](.journal/day-review-20261010/gap-fill/LAUNCH.json).

October 10, **20:55 Berlin**: **all30 original four-hour science endpoints now
validate**, including24 primary arms and six separate optimizer repeats. The
original retainer finished0; its former active ownership guard is historical.
Both deployments revalidate exact source/registration identities. The24 later
corrected C/R/CR workers remain RUN healthy, none queued; estimated exports
22:34–22:40 plus overhead. Six early corrected science endpoints remain validated.
On the two repeated topologies at optimizer2026101002, mean loss is MAL4-old
−0.09768033, MAL5-new−0.11262778, L−0.13875778. L beats MAL5-new on both repeats;
this differs from the eight-topology primary ordering and does not establish
broader superiority. Keep repeat and primary means separate. Submission449 stays
current. [Complete original retention and separate repeats](docs/research/review-20261010/first-wave-closure.md).

October 10, **20:40 Berlin**: **the full eight-topology MAL4-old/MAL5-new/L
primary comparison now validates** from all24 retained four-hour histories.
Mean loss: MAL5-new−0.17495566, MAL4-old−0.15313193, L−0.14422969.
MAL5-new gains−0.02182374 against MAL4-old,5/8better, but one-topology omission
can reverse that small mean. L loses+0.03072598 against MAL5-new,2/8better;
all omission means favor MAL5-new. Two optimizer repeats remain separate and
their raw retention is incomplete. All six early corrected C/CR endpoints
validate;24 later corrected workers RUN healthy, none queued, estimated exports
22:34–22:40 plus overhead. No full C/R/CR comparison yet. Submission449 stays
current. [Validated panel, paired differences and limits](docs/research/review-20261010/first-primary-results.md).

October 10, **20:25 Berlin**: **all six early corrected C/CR four-hour endpoints
validate from complete retained histories**. Their read-only retainer finished
successfully; exact closures preserve source, package, runtime and seed identity.
All24 later corrected workers RUN, none queued, with healthy controllers; exports
remain estimated22:34–22:40 plus overhead. The original wave has23 validated
histories and its existing download continues. The eight-topology comparison is
not yet complete; the two optimizer repeats remain separate. Submission449 stays
current. [Validated early-six receipts](docs/research/review-20261010/first-wave-closure.md).

October 10, **19:40 Berlin**: **six early corrected C/CR science workers
completed0:0;24 corrected workers RUN, none queued**. Their exact terminal
exports match registrations; full-history verification is now active in a
separate corrected cache. All24 remaining controllers validate. The original
wave remains30 completed;15 full histories already validate and its existing
read-only download continues. Comparative performance remains pending until
matched raw validation. The later24 endpoints remain estimated22:34–22:40 plus
overhead. [Terminal evidence and independent retention](docs/research/review-20261010/first-wave-closure.md).

October 10, **18:34 Berlin**: **30 original daytime science workers completed0:0;
all30 corrected C/R/CR science workers RUN, none queued**. Original result exports
match registered identities; full raw histories are being fetched and verified,
so comparative four-hour performance is not yet validated. Original terminal
times18:28:10–18:32:54 freed capacity; the24 later replacements actually started
18:28:31–18:31:01 and pass runtime. All30 active controllers validate. Six early
replacement endpoints are expected around19:35–19:40; later24 around22:34–22:40
plus overhead. Full budgets remain exact. The read-only local retainer is active;
future monitors must check its exact ownership before duplicating downloads.
[Exact completions, timetable and retention](docs/research/review-20261010/first-wave-closure.md).

October 10, **17:36 Berlin**: SSH access is restored. **36 experiments RUN and24
are eligible PENDING**, all waiting for `QOSMaxJobsPerUserLimit`; none remain
held. The30 healthy original experiments continue. Fresh C/R/CR qualifications
2953849/2953850/2953851 completed0:0 at15:29:59/15:30:00/15:30:51; retained raw
histories and semantic checks validate all three. All30 fresh replacement release
proofs match frozen sources, packages and qualification identities. Three C and
three CR replacements actually started15:30:23–15:32:53 and pass allocated
runtime. All60 active controllers match their registered owner/commands. No new
four-hour endpoint yet. Estimated endpoints: original30 around18:23–18:30;
running replacements around19:30–19:40, remaining24 around22:30 or later if
allocation begins after the first wave. Full budgets remain unchanged; later
starts are authorized. [Verified resumption and exact timetable](docs/research/review-20261010/corrected-cr-qualification-launch.md).

October 10, **15:29 Berlin**, before reauthentication: live observation was blocked
by SSH `Permission denied (keyboard-interactive)`. The last verified live state
is15:14 Berlin:30 existing science RUN, three fresh qualifications RUN and30
fresh science held; all63 active controllers validate. Authentication loss does
not terminate the detached clients or their pre-authorized release checks.
Qualification/completion state was unknown until the17:36 live readback above.
[Exact access failure and retained cutoffs](.journal/day-review-20261010/individual-dispatch/access-expiry-1529.json).

October 10, **14:56 Berlin**: **30 existing experiments RUN and all30 corrected
C/R/CR replacements are admitted, held behind fresh qualifications**. C2953849
and CR2953850 and R2953851 RUN with passing allocated runtime.
Fresh infra2953846 validates COMPLETED0:0. All33 new numeric
registrations and controller owner/commands validate. The correction passes all
three retained histories and2381 tests. No fresh qualification has completed yet.
Numerical packages/seeds/four-hour budgets are unchanged. The human authorized
later science starts for these30 replacements; they have no actual-start cutoff
and may finish after the21:00 review. Original failures and zero-evaluation
closures remain. [Corrected source, registrations and timetable](docs/research/review-20261010/corrected-cr-qualification-launch.md).

October 10, **14:31 Berlin**, before correction deployment: **30 new four-hour experiments RUN; none queued**.
All20 MAL4-old/MAL5-new controls and ten L arms run.29 actual allocations began
14:23:19–14:23:49; the final L request2953769 began14:27:50. L and both controls
have validated successful semantic qualifications. C/R/CR qualifications failed
their frozen trace check after successful optimization; their30 held science
requests closed unreleased with zero Objective calls. A local exact-history
replay proves a verifier bug: repeated batches matched to earlier occurrences
instead of their next ordered occurrence. All remaining checks pass under a
local diagnostic matcher; original FAILED outcomes remain unchanged. All30
active controllers have verified ownership/commands. No four-hour endpoint yet.
[Qualification failures, proven cause and retained evidence](docs/research/review-20261010/qualification-order-failure.md).

All60 experiments had numeric admission by13:43. Qualification IDs2953703–
2953708;60 science IDs2953709–2953769 **excluding2953758**. Infrastructure
gate2953697 completed0:0. The first individual gate2953668 failed our batch-only
GPU-variable check before CUDA; a fresh step-aware source fixes that check.
All66 detached controllers match their exact registered user/command and survive
SSH logout. The human explicitly accepted logout survival; login-host restart
survival is unqualified. SSH authentication is restored. The earlier seven
pre-ack sbatch I/O failures and V5 local failure remain preserved.

All six qualifications are terminal. Healthy four-hour endpoints are estimated
around18:23–18:28 plus initialization/export overhead. The monitor cannot patch
frozen gates or retry failed
requests. The later explicitly authorized fresh replacements are recorded above.
Normal Slurm policy allows36 concurrent jobs/GPUs and300 submitted; no own
four-lane restriction. The original deployment had16:15 zero-evaluation skips;
the separately authorized corrected replacements have no actual-start cutoff.
The portfolio is40 new C/R/CR/L methods plus20 MAL4-old/MAL5-new controls,
eight fresh topologies plus two separately reported optimizer repeats.
[Actual registrations, source fix and timetable](docs/research/review-20261010/individual-srun-launch.md).

At13:18 Berlin all original long workers also validate complete. Twelve-hour
2951817/2951818 endpoints are−0.3572605024 and−0.2414330879, separate from
eight-hour diagnostics and four-hour science. Original95 now81complete/
14worker failures/0running/0queued; all14 replacements and CPU3manager close.
All88 four-hour endpoints validate;21 original controller timeouts remain real
failures beside distinct observer closures. Submission449 stays current.
[Final long diagnostics](docs/research/review-20261010/long-diagnostics.md).

The12:28 authentication expiry is historical; the human reauthenticated before
the new launch. [Preserved access failure](.journal/day-review-20261010/alternative-submission/access-expiry-1228.json).

October 10, **12:15 Berlin**: **interactive CPU execution succeeds, and interactive
GPU admission succeeds**. Fresh CPU job2953611 completes0:0 oncn057 with a
two-second payload and verified durable identity/result. One-A100 job2953612
is accepted and queued, then ends at the15-second allocation wait limit with no
allocated node or GPU execution. The client reports requested nodes busy;
terminal accounting is CANCELLED0:0. First interactive job2953609 reachedcn057
but failed our CPU-count assertion: Slurm allocated two CPUs for one requested.
That local probe failure is retained separately. These three numeric diagnostic
admissions narrow the seven pre-ack sbatch I/O failures to the batch path; they
do not establish its exact errno or qualify an unattended alternative launcher.
**All60 science jobs, six qualifications and manager remain unqueued.**
[Interactive-versus-batch evidence and exact registrations](.journal/day-review-20261010/alternative-submission/REPORT.md).

October 10, **11:55 Berlin**: **three authorized tiny scheduler tests also fail
before admission**, including two CPU-only requests and one single-GPU request.
Each requested one CPU,1GiB and one minute, with a two-second, zero-Objective
payload. A CPU variant explicitly exports three named, nonsecret settings.
All receive the same script/environment I/O rejection; exact nonce reconciliation
finds no queue/accounting matches or numeric job IDs. Own normal counters are
2/36 running jobs/GPUs and2/300 submitted jobs. Account normal has2/1225 running
jobs; exposed GPU/time-minute caps are unset. Lustre user quotas are unset;
group block use is about43% of its limit. Ancestor association rows are not
visible to this user, so hidden limits remain unverified. Five controller and
adapter modules match the previously successful recovery source exactly.
These checks find no exhausted visible quota or demonstrated local fix; they
do not establish a cluster-wide outage or the exact controller errno.
**All60 science jobs and six qualifications remain unqueued.** Seven actual
Slurm rejections are retained; V5 remains a separate pre-sbatch local failure.
[Own-side diagnosis and exact test receipts](.journal/day-review-20261010/our-side-diagnosis/REPORT.md).

October 10, **11:33 Berlin**: **the newly authorized deployment attempts still
fail before Slurm admission**. SSH remains authenticated. Fresh V4 and the
corrected V6 diagnostic both receive the same controller script/environment
I/O rejection, without numeric job IDs. V6 clears inherited environment and
explicitly supplies the eight required settings, making a launcher setting
unlikely. V5 stopped locally because the diagnostic omitted `WORK`; it never
called `sbatch`, and that failure is retained separately. Exact V4/V6 nonce
reconciliation finds no admitted jobs. All45 copied source bytes match the
previous frozen source; all104 focused control-plane tests pass. Controller
logs remain inaccessible through the current SSH setup; the exact failing
operation and errno require operator diagnosis. The updated support request
is prepared and unsent. **No qualification, manager or science job is queued**;
the60-row portfolio remains blocked/unreleased. Original long workers2951817/
2951818 continue independently. [Fresh attempts and diagnostic evidence](.journal/day-review-20261010/fresh-submission-diagnosis.md).

October 10, **09:37 Berlin**: **four new candidates are prepared; Slurm submission
is blocked by a controller I/O rejection**. The human authorized independent
Slurm admission, removed the four-lane limit, and prioritized information before
tonight. The frozen portfolio has60 four-hour jobs:40 C/R/CR/L new-method runs
and20 matched MAL4-old/MAL5-new controls. Eight fresh topologies form the primary
panel; two fixed topology repeats remain separate. Static validation passes;
no new package qualification or science job has been submitted. The failed
infrastructure attempt returned no numeric ID. The human approved one fresh V3
probe; it was also rejected with the same controller I/O error. Exact nonce
queue/accounting checks find no admitted job for either attempt. No new GPU
worker executed. Both failures and permanent nonce reservations remain preserved;
there was no automatic retry. At09:35 the exact frozen request passes Slurm's
validation-only mode and Bash syntax checks. Current submission environment has
no `SBATCH_*` overrides. Validation skips controller script/environment writes;
the actual controller error and errno require operator logs. This points to
controller persistence rather than an invalid resource request. No job was
submitted by validation. [Diagnosis and receipts](.journal/day-review-20261010/submission-diagnosis.md).
Local static checks and `make audit` pass,including2374 tests. Runtime source45
files remain frozen and verified; engineering/performance qualification is pending.
[Review, new mechanisms and exact schedule](docs/research/review-20261010/SYNTHESIS.md).

Both eight-hour diagnostic endpoints2951815/2951816 validate complete:
−0.3402191022 and+0.4109683832. All four long workers are now validated, as
reported above; changed-horizon schedules and checkpoints remain separate from
four-hour science. The existing21:00 review and read-only monitoring continue.
Submission449 stays current.
[Long diagnostic evidence](docs/research/review-20261010/long-diagnostics.md).

October 10, **06:39 Berlin**: **all14 replacements and their manager completed**.
Both primary comparisons validate: MAL4-v4−MAL4 is8/8,mean+0.0982133820 worse,
4/8better; all one-topology omission means favor MAL4. MAL5−v4 is16/16,
mean−0.0628828142,12/16better; panel8 improves while panel9 remains nearly tied.
Direct MAL5−MAL4 remains−0.0206646717 on8/8,6/8better,with omission-sign reversal.
Keep MAL4 recommendation; a gain over weaker v4 does not establish robust superiority.
MAL5−449 now complete16/16,mean−0.2696174791,14/16better,zero missing controls.
All88 four-hour science endpoints validate; parent failures and retry lineage retained.
Original95 remains77complete/4running/14worker failures;19 known controller
failures unchanged. Real controller/terminal receipts and14-child manager result
validate. Only four long workers remain RUNNING,nonequeued; no new failure or retry.
Submission449 stays current. Estimated results09:05 diagnostics,13:14–13:19
harvest Berlin,October10; long science remains separate from four-hour performance.
[Complete primary comparisons, lineage and reasoning](docs/research/2026-10-10-primary-comparisons-complete.md).

October 10, **05:17 Berlin**: **five registered replacements completed and validated**.
Three recovered panel8 v4 arms all beat MAL4; the library contrast now5/8,
mean+0.0620235005 worse,3/5better,three missing. Earlier two-survivor mean+0.3877
did not describe every case. MAL5−v4 now13/16,mean−0.0622226027,9/13better,
three missing; complete panel9 remains nearly tied. MAL5−449 unchanged13/16,
three missing failed controls. All79 four-hour science endpoints validate;
registered retries preserve parents/package/source/seeds/budget and are used once.
Original95:77complete/4running/14worker failures. Replacements:5complete/9running;
all four long workers and CPU-only manager run,nonequeued.19 known controller
timeouts unchanged,no new failure;four active original exclusions verified.
Keep MAL4 recommendation and submission449 pending complete primary evidence.
[First replacement results, provenance and remaining timetable](docs/research/2026-10-10-first-replacement-results.md).

October 10, **05:09 Berlin**: **all16 MAL5 science workers are complete**.
Complete panel9 MAL5−v4 gains only−0.0068875747,4/8better,zero missing arms;
one-topology omission can reverse the mean. Combined primary contrast10/16
gains−0.0755001769,6/10better,six failed v4 arms awaiting replacements.
The large gain on two available panel8 pairs must not stand in for the missing six.
MAL5−449 now13/16,mean−0.1945683983,11/13better,three failed controls awaiting
replacements. Primary library contrast remains2/8. All74 completed four-hour
science endpoints and17 separate observer closures validate. Original95:
77complete/4running/14worker failures,nonequeued. All14 replacements and four
long workers run;four active original exclusions verified.19 known controller
timeouts unchanged,no new failure. Keep MAL4 recommendation and submission449.
[Complete panel9 comparison and remaining timetable](docs/research/2026-10-10-mal5-panel9-complete.md).

October 10, **04:47 Berlin**: **MAL5 panel8 is complete versus matching MAL4/449**.
MAL5−MAL4 gains−0.0206646717,6/8better,zero missing/failed arms; omitting one
influential topology reverses the mean. MAL5−449 gains−0.1937527294,7/8better.
Two new MAL5-v4 wins bring that primary contrast to7/16,mean−0.0944902276,
5/7better,nine incomplete. Those two v4 controls previously lost badly to MAL4;
keep the direct comparison distinct from library/search attribution. Primary
v4-versus-MAL4 remains2/8. All71 completed four-hour endpoints and14 separate
observer closures validate. Original95:74complete/7running/14worker failures,
nonequeued. Three MAL5,all four long jobs and all14 replacements run;seven active
original exclusions verified.19 known controller timeouts unchanged,no new failure.
Keep MAL4 recommendation and submission449 while the primary cohorts resolve.
[Complete panel8 comparison and seven primary pairs](docs/research/2026-10-10-mal5-panel8-complete.md).

October 10, **04:32 Berlin**: both eight-hour diagnostic controllers2951815/
2951816 reached their terminal-wait deadlines; their original GPU workers remain
RUNNING on cn208/cn221, estimated finishes around09:05. No new worker failure or
scientific result. Exact failed outcomes and pretimeout witnesses are retained;
premature accounting closures are rejected.19 controller timeouts now comprise
17 x15 and two x16;12 affected x15 workers have validated separate closures.
Both harvest controllers still have no observed failure. Original95 remains
72complete/9running/14worker failures; all14 replacements run,nonequeued.
Nine active original exclusions verified. MAL5-v4 remains5/16; keep MAL4
recommendation and submission449.
[Diagnostic controller failures and separate worker validation](docs/research/2026-10-10-controller-wait-timeouts.md#eight-hour-diagnostic-controllers0432-berlin).

October 10, **03:47 Berlin**: **MAL5-versus-MAL4-v4 now5/16 matched pairs**:
mean+0.0076939158 worse,3/5 better,11 incomplete. New loss+0.1594512721 and
gain−0.0379653414 both use five extra audition batches, costing about32minutes
more search without better rounded audition merit. Expanded search has no
consistent endpoint benefit yet. All five pairs belong to panel9; primary
v4-versus-MAL4 remains2/8, with six missing replacement endpoints. All69 completed
science endpoints validate, including12 separate observer closures after known
controller timeouts. Original95:72 complete/9 running/14 failed,none queued.
Five MAL5,all four long jobs and all14 replacements run. Nine active original
exclusions and unchanged CUDA admission receipts verified; no new failures.
Keep MAL4 recommendation and submission449.
[Five matched pairs, search cost and running timetable](docs/research/2026-10-10-mal5-five-pairs.md).

October 10, **03:02 Berlin**: **MAL5-versus-MAL4-v4 now3/16 matched pairs**:
mean−0.0276721173,2/3 better,13 incomplete. New gains−0.0496213681 and
−0.0796078128 both come from runs with zero extra audition batches; they do not
establish a benefit from expanded search. All three pairs are on panel9; their
exact449 controls await running replacements. Primary v4-versus-MAL4 remains2/8;
the separate panel9 v4-versus449 reference remains5/8. All67 completed science
endpoints validate, including ten separate observer closures after known controller
timeouts; failures remain explicit. Original95:70 complete/11 running/14 failed,
none queued. Seven MAL5,all four long jobs and all14 replacements run; successful
CUDA admissions and11 active original exclusions verified. No new failure. Keep
MAL4 recommendation and submission449.
[Three matched pairs, branch attribution and timetable](docs/research/2026-10-10-mal5-three-pairs.md).

October 10, **02:17 Berlin**: **first MAL5-versus-MAL4-v4 result validated**:
T1032896791@20261015 loses+0.0462128291 (MAL5+0.2278231434, v4+0.1816103144).
One of16 comparisons is complete;15 remain missing/running. All eight original
panel9 v4 arms now complete; five matched exact449 pairs gain−0.2014566193,
3/5 better, with three failed controls awaiting registered replacements. This
different control cannot resolve panel8's2/8 v4-versus-MAL4 warning. Jobs2951790
and2951791 completed0:0 after their known controller timeouts: separate read-only
observer accounting closures and full curve/budget checks pass; controller failures
remain explicit. All59 completed four-hour science endpoints validate. Original95:
62 complete/19 running/14 failed,none queued. Fifteen MAL5 and all four long jobs
run; seven replacements run with successful CUDA admission,seven queue; CPU3
manager runs. All19 active original exclusions verified. No new failure; keep
MAL4 recommendation and submission449.
[First MAL5 comparison, missing batch history and timetable](docs/research/2026-10-10-first-mal5-comparison.md).

October 10, **01:47 Berlin**: **17 original x15 controllers reached their12-hour
terminal-accounting waiting deadline**, but all17 exact Slurm workers still run:
last MAL4-v4 job2951790 and all16 MAL5 jobs2951791–2951806. Queue residence consumed
the controller wait; no new worker failure or cancellation is observed. Preserve
the failed controller outcomes. Local read-only validation now retains pretimeout
identities and can close eventual completed0:0 worker accounting separately, with
full result/curve checks and explicit controller failure. No timed-out worker has
completed yet. Five replacements run with successful CUDA admission; nine remain
queued. All four long workers run. Original95:60 complete/21 running/14 failed,
none queued;21 active original exclusions verified. MAL4 recommendation and
submission449 remain current.
[Cause, retained failures and observation checks](docs/research/2026-10-10-controller-wait-timeouts.md).

October 10, **01:02 Berlin**: fresh panel9 has its first **2/8 matched MAL4-v4
versus exact449** comparisons: −0.4588007455 (T1963535913) and +0.0174339691
(T22491953), mean **−0.2206833882**, 1/2 better. Six pairs remain incomplete:
three control originals failed with replacements queued; three v4 arms still run.
This comparison does not isolate library benefit or resolve panel8's v4-versus-MAL4
warning. MAL5 remains0/16 completed pairs; all16 workers now run. Both eight-hour
diagnostics also run, separately from four-hour performance. Original95 counts:
58 complete/21 running/14 failed/two queued; no new failures. All14 replacements
remain queued; CPU-only manager2952629 runs;23 active original exclusions verified.
Keep MAL4 recommendation and submission449.
[Matched endpoints and missing-arm accounting](docs/research/2026-10-10-v4-panel9-partial.md).

October 9, **22:32 Berlin**: the first **2/8 matched MAL4-v4 versus MAL4**
panel-8 contexts are validated. Both lose: **+0.3821583402** (T321114008) and
**+0.3931899531** (T375474331), mean **+0.3876741466**. Six v4 arms remain
missing after cn213 failures, with registered replacements queued. This partial,
availability-selected cohort warns against assuming library enlargement helps;
it does not decide the full panel. All five surviving original v4 workers completed;
three panel-7 references stay separate. MAL5-versus-v4 remains 0/16 pairs.
Original counts: 48 complete/20 running/14 failed/13 queued; no new failure.
All 14 replacements queued, CPU-only manager2952629 running, 33 active original
exclusions verified. Keep MAL4 recommendation and submission449.
[Matched endpoints and limitations](docs/research/2026-10-09-mal4-v4-partial.md).

October 9, **21:30 Berlin**: fresh panel 8's **MAL4-versus-exact449 comparison is
complete**, all 16 four-hour science receipts validated, eight matched topology/seed
contexts, zero missing/failed arms. MAL4 minus449 **−0.1730880577**, better on 6/8;
mean losses: MAL4 −0.1242037748 and449 +0.0488842830. All one-topology-omission
means favor MAL4 (−0.202524 to −0.107554). Every MAL4 best appears after 235 minutes;
T321114008 improves about 2.576 seconds before the horizon. This additional fresh
panel supports retaining MAL4; v4-versus-MAL4 (0/8 pairs) and MAL5-versus-v4
(0/16) remain incomplete. Original counts: 43 complete/17 running/14 failed/21 queued;
no new failures. Submission449 stays current.
[Full matched panel and receipt identities](docs/research/2026-10-09-mal4-panel8.md).

October 9, **20:23 Berlin**: the human requested immediate submission of the
14 frozen replacements. **All 14 are now submitted and queued**, exact registered
IDs **2952630–2952643**, normal A100 priority, excluding cn213. Each preserves its
original scientific source, package, topology/optimizer seeds and four-hour budget.
CPU-only manager **2952629 runs on cn059** in `v100-galvani`, requesting zero GPUs;
all scientific workers remain in `a100-galvani`. The queued A100 manager 2952572
and queued CPU manager 2952627 were individually verified and cancelled to retain
one dispatch owner. A first CPU-manager submission was rejected for an expired
scheduler dependency; its failed attempt is retained, without a science launch.
Exact saved gate and predecessor receipts now guard admission inside the manager.
Current replacement start forecasts: **Saturday October 10, 07:51–13:28 CEST**;
results approximately **12:01–17:38**, if runtime succeeds. Forecasts are volatile.
MAL4 recommendation and submission449 unchanged.
[Submission receipt and lineage](docs/research/2026-10-09-cn213-recovery.md#fourteen-replacements-submitted-2023-berlin).

October 9, **19:59 Berlin**: CUDA gate **2952571 passed** on cn208, actual
19:44:27–19:44:36, exit 0:0. Retrieved runtime, result and terminal/controller
receipts validate against frozen identity and hashes; JAX sees one A100 GPU.
CPU manager **2952572 remains queued for Priority**, with its dependency satisfied.
Slurm currently estimates **Saturday October 10, 11:09 CEST**; this is volatile.
The **14 replacements remain prepared, without science job IDs**. No new failures.
Original counts: **35 complete,15 running,14 failed,31 queued**. All eight x14
exact449 controls and the MAL5 package validator have completed; no new matched
method comparison is complete. All 33 protected originals still exclude cn213.
MAL4 recommendation and submission449 unchanged.
[Gate receipt and recovery state](docs/research/2026-10-09-cn213-recovery.md#cuda-gate-completed-1959-berlin-observation).

October 9, **18:43 Berlin**: the human explicitly authorized failure recovery.
**14 originals failed on cn213**: eleven x14 MAL4-v4 and three x15 exact449
controls. All have GPU initialization failure, CPU fallback and memory kills;
no saved endpoints. Failed receipts are retained and checked. Allocation cost:
44 GPU-minutes. All **33 still-queued originals now exclude cn213** individually;
normal priority, resources, scientific source and four long horizons are preserved.
A fresh five-minute CUDA gate **2952571** and CPU-only dependent manager
**2952572** are submitted and identity verified. Gate forecast: about **20:52
Berlin Friday**. The manager dispatches **14 prepared replacements** after exact
gate success; science IDs do not yet exist. Each preserves original package,
seeds, source and four-hour budget, with fresh identity and CUDA-only runtime
admission. The old hold question is superseded; do not request or infer a hold.
Original counts: 28 complete,20 running,14 failed,33 queued. Running x14 controls
finish approximately19:12–20:02, MAL4 20:06–21:28, surviving v4 22:22–22:26 Friday.
Remaining original x15 forecasts extend into Sunday; long originals forecast
Sunday evening. These are volatile scheduler estimates. No cancellation, requeue,
priority change, frozen scientific edit, upload or push. MAL4 recommendation and
submission449 unchanged. [Recovery protocol and timetable](docs/research/2026-10-09-cn213-recovery.md).
Exact recovery specs and observer: `.journal/claude-continuation-20261009/recovery/`.

October 9, **17:24 Berlin**: **x13 complete, all 25 jobs successful and fetched.**
Fresh panel 7 (eight topologies, optimizer 20261013): MAL3-v4 minus MAL3-v3
**−0.0546011254**, 5/8 better; one-topology-omission means −0.091320 to −0.005248.
Against exact 449, MAL3-v3 gains −0.0845184386 and MAL3-v4 gains −0.1391195641,
each better on 7/8. All 24 matched four-hour science receipts validate; no missing
or failed arm. The v4 mean gain is concentrated: T981693574 gains −0.400071,
about 92% of the net panel gain. Without it, the mean gain is only −0.005248.
Library enlargement helps this tested MAL3 panel, but its effect on MAL4 remains
pending. Two v4 auditions hit the cap; one loses and one wins, so cap status alone
cannot diagnose endpoint quality. Both MAL3-v4 and MAL4-v4 package run-local
validators completed exit 0, with ZIP/validator identities and terminal hashes checked.
Their independent random-topology losses are not paired performance comparisons.
MAL4 remains the recommendation; submission 449 stays current.
x14:3completed/14 running/16 pending (two controls and validator complete);
x15:validator running/32 science pending; x16/x17:2 pending each. No scheduler failure.
All 95 ledgers and 42 lightweight package/runner hashes reverified.
[Continuation report](docs/research/2026-10-09-claude-continuation.md); local scope,
snapshots and observer: `.journal/claude-continuation-20261009/`.
Four long jobs retain normal priority; long receipts stay outside four-hour aggregates.
No new launches, scheduler changes, upload or push.

October 9, ~14:15 Berlin: long-run diagnostics queued normally (no reprioritisation), root
`r3diag-x16-20261009`: x16 (2951815/16) MAL5X = exhaustive traced audition (4 h of audition,
no early stop, best merit logged per 128-candidate batch; zip d59214b8…, diagnostic only) as
8-h runs on two topologies where MAL stayed shallow (3055352 @20261012, 1421832150
@20261010); x17 (2951817/18) MAL4-v4 12-h harvest on Random(20261016) 286471430, 1563879840
@20261016 (basin depth beyond 4 h, deeper library donors). Queue: 28 running, 69 pending.

October 9, ~13:45 Berlin: **bottleneck diagnosed: audition breadth.** Over 98 MAL-family fresh
runs, an audition best merit < 0.35 always ends deep (22/22, final mean −0.24); ≥ 0.35 ends
deep in 30 % (mean +0.11); 60-min loss predicts the final (Spearman 0.87). Library winners
are not topologically closer to the target (Hamming 14.4 vs 14.8 of 21) but deeper (75 %
of admitted donors < 0 vs 52 % in the library); a few hub donors recur; rotated copies won
4 of 9 MAL4 library slots. Correction: earlier slot-origin counts misparsed
`admitted_natives` as `natives` (B is 16, not 4); recount: near donors still rarely give the
best slot (MA 2/16, MAL 2/42, MAL3 2/22, MAL4 1/16), library best slot MAL4 9/16. Oracle
(best of all our runs per topology): Round 3 −0.19 (10–15 runs/case), fresh −0.06 (2–5 runs):
deep basins exist, finding them in one run is the limit. New variant MAL5
(`lab/structgen/adaptive.py`): MAL4 round, then on a miss further batches of 128 fresh
candidates (unused near donors, corpus ranks 65+) until a candidate < 0.35 or 3600 s of
audition; forced-miss CPU smoke passes (4 extra batches), zip 44b6bd48… static VALID.
Launched x15 (2951775–807): MAL5 on panel 8 (pairs with x14 MAL4-v4), fresh panel 9 =
Random(20261015) 1963535913, 453644889, 426142796, 945456998, 1032896791, 22491953,
1760850142, 1768802637 × 20261015 (449 vs MAL4-v4 vs MAL5), run-local of mal5.zip (front).

October 9, ~13:00 Berlin: **x11 complete; MAL4 leads.** Fresh vs exact 449: MAL4 −0.282 over
16 topologies (13/16, LOO −0.309…−0.253); MAL3 −0.189 over 22 (17/22); MAL v1 −0.168 over
34 (26/34). Paired: MAL4 − MAL3 −0.070 ± 0.054 (n=16, 7 better / 6 worse); MAL4 − MAL v1
−0.115 ± 0.052 (n=16, 9/4); MAL3 − MAL v1 −0.037 ± 0.040 (n=22). Panel 6 (all arms on the
same 8 topologies): MAL v1 −0.152, MAL3 −0.203, MAL4 −0.360. Upload recommendation: MAL4
zip `run_data/structgen-20261008/mal4-v3c4/package.zip` (00c17cac…, run-local exit 0).
Pending: x13 (library v4 with MAL3), x14 (MAL4 + library v4c4).

October 9, ~12:50 Berlin: MAL4 (C4 library + three rungs) on 13 fresh topologies −0.202 vs
exact 449 (10/13); paired MAL4 − MAL3 −0.037 ± 0.057 (n=13, 5 better / 6 worse), MAL4 −
MAL v1 −0.120 ± 0.064; MAL3 − MAL v1 −0.059 ± 0.038 (n=20). On topologies where 449 is
already deep (control < 0.12): MAL v1 +0.022 (n=7), MAL3 +0.054 (n=5), MAL4 −0.061 (n=4,
e.g. 16967307: MAL4 −0.099 where MAL v1/MAL3 lost +0.31); on plateau topologies MAL3 −0.261
(n=17), MAL4 −0.264 (n=9). All audition rounds complete within the cap (MAL3 1524–1784 s,
MAL4 1437–1743 s). Launched x14 (2951683–716): MAL4-v4 (library v4c4: 166 entries, 70
topologies incl. quarter turns of entries ≤ −0.25; zip 9811a0e2…, static VALID) on panel 7
(beside x13) and fresh panel 8 = Random(20261014) 1562310386, 1171731913, 375474331,
1454940269, 1649665822, 321114008, 1733771593, 1034181845 × 20261014 (449 vs MAL4 vs
MAL4-v4); run-local of the v4c4 zip at the front.

October 9, ~10:50 Berlin: panel 5 complete, panel 6 partial. Fresh vs exact 449: MAL v1
−0.149 ± 0.046 over 32 topologies (24/32; median −0.080; per panel 1–6: −0.127, −0.198,
−0.267, −0.110, −0.182, −0.047 on 6/8) — consistent with one true effect ≈ −0.15; the first
−0.197 carried a winner's-curse share. MAL3 −0.194 ± 0.074 over 18 (13/18); paired MAL3 −
MAL v1 −0.052 ± 0.041 (better 8, worse 5, tie 5). Split by the 449 control: on topologies
where 449 is already deep (control < 0.12) MAL v1 +0.022 (n=7), MAL3 +0.054 (n=5); on
plateau topologies MAL v1 −0.197 (n=25), MAL3 −0.289 (n=13): library growth is the lever.
All MAL zips pass `--run-local` (MAL3 cc941079…: exit 0, 119,072 evaluations).
Launched x13 (2951333–58): fresh panel 7 = Random(20261013) 1310678489, 981693574,
415253520, 1234557636, 1887827596, 2058859115, 1956651044, 1515647314 × 20261013: exact
449 vs MAL3 (library v3) vs MAL3-v4 (library v4: 101 entries, 35 topologies, static VALID),
plus run-local of the v4 zip (moved to the front). MAL4 (x11) lands 11:20–12:50.

October 9, ~07:20 Berlin: run-local retries pass: MAL v1 zip (299d7d0d…) exit 0, 124,168
evaluations; MAL4 zip (00c17cac…) exit 0, 134,204 evaluations (x12; each run-local draws
its own random topology, so best losses are not comparable). The earlier MAL v1 SIGBUS was
transient. Upload-ready: MA, MAL v1, MAL v2, MAL4; MAL3 run-local still running. MAL3 on
8 fresh topologies −0.231 vs exact 449 (7/8), paired vs MAL v1 on 7 ≈ +0.01 (no gain).

October 9, ~04:40 Berlin: x9 complete. Fresh panel 4 (prospective for both libraries):
MAL v1 −0.111, MAL v2 −0.134 (6 topologies; v1 loses +0.133 on 752030431). All fresh
topologies: MAL v1 −0.169 over 18 (16/18, LOO −0.186…−0.137), MAL v2 −0.173 over 18 (15/18).
**MAL v2 zip (5417d3cf…) passes the official `--run-local`:** exit 0, 133,970 evaluations,
best feasible −0.269 (x9, 2949815). MAL v1/MAL3/MAL4 run-local retries (x12) running past
the point where v1 crashed; due ~07:20–07:45.

October 9, ~02:45 Berlin: Galvani gives us 20 GPUs (FIFO among our jobs). Run-local retries
x12 (2950788–90) moved to the front of our queue with `scontrol top` (user-allowed,
enable_user_top). Projection: x9 done ~04:10; x12 run-locals ~07:40–08:15; x10 (panel 5,
MAL3) complete ~08:15–09:00; first x11 results ~09:30; x11 (panel 6, MAL4) complete ~17:00.

October 9, ~02:10 Berlin: MAL v2 now −0.138 over 14 fresh topologies (11/14), below MAL v1
(−0.205 over 15): panel 4 pairs so far mal2 −0.062/−0.182/−0.486/+0.015/+0.062. **The
official `--run-local` of the MAL v1 zip (x9, 2949814) died after 389 s with signal 7
(SIGBUS)**; the validator keeps only the output tail, no traceback. The MAL v2 run-local
on the same code was still running after 1 h 50 min and 35+ four-hour MAL arms ran clean
through `lab.submission_clean.arm`, so a node/temp-file fault is likely but not proven.
Retries launched as x12: run-local of mal.zip (2950788), mal3.zip (2950789), mal4.zip
(2950790). No MAL zip is upload-ready until one run-local exits 0.

October 9, ~01:05 Berlin: night schedule x10/x11 launched (70 jobs; queue runs to ~midday).
x9 interim (20/32): MAL v1 fresh −0.205 over 15 topologies (14/15); MAL v2 −0.193 over 10,
paired v2 − v1 +0.018 (gains −0.22/−0.19 on 1251622676/1432657155, loss +0.60 on
1999849204). Audition logs of 33 MAL runs: the 1800 s cap cut rung 2 in 13 runs (3/10 for
v2); best admitted slot came from corpus 24×, library 6× (the largest gains), near donors
3×. New variants (`lab/structgen/variants.py`, tests pass, static VALID, CPU audition
smokes pass): MAL3 = 32 instead of 96 near donors + every library entry auditioned
(library v3: 67 entries, 22 topologies); MAL4 = MAL3 + C4-augmented library (quarter
turns of deep entries are exact symmetries: −0.4434 → −0.4434 at 90°/270°, within 0.01 at
180°; v3c4: 145 entries, 58 topologies) + three-rung audition (20/30/40 steps).
x10 (2950628–57): fresh panel 5 = Random(20261011) 1056243202, 744345666, 1064623205,
725864695, 599004658, 117787757, 85910194, 769116511 × 20261011: 449 vs MAL v1 vs MAL3;
MAL3 on panel 4. x11 (2950703–42): fresh panel 6 = Random(20261012) 873232460, 16967307,
1694500185, 108316487, 3055352, 2085325119, 92636797, 1206648117 × 20261012: 449 vs MAL
v1 vs MAL3 vs MAL4; MAL4 on panel 5. Upload candidate remains MAL v1 until these land.

October 8, ~21:50 Berlin: first-principles pass ([note](docs/research/2026-10-08-first-principles.md)).
Measured: each mirror tuning is exactly 180°-periodic; deep designs park most tunings at
±360° ≡ 0 (mod 180°); ~75 % of deep-design parameters sit at canonical values, and snapping
the remaining tunings destroys them (−0.44 → +2…+8): a deep design is a discrete skeleton
plus a few linewidth-precise operating-point phases. Ranked next: library flywheel,
D4-augmented transfer, operating-point re-lock, finesse continuation. x9 running
(18 running / 14 pending at 21:12, no failures).

October 8, ~19:15 Berlin: **MAL is the new lead.** Complete x5 (single optimizer
seed, vs exact 449 on the same seed): fresh panels 1–3, 12 topologies: MAL −0.197,
11/12 better, leave-one-out −0.216 to −0.151; MA on the same 12 topologies −0.073
(11/12, LOO −0.100 to −0.053). Largest MAL gains 941857851 −0.711, 1999849204 −0.582;
MAL also fixes the strong-N topology 1251622676 (−0.083 where MA lost +0.221). Round 3:
MAL −0.236 (7/8), MA −0.251. Library v1 contained no panel 2/3 endpoints, so panels 2/3
are fully prospective for MAL. Official `--run-local` of the frozen MA zip (f1, 2949189):
exit 0, 135,888 evaluations, best feasible 0.1446. Light-mass causal tests (x8,
2948840/41, timed out at 3 h after 3 and 5 topologies): on real plateau starts both
all-light and HR-only light masses end worse than the unmutated Adam control
(+0.01 to +0.07); light masses are a property of deep basins, not a way into them —
LM/MALM closed. Launched x9 (2949784–815): fresh panel 4 (Random(20261010):
752030431, 500702941, 1421832150, 1720468559, 90581388, 1576346417 × 20261010) exact 449
vs MAL v1 vs MAL v2 (library v2: 58 endpoints, 18 topologies, includes today's deep
MAL/MA endpoints), MAL v2 on panels 1–3, and `--run-local` for both MAL zips (both
static-VALID). Ends ~23:30. Upload decision (MA vs MAL v1/v2) is the user's.

October 8, ~14:30 Berlin: **MA passes the fresh-panel bar.** Fresh panels 1+2 complete
(8 topologies × 2 optimizer seeds vs exact 449): −0.077, 7/8 topologies better,
leave-one-out −0.120 to −0.047. Panel 2 alone −0.081 (4/4: 515617822 −0.081,
627469391 −0.058, 941857851 −0.042, 97400153 −0.143); panel 1 −0.073 (1251622676
+0.222 remains the one loss). Round 3 −0.251 (7/8). MA frozen as the upload candidate
(zip aa6e82b2…, static validator VALID); official `--run-local` launched as f1
(2949189, root `r3diag-f1-20261008`). Replacement still needs the user's approval.
x6/x7 failed (A100 OOM, 18-design batch); fixed with chunking and relaunched as x8
(2948840/41, running). x4 (panel 3) and x5 (MAL) running/pending.

October 8, ~11:00 Berlin: MA on fresh panel 1, 7 of 8 pairs vs x1 exact 449: −0.096
over 4 topologies (3/4 better; 796244237 −0.128, 1431800903 −0.382, 2029672185 −0.098,
1251622676 +0.222 — the strong-N topology, where MA and PTC2 both admit the same 0.328
design); leave-one-out −0.202 to −0.001, so not yet robust. Decision waits for panel 2
(x3, ~12:45–14:00) and panel 3 (x4). MA and MAL zips pass the upstream static validator.
Launched x5 (2948374–93): MAL on Round 3 cases 1–7/9 (official seed) and on all three
fresh panels (first optimizer seed; controls from x1/x3/x4), library v1 = 35 endpoints
from 11 topologies. Light-mass causal tests: x6 (2948394, all masses light/heavy) and
x7 (2948395, only R > 0.99 mirrors to the 0.01 kg floor — deep designs pin exactly
those; making a deep design's masses heavy moves −0.432 to +1.32 before re-optimising).
Targeted smoke of MAL/MALM on the real simulator passed (library 35, own topology 4
excluded, rungs complete). Full CPU runs of the optimizer need >36 GB RAM locally.

October 8, ~09:50 Berlin (structure-generation thread): audition
variants are nearly seed-deterministic (MA case 1 0.189/0.189, case 7 −0.040/−0.041;
PTC2 likewise): second optimizer seeds add little, topologies do. First fresh MA pair:
T2029672185 −0.129. Launched x4 (2948140–53, 2948155–56): exact 449 vs MA on fresh
panel 3 (Random(20261009).randint(1, 2**31−1): 1432657155, 1999849204, 1678688902,
428918064 × 20261009/21261012), controls reusable for new arms. Literature and
mechanism checks ([review](docs/research/2026-10-08-literature.md)): Urania zoo
designs map exactly onto our UIFO (`lab/structgen/zoo.py`) but score only −0.137 on our
metric — closed. Across 329 retained endpoints, deep designs use many more sub-0.1 kg
mirrors (within-topology Spearman with loss −0.50 in all 8 tested topologies), more
R > 0.999 mirrors and more laser power (energetic quantum limit / ponderomotive
mechanism). New variant MAL (MA + library of our own deep endpoints in the charged
audition, own topology excluded; `lab/structgen/`), tests pass, N/MA builds
byte-identical.

October 8, ~08:50 Berlin: MA official seed, 6 of 8 Round 3 cases vs fresh exact 449:
−0.250 (case 2 −0.684, case 3 −0.317, case 5 −0.277, case 7 −0.333, case 9 −0.016;
case 6 +0.131, the smallest strong-N loss of any variant). Launched x3 (16 jobs):
second prospective panel, exact 449 vs MA on four new topology seeds drawn from
Random(20261008) without generating them (627469391, 97400153, 941857851, 515617822)
× optimizer seeds 20261008/21261011, ~12:45. Decision gate: MA on the first fresh
panel (x2, ~11:20).

October 8, ~08:30 Berlin: PTC2 Round 3 panel complete (8 cases × 2 seeds vs fresh
exact 449): −0.151, 7/8 cases better (case 4 −0.479, case 5 −0.409; case 6 +0.085).
Prospective panel complete (4 fresh topologies × 2 optimizer seeds): PTC2 − 449 =
+0.012 (449 0.252, PTC2 0.263; per topology +0.199/−0.067/−0.044/−0.042;
leave-one-out −0.05 to +0.04). PTC2 fails the prospective bar: the Round 3 gain
does not transfer; it loses where plain N finds a strong basin (topology 1251622676,
like case 6). Keep 449. Remaining candidate MA (p4 ~09:15, x2 incl. the same four
prospective topologies ~11:15).

October 8, ~05:15 Berlin: PTC2 official seed, 7 of 8 cases vs fresh exact 449:
−0.157 case-weighted (case 4 −0.439, case 7 −0.332, case 5 −0.308, case 3 −0.194;
case 1 +0.100, case 9 +0.091). Launched x2 (16 jobs): MA second seed on cases 1–7/9
and MA on the four prospective topologies × 2 optimizer seeds, using lanes that free
up 05:45–07:00; all running work ends by ~11:15.

October 8, ~05:00 Berlin: PT full panel complete (p1+p2: 8 Round 3 cases × 2 seeds,
seed-matched vs fresh exact 449, A100): case-weighted −0.075 (449 0.222 → PT 0.147),
5/8 cases better, leave-one-case-out −0.04 to −0.11; per case 1 +0.107, 2 −0.240,
3 −0.106, 4 −0.099, 5 −0.340, 6 +0.194, 7 +0.125, 9 −0.239. PT loses where N's own
chains are strong (1/6/7). N's own repeat variance is larger than assumed (case 1:
0.090 vs 0.298). PT meets the 0.02 development bar but has no prospective run; x1
tests PTC2 prospectively; MA (p4) targets the losses.

October 8, ~03:30 Berlin: p1 complete (24 × 4 h, A100, seed-matched vs fresh exact
449): PT −0.123 case-weighted over cases 3/5/6/9 (6/8 pairs better; leave-one-case-
out −0.05 to −0.23); PTC −0.114 (case 5 −0.47, ≈0 without it). Both lose ≈ +0.19 on
case 6, where N's own chains are best. Pending: p2 (PT cases 1/2/4/7), p3/x1 (PTC2),
prospective panel, p4 (MA). Running through ~09:45.

October 8, ~02:30 Berlin: matched p1 pairs vs fresh exact 449 so far: PT −0.096 over
4 cases (3: −0.087, 5: −0.297/−0.382, 9: −0.148, 6: +0.189), PTC −0.003 over 2 (5:
−0.454, 6: +0.449). Case 6 with the official seed: 449 −0.311 keeps its basin and
eight fixed native slots are not enough. Launched p4 (8 jobs, official seed, cases
1–7/9): MA merit admission — N's 16 screened chains join the audition (96 near + 64
corpus), equal bursts, best 16 admitted with ≥ 4 natives guaranteed.

October 8, ~00:45 Berlin: x1 launched (24 jobs, root `r3diag-x1-20261008`) to use
lanes freed after p1: PTC2 second optimizer seed on Round 3 cases 1–7/9 (8), and the
external review's prospective panel, exact 449 vs PTC2 on four fresh topologies
(796244237, 1251622676, 1431800903, 2029672185) × optimizer seeds 20261007/21261010
(16). Runner now records `key_phases` (selection lines). Expected through ~08:00–09:30.
First p1 results: PT case 5 −0.032, PT case 9 −0.068 (449 seed 2: 0.411), PTC case 6
seed 2 −0.276 (native basin kept).

October 8, ~00:15 Berlin: N-SH2 (s2) complete, 8 cases, 4 h: mean loss 0.055 vs
same-A100 N 0.254 (−0.199; leave-one-out −0.11 to −0.29), 6/8 better; case 2 −0.432
(rank 2 there: −0.447), case 4 −0.134; case 6 still loses N's basin (+0.473). Launched
p3 PTC2 (8 jobs, cases 1–7/9, official seed): N-SH2's audition (96 near + 64 of 4096
corpus, 160 → 48) for chains 9–16 with 8 native N chains protected; compared with the
fresh 449 controls from p1/p2.

October 7, ~23:30 Berlin: N-SH (s1) complete, 8 cases, 4 h, vs same-A100 N (older
runs, seed-averaged): mean −0.094, 6/8 better; case 3 −0.032 (N 0.365), case 5
−0.033 (N 0.407), case 9 0.212 (N 0.401); losses case 1 +0.081 and case 6 +0.473
(N-SH loses N's donor basin there: dropping the native screen is risky). Without case
6: −0.176 over 7. Not a submission yet: no same-time 449 control. Launched p2
(2947807–22): exact-449 control vs PT on cases 1/2/4/7 × 2 seeds, completing the
eight-case PT panel with p1. Running: s2 (to ~00:05), p1 (to ~03:20), p2 (to ~04:30).

October 7, ~21:15 Berlin: external review (ChatGPT Pro) incorporated. Fixed the
`make audit` failure (449 manifest lacked `source_path`/`requirements_path`); audit
valid. Narrowed claims: G2 used compressed-N prefixes, not native four-hour prefixes;
start probes show coverage limits, not that exact N discarded the winners. Launched
p1 (2947279–302, 24 × 4 h): exact-449 control vs protected tournament PT (8 native N
chains + 8 from a charged 96-donor audition) vs PTC (plus corpus donors), Round 3
cases 3/5/6/9 × 2 seeds. s1/s2 (N-SH/N-SH2) still running.

October 7, ~20:30 Berlin: start-selection probes complete. N's initial-loss screen
discards its best starts, and corpus designs from unrelated topologies transfer
better than N's nearest donors: best of both pools reaches mean 0.330 after only 200
Adam steps on cases 1/3/5/6/9 (N's own 16: 0.538; N 4 h A100: 0.394). Running 4-hour
tests of two submittable variants: N-SH (s1, 2947221–28, successive halving over all
96 donors) and N-SH2 (s2, 2947256–63, plus the 64 best of a 4096-design corpus
screen), cases 1–7 and 9. [Basin-start findings](docs/research/2026-10-07-basin-starts.md).

October 7, 18:20 Berlin: Task 0 done up to upload. `lab/submission_clean/build.py`
builds N366 as one regular `submission.py` (no runtime exec, documented Objective
only, no donor `UIFOProblem` fallback; zip sha256 `083b0acb…72b6b6`). Upstream static
validator: VALID, 0 warnings; official `--run-local` on GPU (job 2947157): exit 0,
2592 evaluations. Bitwise equivalence with the original archive on Round 3 case 1:
first 1040 evaluations (the whole donor screen) identical, then timing-driven
divergence in the 3rd–4th digit. Uploaded by the user as Codabench submission 449
(18:24, status "Submitting"; now the scored entry, superseding 366) ([receipt](run_data/final-clean-20261007/upload-preparation.json)). Running: start-
potential probes 2947159–63 (128 N starts × 200 Adam steps, cases 1/3/5/6/9).

October 7, ~17:30 Berlin: G1, G2 and the restart portfolio are complete and retained
(`run_data/geometry-20261007/raw/`, `run_data/r3diag-20261006/raw/r3diag-w8-20261007/`).
G1: no single-coordinate global move or squeezer reroute gains more than 0.0096 on
any of 8 cases (threshold 0.05); squeezing never helps, even in case 6. G2: Grok's
bets 1–3 (HVP Newton, linewidth steps, power-wall projection) each gain 0.000–0.016
after the 15-min N phase while the paired Adam control gains 0.03–0.08; none reaches
+0.2 at 60 min, so all three are closed. Portfolio: mean −0.011 vs single 4-hour N,
a wash; closed. Nothing of ours is running. Keep N366.
[Findings §4–7](docs/research/2026-10-07-geometry-findings.md).

October 7, 15:45 Berlin: user-approved G2 launched: Grok's not-yet-covered bets 1–3
as 60-minute arms on Round 3 cases 1/3/5/9, 16 jobs (2947047–62), root
`/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-g2-20261007` (141 staged files
hash-verified), limit 1:30. Each arm runs N unchanged for 15 min (same seed), then on
N's 8 best chains: `newton` (HVP Newton-CG trust region), `linewidth` (Hutchinson
diagonal curvature sets per-coordinate step radii), `pwall` (Adam projected onto the
power limit by laser rescaling) or `adam` (paired control). Code
`lab/geometry/second_phase.py`, `geo_arm.py`; local real-Objective check passed.
Kill rule: arm not clearly below the `adam` control and still above +0.2 at 60 min.
G1 (2947029–36) all running since 15:28–15:37; old jobs 2905013/14 cancelled by the user.

October 7, 15:15 Berlin: user-approved G1 launched: 8 one-GPU coordinate-scan and
squeezer-routing jobs (2947029–36) at the retained 4-hour N designs of Round 3 cases
1–7 and 9 (`lab/geometry/coord_scan.py`, kind `cscan`), root
`/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-g1-20261007` (131 staged files
hash-verified), time limit 2:30. Queued on priority; Slurm start estimates 16:40–18:00,
expected finish ~18:00–19:30 Berlin. Decision rule in the
[findings](docs/research/2026-10-07-geometry-findings.md). Portfolio 2946626–29
running normally (100 % GPU), ending ~16:45–17:00.

October 7, 15:20 Berlin: local geometry probes (CPU only, no cloud) at four 4-hour
N endpoints: saddles with Hessian eigenvalues up to 1e13, but verified local moves
gain at most 0.005, and power-limit projection gains nothing, so curvature/boundary
refinement cannot close the gap. Most N runs end on one flat +0.45 per-band plateau;
good designs are ~1.0 lower above 190 Hz. D4 donor symmetry closed offline. Proposed,
not launched: G1 one-coordinate global scans plus a squeezer-routing oracle (5 A100
jobs). [Findings and plan](docs/research/2026-10-07-geometry-findings.md).

October 7, 13:45 Berlin: all 32 four-hour A100 replays retained and reviewed
(`run_data/r3diag-20261006/raw/`, hash-verified). Over 8 Round 3 cases neither
sqzloose (+0.052, 3/8) nor loose (+0.064, 4/8) beats N; N's seed repeats agree
within 0.02 while the variants scatter up to 0.24. NLS and the Codex layout lanes
are closed. Keep N366. Running: N.4 portfolio 2946626–29 until ~17:15.
[Review](docs/research/2026-10-06-strategic-review.md).

October 7, 12:50 Berlin: portfolio qualification 2946009 actually succeeded (both
segments ran), but the dispatcher gate wrongly required each segment to set a new
global best, so w7 was never submitted. Per-segment best now uses its own time
window (`lab/nls/portfolio.py`, tested). Four 4-hour N.4 portfolio runs submitted
as w9 (2946626–29, cases 1/3/5/9). Completed: w6 (8), w8 N.s1 (4), w8 sqzloose.s1
cases 1/3, NLS lane, Codex lanes. Running until ~13:20: w8 loose 2/4/6/7 and
sqzloose.s1 5/9. Design-space geometry direction recorded in the strategic review.

October 7, ~08:15 Berlin: twelve more user-requested 4-hour runs queued in root
`r3diag-w8-20261007`: second-seed N (2946022–25) and sqzloose (2946026–29) on cases
1/3/5/9 to measure same-hardware seed noise, and `loose` on cases 2/4/6/7
(2946030–33). Portfolio runs (`r3diag-w4-20261006/tasks/w7-*`) are submitted by an
on-cluster dispatcher only if qualification 2946009 passes.

October 7, ~08:00 Berlin: all 12 overnight 4-hour runs completed. Paired A100:
sqzloose beats N on 3/4 (mean −0.08), but an angle oracle shows no squeezer couples
to the detector in those designs, so the gain is not squeezing (likely unfreezing).
Running: `loose` 4 h on cases 1/3/5/9 (2946001/03/05/08), N A100 controls on cases
2/4/6/7 (2946002/04/06/07); restart-portfolio qualification 2946009 queued.
Details: `docs/research/2026-10-06-strategic-review.md`.

October 6, 23:20 Berlin: four user-approved 4-hour **sqzloose** runs (N with
squeezing pinned at 10 dB and saturated coordinates unfrozen) on Round 3 cases
1/3/5/9, jobs 2945823–2945826, all running; expected finish ~03:30. Added 23:35:
matched A100 N controls on cases 1/3/5/9 (2945832/34/36/39) and sqzloose on
new cases 2/4/6/7 (2945833/35/37/38); two were queued at submission. Compare with
official N finals 0.332/0.343/0.410/−0.198 (H100; A100 runs get fewer steps).
Separate root `/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-w4-20261006`
keeps the running NLS lane's source untouched. NLS case-1 screen: 0.428, with
structural moves accepted no more often than the no-move control.

October 6, 22:00 Berlin: one additional user-approved Galvani lane, **NLS**
(job 2945747, controller-verified, running). NLS runs N's unchanged code for part
of the scored clock, then a structural iterated local search on the eight best
chains: squeezer to 10 dB with an eight-angle scan, mirror open/close flips,
perturbations, and a no-move control, each followed by short Adam and accepted
only if better. Schedule: one-hour screens at splits 0.4 and 0.15 on Round 3
cases 1/3/5/9, then the better split's longest arm (4h, else 3h/2h) on case 9,
all ending before October 7 12:00 Berlin. Qualification 2945734 passed (case 1:
N phase 0.558, then 0.470 after four minutes of ILS). Root
`/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-20261006/tasks/l1-nls-lane`;
code `lab/nls/`; review `docs/research/2026-10-06-strategic-review.md`.

October 6, 20:58 Berlin operational update: original W4 completed and remotely
validated. GADEmanager2944159/GPU2944161 were cancelled at the user's explicit
request; remote raw remain preserved. MTB2945027 continues. Corrected independent
layout-search allocations were dispatched: fresh-adam2945704, fresh-qn2945705,
layout-adam2945706, layout-qn2945707. The first three started20:45:55; the fourth
started20:49:55. Current concurrency is five running GPUs.
All four150-second qualifications validated with zero invalid-gradient rows;
all four first screens started. Infrastructure2945703 completed0:0.
The four lanes cross fresh/layout initialization with bounded Adam/L-BFGS-B;
each schedules four one-hour public Round3 screens and two complete four-hour
arms. CutoffOctober7 12:00Berlin. With explicit approval, initial jobs2945697–2945700
were cancelled and their records retained. Frozen-v3 repairs clock admission,
keeps derivative paths inside physical bounds and rejects qualifications with
mostly unusable gradients. All2295tests, artifact/doctor/campaign/compilation
checks pass. Earlier frozen sources are preserved. Three original qualifications
replayed their endpoints, but fresh-adam recorded1325invalid gradients among1368
evaluations; numerical validity did not establish productive search.
[Protocol and reasoning correction](docs/research/2026-10-06-layout-overnight.md),
source/identity receipts under `run_data/layout-20261006/`.
Claude's diagnostic jobs completed; retained raw are under
`run_data/r3diag-20261006/results/`. Pinned squeezing alone gives small gains;
squeezing plus loose routing improves selected case9 but worsens case3.
Those results motivate structural search without establishing a universal cause.
N366 is unchanged. GADE ended by authorized cancellation, not completion of its
nine-case schedule. The dated status below records
earlier observations, not the current number of running allocations.

Updated October6, 2026 at13:00Berlin after the independent seven-persona review. Our competitive
standing regressed from10th/60 in Round2 to17th/67 in Round3. Mean loss changed
from0.178575800 to0.179214134; disjoint topology seeds prevent a causal method-
regression claim, but do not erase worse rank. On common Round3 cases, own mean
trails rank10 by0.243292787; every one-case omission preserves that deficit.
The winner mean is−0.540301049. Reported evaluation counts do not identify methods.

[Seven-persona discussion and recommendations](docs/research/review-20261006/synthesis.md)
reconcile optics, numerics, statistics, runtime, history, compute and contrarian
reviews. [Detailed personas](docs/research/review-20261006/reviewer-charters.md) are
explicitly fictional disciplinary lenses. [Official Round3 review](docs/research/review-20261006/round3-review.md)
verifies all409 published files,67 participants,670 runs and4020 checkpoints at
upstream1dc4d6e7d0ff656555f48bcf3c22a4d284779386. Intermediate checkpoints are
mostly conservative bounds, not exact anytime histories. The organizer-repaired
executed module is unavailable; preserve its provenance separately from N366.
For the final round, include an ordinary final module and only the supplied
Objective's documented interface. Submission N366 remains unchanged.

Original60/64 full arms are locally retained; W4 has12/16. Fresh W4L3 endpoints
N0.1927105024721141/SGR0.2731042268040555/NP0.36214678490107355 favor N.
All four newly retained full endpoints pass isolated own-frozen EXACT local replay
and hash-verified retention. W4L2 repeat SGR0.16525822442585417 is complete; its
matched N repeat is unfinished, so no repeated-pair delta is imputed. W4L1 repeat SGR0.1671699578500521 loses narrowly to
N0.16240131661957008. Original W4 remains RUNNING in exact observations;
GADE has3/9 complete full arms retained and its next arm remains unfinished.
GADE raw scoring is exact; independent local bitwise method replay remains
unvalidated. No imputation or full campaign mean is made.
[Fresh W4SG/NP retention](run_data/october3-20261003/retention-20261006T1038/receipt.json),
[N retention](run_data/october3-20261003/retention-20261006T1042/receipt.json),
[SGR repeat retention](run_data/october3-20261003/retention-20261006T1050/receipt.json).

The corrected MTB additional lane has a frozen four-case plan L1,L2,L3,W2L3,
separate public-only module, productive600-second qualification and four complete
14400-second horizons. Earlier losing QN already had several safeguards; the new
hypothesis is the whole batched continuation/recovery policy, not curvature efficacy.
[Protocol](docs/research/review-20261006/sixth-lane-protocol.md),
[launch preparation/state](docs/research/review-20261006/sixth-lane-launch.md).
One extra GPU and69840GPU-second total cap; retention endsOctober7 20:00Berlin.
Durable CPUmanager2945017 and GPU2945027 areRUNNING. Infrastructure2945019
completed0:0 using13GPU seconds. MTB-Q scored-started12:57:22Berlin; productive
qualification is underway and unvalidated. Four full science arms remain unstarted. Actualmanagerlifetime
tightens latestcompleteGPUstart toOctober6 23:25:02Berlin andsciencefinish to
October7 18:45:02. Retention20:00 remains unchanged. Queueacceptance does not establish
GPUavailability or qualification. All2276tests/3expectedwarnings andartifact,doctor,
27campaigngraph,compilation anddiff checks pass.
Original W4/GADE budgets and frozen sources are unchanged. All15 older source
bundles and N366 rehash unchanged; both new preparations and unfinished draft
remain preserved. The human-deleted heartbeat remains off.

[Updated eight-page Overview](docs/research/review-20261006/overview.pdf)
and[four-page living paper](technical_report/main.pdf) include Round3, verified
complete histories and explicit lane status as of their12:49 observation.
Fresh13:00 observers confirm original W4, GADE and MTB managers/GPU jobs running.
Stage dispatch, validation and failure stops run on-cluster without an open SSH
connection. Local downloads and off-cluster retention remain separate work.
[Research guide](docs/agents/research-approach.md) contains supported active lessons;
old dated sections below remain historical records with their original dates.

## Earlier GADE milestone: two full results retained at October 6, 07:05 Berlin

GADE-S2 loss **2.026586007193709** loses to matched historical N **0.3959430272077731**,
SGR **0.3848623296759931** and NP **-0.029275408001528485** on selected W1L2.
GADE-minus-N is **+1.630642979985936**. S1 remains3.165057931772409 and loses its three anchors.
Two of nine full candidate arms are retained; no nine-case mean or population
ranking/component causality is established. Known outcomes, initializer differences
and allocation dates limit comparison.
[Second full result and evidence](docs/research/review-20261003/gradient-de-second-results-20261006.md).

Remote frozen method validation passes. Own frozen raw scoring exactly reconstructs
both endpoints; strict isolated local bitwise method replay remains unvalidated.
No tolerance replaces the frozen exact gate. Fresh S2 retention verifies
2946files/308763537bytes, including2909completed science/driver files.
Own runtime replay passes Q/S1/S2/S3 actual environments/source clocks/entry0;
all114source files and every earlier snapshot remain preserved. Zero Objective calls.

Manager2944159/GPU2944161 RUNNING;infra2944160 COMPLETED0:0/10GPU seconds.
S2 actualreturnOctober6 06:34:34.727312Berlin; S3 actualscoredstart06:38:25.636441.
Projected fullhorizon10:38:25.636441 precedes actualreturn/validation. S4–S9unstarted;
lane bill open. GPUhardendOctober7 16:54:15Berlin; supervisor18:08:23.457545;
absolute science/retention19:15/20:00 unchanged. Monitoring stays ACTIVE independently
for GADE and original W4. No retry/replacement/cancel/truncation/extension/newspend.
Prior2226tests/3expectedwarnings/161.63seconds audit remains unchanged.
[Fresh preservation audit](run_data/gade-20261005/second-science-preservation-20261006T0510.json)
verifies15source bundles,56snapshots, exact raw curves and artifact/doctor/26graph/compile/diff checks.

The [refreshed Overview](run_data/overview-20261006T0835/index.html) includes
239complete local histories across53bases, allW1–W3/complete repeat pairs,
seven W4arms, including two complete initial panels and an unfinished repeat pair and GADE-S1/S2 with explicit remote/local replay status.
Every previous Overview file remains hash-preserved.
[PDF](run_data/overview-20261006T0835/Learn2Design-overview-20261006.pdf),
[verification](run_data/overview-20261006T0835/verification.json).

## October6 original W4: seven full arms retained

W4L1 initial N0.15987668656403003/SGR0.24972503922265973/NP0.28581885735184315
favors N. W4L2 N0.15738892774954613/SGR0.04125033574110765/NP0.09719370163261597
favors SGR. All six initial arms plus separate N L1repeat0.16240131661957008
complete14400scored seconds and EXACT isolated own-frozen replay. Original55/64,
W4seven/16; two of four planned initial topologies complete. The matched SGR
repeat remains unfinished. No imputation, population ranking or component causality.
[Current panels, ongoing runs and retention](docs/research/review-20261003/overnight-update-20261006.md).
[Morning preservation audit](run_data/october3-20261003/overnight-preservation-20261006T0638.json).

New13science/driver files7318077bytes bring W4 science to107files103304017bytes;
all158source files and prior snapshots preserved. Fresh72runtime/control files
pass16actual environments and15entry0 clocks. SGR/NP L3 actualscoredstarts
08:29:21.518137/08:31:06.908292Berlin; N L3 preparing without scored clock.
Seven full raw curves reconstruct exactly with zero Objective calls.
All20completed original SGR science arms accepted0; this is not causality.

Manager2937161/all4lanes2944277/78/79/80 RUNNING; infra2944275COMPLETED0:0/10GPU.
All five qualifications retained EXACT. Source/nonces/ownership/accounting pass;
W1–W3 closed716991GPU seconds; running W4 bill open. All completed remotely
validated stages in the fresh original/GADE observations are downloaded and
hash-verified. Running science and final allocation records remain pending;
GADE local bitwise method closure remains unvalidated. Original science/retention
October7 23:14:59/23:59:59 unchanged; monitoring independently ACTIVE for GADE.
[Historical first panel](docs/research/review-20261003/wave4-first-results.md),
[historical second-panel progress](docs/research/review-20261003/wave4-second-progress.md),
[historical startup qualifications](docs/research/review-20261003/wave4-startup.md).

## October5 GHB fifth lane: failed qualification, evidence retained

The approved independent gradient-guided basin-hopping pilot launched once.
Manager2941250 and GPU2941259 ended FAILED1:0; infrastructure2941252 completed0:0.
GHB-Q scored-started09:54:34.325343Berlin, then failed in its first value batch.
JAX returned a read-only feasibility array; the method tried to modify that array
in place. This is an implementation failure, not evidence about four-hour quality.
No full science arm started. Actual use209GPU seconds:200lane+9infrastructure.

Own failed source654d46e45164cfd59e4d5603b66444f2e00c5c18fcd97aca021da6ecfff50636
and package8604f6ac53837d98bddfd250e3034d0eb5c5e0a319592c36bb43e4f4b2d3f7e9
remain immutable in frozen-v3/retained-v3,95source files. Earlier two unlaunched
preparations and the28-file startup snapshot remain preserved. Fresh failure
retention verifies51result/allocation/launch files355259bytes, exact terminal
identity/accounting/runtime checks and expected own-frozen qualification rejection.
Partial raw has8admitted values/4feasible,1.689scored seconds; never use as full endpoint.
Own isolated partial raw replay makes zero additional Objective calls.

The local repair copies the public feasibility array before combining masks.
A regression reproduces the old error and passes after repair. All2177repository
tests pass with3expected fixture warnings in151.60seconds. The corrected ZIP is
prepared; a separate GHB2 replacement proposal remains authorizationFALSE and
unsubmitted. It keeps the same three full14400-second arms,600-second own
qualification, original deadlines and one extraGPU. Maximum new53040 plus prior
209 equals53249GPU seconds, below the human54000ceiling. No automatic replacement.
The unapproved proposal’s October5 16:30Berlin latest-start window has now expired;
its package/proposal remain preserved and unsubmitted. No late launch or extension.
[Window reconciliation](run_data/ghb-20261005/relaunch-window-expired-20261005T1457.json).
OriginalW3manager/all4lanes RUNNING at10:08Berlin;W4managerPENDING;40/64full arms unchanged.
Heartbeat stays ACTIVE for the original campaign; PBS/F5 are closed.
[Pilot design and failure](docs/research/review-20261003/gradient-hop-pilot-20261005.md).
[Failed-run retention](run_data/ghb-20261005/failure-retention-receipt-20261005T0810.json),
[repaired-package checks](run_data/ghb-20261005/repaired-package-check-20261005T0812.json),
[unapproved replacement proposal](run_data/ghb-20261005/relaunch-proposal-20261005T0812.json).

## October 5 original W3: complete and retained

All16 full14400-second science arms and five separate qualifications reproduce
EXACTLY in isolated own-frozen replay. Original progress is **48/64**, W3 **16/16**.
Manager2937160, infra2940437 and all4 GPU lanes2940438/39/40/41 are
COMPLETED0:0 at16:48:05Berlin. W3 manager ended16:47:52Berlin.
W3 initial means N0.20396854608770004, SGR0.14584689403397844,
NP0.19387169190537487 favor SGR descriptively; NP wins two initial cases.
Both separate repeat pairs favor SGR. Complete two-topology two-seed means
N0.18203265144653696/SGR−0.02644521683726578 favor SGR; W3L1 alone still favors N.
No population ranking or component causality follows. NP has no repeat.
All18 completed W1–W3 SGR science arms accepted0; the new W3L4 SGR arm
executed4 physical trials. Preserve full horizons.
New science14+46 files hash-match; runtime83 files and21 actual A100/4CPU/
32GiB-request environment/source-clock/entry0 checks pass. Terminal184 files,
exact accounting, own drivers and frozen W3 predecessor gate pass with no failed lanes.
All prior snapshots and158 source files stay preserved.16 complete curves are exact.
W3 actual239036GPU seconds; W1/W2/W3 closed total716991GPU seconds
under original1120560 ceiling. W4manager2937161 remains PENDING eligible
October6midnightBerlin; no W4GPU IDs. Own infrastructure/qualifications remain required.
Original cutoffOctober7 23:59:59Berlin and all original authority unchanged.
[Current W3 results and retained closure](docs/research/review-20261003/wave3-results.md).
[Fresh preservation audit](run_data/october3-20261003/wave3-final-preservation-20261005T1452.json).

## October5 PBS: closed and retained

Both full14400-second PBS selected historical contexts reproduce EXACTLY under
own frozen remote/local validation. S1 W2L3 endpoint0.44493178357691315 and S2
W2L4 endpoint0.5494785409535149 lose all3 matching N/SGR/NP anchors on each case.
Selected cases and different allocation dates establish no population ranking
or component causality. Recorded32267/27302 accepted merit moves are not distinct
feasible endpoint gains; each has72 exact transitions,0gradients/0donor renewals.
Renewal remains unexercised. Best0.898/10.261seconds before horizon; preserve full horizons.
S2 actualreturnOctober5 05:40:21.882019Berlin. Manager2940345,infra2940347 and
GPU2940348 all COMPLETED0:0; GPU ended05:40:27,manager05:40:30.
Actual29698GPU seconds=8.249444GPUh including10 infrastructure, within own36240cap
and human15hceiling. Own terminal/driver/runtime/accounting and source/nonce/ownership
checks pass. Two science snapshots172files,qualification78 and terminal55 include
290unique own evidence files;92ownsourcefiles preserved. Eight complete matched
curves reproduce exact contexts/endpoints with0newObjectivecalls. All prior sources,
failed/expired bundles and submitted366ZIP remain hash-verified.
Source48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249 and
package244d9cf73d368e9c12569be802f021ea6a428ca9de98b79a378dd9c8c946f629 unchanged.
Science and local retention closed before08:15/09:00; no authority extension.
[Complete results, comparisons, mechanisms and retained closure](docs/research/review-20261003/block-basin-results-20261005.md).
[Full closure audit](run_data/pbs-20261004/final-audit-20261005T0410.json).
2169 tests pass, three expected fixture warnings in157.42seconds; artifact,
doctor,24-campaign graph,source/evidence/submission hashes and all eight curves pass.
OriginalW3all4lanes/manager RUNNING,W4 PENDING; heartbeat stays ACTIVE through
original terminal retained closure. No new scheduler submission or source edit.

## October 4 observations: W2 complete and retained

All six W2 jobs are COMPLETED0:0. All16 full14400-second science arms and
five qualifications reproduce locally under their own frozen validator.
Original32of64 full arms are validated and retained. W2 used238887GPU seconds
(66.3575GPU hours); W1+W2 used477955seconds (132.765278GPU hours).
SGR wins W2L4; NP leads the complete four-topology initial mean, influenced
by L3. Omitting L3 favors SGR. Both separate W2 repeat pairs favor N.
Keep initial, repeat-only and two-seed subset summaries separate; NP has no repeat.
All12 completed SGR science arms across W1/W2 accepted zero proposals.
Exact terminal/runtime/result/driver and own frozen W2 predecessor checks pass.
W3 has started; W4 remains PENDING. Future admission remains conditional; see W3 startup above.
FIFTH3 is now closed: all three jobs COMPLETED0:0, three full science arms
and qualification exactly own-frozen validated and retained. H10 endpoint
0.3310533034481628 has no matching baseline. Actual repaired pilot use44872GPU
seconds; cumulative pilot45743seconds including the first failed871.
[Complete F5 results and retention](docs/research/review-20261003/fifth-lane-results-20261004.md).
Sources, schedules, ceilings and submission366 are unchanged; monitoring is active.
[Complete W2 science, accounting and retained evidence](docs/research/review-20261003/wave2-results.md).
[Full W2 audit](run_data/october3-20261003/wave2-audit-20261004T1544.json):2149 passed,
three expected fixture warnings; source, hash,16-curve, artifact and runtime checks pass.

## October 4 fifth-lane repaired relaunch: closed and retained

The human explicitly approved fixing the validator and starting a fresh fifth
lane now. FIFTH3-20261004 is frozen in `run_data/fifth-20261004/frozen-v1`, source
7f0b72f0dc7c24ba6c74573bcb70e4a15aab10631b35bf82696706af305a7dba,
authorization TRUE. Its remote root is
`/mnt/lustre/work/gehler/gfh527/learn2design/fifth3-20261004`.
The same F5 ZIP and three full four-hour cases remain unchanged. The repaired
validator reproduces the old qualification in isolation:100 trials,8 improving
feasible children and4 verified native continuations, with zero new Objective
calls. All130 focused method/validator/campaign/controller checks and2,149 repository
tests pass, with three expected fixture warnings.
Live exact Galvani target, dependencies, capacity and source checks pass.
Manager2939342 and GPU2939344 COMPLETED0:0; own infrastructure2939343 COMPLETED0:0 in10 GPU
seconds and validated before GPU2939344 started October4 07:41:39 Berlin.
The immutable ledgers and actual scheduler ownership/source/nonces match.
F5-S1 and F5-S2 pass own remote frozen validation and exact isolated local
replay at full 14400-second horizons: 0.24897519631742412 and
0.41073863382079284. Each loses to all three matching historical anchors on
its selected W1L1/W1L2 topology/base/optimizer context. Sources and allocation
dates differ. Two selected contexts do not establish population ranking or
component causality; H10 has no matching baseline.
All three full science arms and the separate qualification reproduce exactly
under their own frozen validator. F5-S3 H10, topology143798382/optimizer503003,
finished at0.3310533034481628; no matching baseline exists. Each full case
records100 direct trials,64 archive evaluations,8 new parent-improving feasible
insertions,0 archive clones and4 verified age-one updates. Mechanism execution
does not establish endpoint benefit or component causality.
Three science snapshots hash-verify87 result/driver files; qualification29 files
and terminal60 allocation files include prior overlaps. Nine complete curves
reproduce exact endpoints, with zero new Objective calls. All90 own source files
remain verified. Actual S3 return20:09:15.120186 Berlin; best52.990114seconds
before horizon. GPU2939344 ended20:09:21, manager2939342 ended20:09:22.
Actual repaired pilot44872GPU seconds=12.464444GPUh including10 infrastructure;
first failed871 plus repaired44872 equals45743seconds=12.706389GPUh.
Exact ownership/source/nonce/accounting, own terminal/driver/scientific closure,
runtime/environment and full hash-matched transfers pass. The original W3/W4
managers remain PENDING at20:37:24 Berlin; monitoring stays active.
[Complete F5 results, mechanisms, comparisons and retained closure](docs/research/review-20261003/fifth-lane-results-20261004.md).
[Full F5 closure audit](run_data/fifth-20261004/final-audit-20261004T1845.json):2,149 tests pass,
three expected fixture warnings; sources, hashes, curves, runtime and artifact checks pass.

All results and terminal retention finished before the frozen science cutoff
October5 02:15 and retention bound03:00. The repaired pilot reserved one extra
GPU with a53040-second ceiling=14h44;
including the first attempt, the pilot ceiling is53911seconds=14h58m31. The
original four-wave campaign keeps its4-GPU/1120560-second ceiling, combined peak5.
No automatic retry/replacement, released-job cancellation, upload, commit/push or
cleanup is authorized. The existing October7 heartbeat stays active for pending original W3/W4 managers.
[New authorization, frozen schedule and evidence](docs/research/review-20261003/fifth-lane-relaunch-20261004.md).

The first attempt remains preserved: manager2939003 and GPU2939005 FAILED1:0 at
October3 22:23:08 Berlin; infrastructure2939004 COMPLETED0:0. Total871GPU seconds,
zero full science arms,68 hash-retained files. The original validator failed on
an empty archive's JSON-encoded infinity. FIFTH2 corrected-v3 source804176af...
remains unlaunched, authorization FALSE and its old00:35 window expired. This
new human request authorizes a separately frozen revised plan, with fresh nonces.
[Original failure and repaired replay](docs/research/review-20261003/fifth-lane.md).

## October 3 local landscape teaching preview: completed

A standalone viewer compares the three submitted policies on a real
two-reflectivity restriction of public donor `a4486bd98582c3fb58f2b94b`.
The CPU measured 169 grid points, 42 feasible, with 504.85 scored seconds.
Recorded main-loop batches: round 1 130, round 2 2, round 3 2; candidate replacements
retain evaluated parent identities. The 180-second teaching targets, fixed 192
coordinates and omitted expanded screening in rounds 2/3 prevent official
performance conclusions. Failed screening raw is retained. No cloud action or
submission change occurred. The full audit passed 2,123 tests; browser controls
and stopped playback were checked.
[Scope, receipts and reproduction](docs/research/2026-10-03-rounds-visualization-preview.md).
Viewer: `run_data/rounds-visualization-preview-20261003/index.html`.
The corrected viewer separates each round's map and curve and explains the
initial unrecorded interval. An additional bounded phase slice measured 324
points, 197 feasible, in 313.70 scored CPU seconds; `phase.html` shows its narrower
interference structure without borrowing the unrelated mirror-slice paths.
Periodic low regions do not establish independent full-space basins. Invalid
probe and interrupted source-drift attempt are retained separately.

## October 3 corrected four-wave schedule: W1 and W2 complete

W2 manager2937159, infrastructure2939071 and all four lanes2939072/73/74/75
completed0:0; manager ended October4 16:54:51 Berlin. All16 full science arms
and five qualifications reproduce locally; original campaign32of64.
Complete initial equal-topology means:N0.3014246976529906,
SGR0.27204130440865276,NP0.18609998357809618. SGR wins L1/L4, N L2, NP L3.
Omitting L3 changes the mean winner from NP to SGR; keep influential-case sensitivity.
Separate repeats favor N on both L1/L2. Repeat-only means:N0.26321552137203635,
SGR0.3421270695085869. Average seeds within each topology then weight L1/L2
equally: N0.2619362290350998, SGR0.302611612282923. NP has no repeat.
Four fresh cases and two pairs do not establish stable population ranking or
component causality. Both W1 repeats favored SGR; keep the approved schedule.
All12 SGR full science arms across W1/W2 accepted zero proposals.
N/SGR's L4 best arrived3.706/3.941seconds before horizon; preserve full horizons.

Final47 science files and184 allocation files hash-match. Across six W2 science
snapshots254 result/driver files cover16 full arms;16 complete curves reconstruct
exact endpoints without new Objective calls. Actual W2 aggregate238887GPU seconds
includes qualification, preparation and validation. W1+W2 total477955GPU seconds
is within the independent1120560-second ceiling. Exact identity/nonce/source,
terminal/runtime/result/driver and own frozen W2 predecessor checks pass locally.
W2 passes W3's predecessor gate; admission still requires W3's own checks.
W3/W4 managers remain PENDING at22:03 Berlin; no future GPU IDs are inferred.
[Complete W2 results, sensitivity, evidence and accounting](docs/research/review-20261003/wave2-results.md).

**W1 is complete and retained.** At October3 20:17:18 Berlin, infrastructure
2937162, N2937163, SGR2937164, NP2937165, paired-repeat2937166 and CPU manager
2937158 are all COMPLETED exit0:0. The manager ended at20:16:34. All16 full
science arms and five qualifications reproduce locally under their own frozen
validator. The413 unique result/allocation evidence files hash-match, alongside
158 frozen execution-source files. Exact terminal accounting and own frozen
succession/runtime checks pass, with no new Objective evaluations.
[Complete W1 results, curves, accounting and timetable](docs/research/review-20261003/wave1-results.md).
[October7 planning review: replication, mechanism gaps and addition costs](docs/research/review-20261003/october7-planning-review.md).

Four-topology initial mean losses: N0.2627111392, SGR0.3159825185,
NP0.2282958172. N wins L1/L4, NP wins L2, SGR wins L3. Removing L2 changes
mean winner from NP to N. SGR wins both separate paired repeats, but averaging
seeds within L1/L2 then equally weighting topologies still favors N0.1860492276
against SGR0.1956598499. NP has no second-seed result. All six SGR science arms
have zero insertions. **Keep broader coverage and the approved paired repeats.**
Four topologies do not establish a stable population ranking or justify an upload.

Actual W1 aggregate allocation:239068 GPU seconds=66.407778 GPU hours, including
infrastructure/qualification/validation; peak four GPUs. W2 manager2937159 began
October4 00:00:02 Berlin. W3/W4 managers2937160/2937161 remain
PENDING, eligible October5/6 midnight. These are submitted CPU managers, with
conditional future GPU admission. W1 and W2 pass their own successor predecessor closure gates.
The frozen science finish bounds are October5 10:00, October6 14:00 and October7
23:14:59 Berlin. W2 GPU IDs are registered above; no W3/W4 GPU IDs exist yet.
Eligibility is not a guaranteed start.
[Exact deployment](docs/research/review-20261003/relaunch.md).

Corrected authorized source:
2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc.
The launch occurred October3 03:23 Berlin. Original CPU manager2937147 failed
before GPU work; specifically approved pending jobs2937148/2937149/2937150 were
individually verified and cancelled. All four old jobs are terminal with zero GPU
seconds; original frozen source, logs and exact accounting remain retained.
[Initial failure and correction](docs/research/review-20261003/launch.md).

The approved four-wave schedule contains64 full science arms and16 outcome-blind
fresh topologies, with method-slot rotation and separate paired N/SGR seed repeats.
W1/W2 completed32 arms/eight topologies; remaining32 arms/eight topologies stay planned.
Maximum reservation311.266667 GPUh; each wave reserves up to19h45 after allocation.
Authority ends October7 23:59:59 Berlin, with45min final retention allowance.
[Schedule and succession gates](docs/research/review-20261003/schedule.md).
Healthy released siblings survive failures; incomplete waves prevent later GPU
admission. Late starts never truncate full horizons. Allocated managers own
succession and retain validation/accounting independently of desktop SSH.

Forty-three focused correction regressions pass. Source/control/runtime checks
pass; refreshed repository audit passes2123 tests with three expected fixture
warnings. The30min heartbeat remains active through October7; prior October2
heartbeat stays paused. Submission366 and all retained raw/source remain unchanged.
Gdistinct is unqualified and excluded. No upload, commit/push or cleanup occurred.

## October 2 three-method campaign: complete and retained

**SGR wins both fresh cases.** Equal-topology K2/K3 mean feasible endpoint loss:
SGR **0.0372242839**, N **0.0565244128**, NP **0.1179309155**.
SGR minus N/NP is **−0.0193001289 / −0.0807066316**. Lower is better.
All nine full science arms and three separate qualifications are hash-retained
and reconstructed with each own frozen validator, without new Objective calls.
[Final report, comparisons, curves and accounting](docs/research/review-20261002/final-results.md).

| Case | N — current submission | SGR — repaired physics-guided candidate | NP — no-probe control |
|---|---:|---:|---:|
| Selected J2, optimizer seed 301003 | 0.3466378844 | **0.3262221518** | 0.4102116863 |
| Fresh K2, optimizer seed 302002 | 0.1875068478 | **0.1605645516** | 0.3180064028 |
| Fresh K3, optimizer seed 302003 | −0.0744580222 | **−0.0861159839** | −0.0821445719 |

J2 remains a selected-topology seed replication, excluded from the fresh mean.
K2/K3 are two consecutive unfiltered draws, with one optimizer seed per topology.
This supports SGR's complete policy on this small A100 panel. It does not establish
hidden-case generalization, H100 transfer, insertion benefit or isolated probe causality.
SGR has zero insertions across all three science cases. K2's four physical trials
were feasible but worsening; K3's four model proposals were rejected before trial.
K2/K3 probe events changed none of the captured optimizer-state arrays. All method
pairs diverged before probes after 130 matching value/feasibility batches.
[Full fresh-case evidence and updated curves](docs/research/review-20261002/fresh-progress.md).
[Separate J2 seed comparison](docs/research/review-20261002/j2-progress.md).

**All 15 registered jobs are terminal; exact campaign queues are empty.** N2934118
completed October 2 **22:59:33 Berlin**; SGR2934203 completed October 3 **00:01:45**;
NP2934254 completed **00:10:50**. Their CPU managers completed at22:59:39,
00:01:55 and00:10:55 respectively. No further run is scheduled under this campaign.
Actual aggregate use: **134,952 GPU seconds =37.486667 GPU hours**, including
54 seconds of historical failures/infrastructure. This is below the conservative
43.328889-hour ceiling and approved60-hour budget. Peak science GPUs: three.
[Actual timing and original bounds](docs/research/review-20261002/schedule.md).

Original source `4ce73d8b8c8161b27876ecdf373e8fa6e1100a3a3bc391ffc3be7bd725694561`;
SGR source `b8756027857a5627f6cd64251c7d2ef67f9c0e9c86be97e1ef82aa1545f59bcb`;
NP source `b67e00376d1571a612a3966502937d80197d443b31c2cb8a350f71a106330340`.
All source files, exact method ZIPs, seeds and full14,400-second horizons remain
preserved. Original SG2934119/NP2934120/R22934121 and binding gate2934135 failed
CUDA before Objective; no scores exist for those failures. Device NP2934204
expired DEADLINE without allocation/evaluations. Original/device/later NP
infrastructure passed. Node exclusion restored visibility without proving CUDA's
exact cause. No cancellation occurred; the separate late two-lane proposal was
never authorized or launched. Submitted366 and prior closed campaigns remain unchanged.
[Source-bound relaunch and terminal receipts](docs/research/review-20261002/relaunch.md).
[Historical failures](docs/research/review-20261002/runtime-failure.md).
[Updated supported research lessons](docs/agents/research-approach.md).

Repository audit: **2075 passed**, with three expected fixture warnings; artifact,
doctor, current campaign graph, compilation and diff checks passed. The
[retained closure checks](run_data/october2-20261002/final-retention/checks.json)
bind source, raw, figures, reports and terminal accounting. The heartbeat pauses
after this all-terminal retained closure. No resource extension is authorized.

## Final four lanes and repaired SGR: both campaigns closed

**All seven exact jobs are terminal and retained.** SGR **2932864** completed
`0:0` at **October 2 04:05:30 Berlin**, the final job. All **12 complete science
arms** and **six separate qualifications** reproduce under their own frozen
validators, with zero new Objective evaluations. Both original SG failures and
five unstarted assignments remain preserved. Exact campaign queues are empty;
no subsequent compute is scheduled under those closed campaigns. Submitted N366 stays unchanged.
[Complete final report, curves, sensitivity and exact accounting](docs/research/final-round-20261001/final-results.md).

**N beats B on the complete four-base initial-seed panel:** means
**0.2608297555 / 0.3402858353**, B minus N **+0.0794560798**. N wins three
of four cases; every leave-one-base-out mean still favors N. B exercised all
32 saved chains through eight epochs on every full case, with no recorded
mechanism failures. This breadth/depth bundle did not improve the measured mean;
component causality remains unresolved.
[Complete original four-base panel](docs/research/final-round-20261001/four-base-results.md).

**Repaired SGR is an exploratory challenger on its three common complete bases.**

| Common base | N | B | SGR |
|---|---:|---:|---:|
| J2 | 0.3945462163 | 0.4008468009 | **0.3432410081** |
| J3 | 0.1589104554 | **0.1324681250** | 0.1604290193 |
| J4 | 0.1747569658 | 0.4140422373 | **0.1706303570** |
| Three-base mean | 0.2427378792 | 0.3157857211 | **0.2247667948** |

SGR wins two cases against each comparator. Mean SGR minus N/B is
**−0.0179710844 / −0.0910189263**; omitting any one common base preserves
both mean orderings. Without J2 the lead over N shrinks to **0.0013040225**.
Compare these matched three-base means; SGR has no J1 result.
This is a failure-informed exploratory amendment, not untouched SG confirmation.
SGR uses EPYC7742 versus N/B EPYC7302; CPU throughput, shared-node load,
unmeasured SGR seed sensitivity and H100 transfer uncertainty remain distinct.

**No geometry proposal entered the optimizer.** SGR recorded five models per
case, with 5/1/4 physical trials on J2/J3/J4 and zero accepted proposals. J2
trials were physically infeasible; J3/J4 trials were feasible but worsening.
Four J4 trials represent two distinct physical points. J3's repair rejected
four records of one unsafe chart candidate before physical trial and completed
the horizon. This verifies that branch, not the exact original J1 failure whose
candidate/Jacobian were unretained. Insertion and child-update paths remain
unexercised. Favorable full-policy endpoints do not establish insertion benefit.
SGR was already ahead of N on J2/J4 before its first sparse event. On J3,
its lead at three hours reversed by four; retain the complete horizon.

The separate J1 N repeat **0.1701212265**, versus initial **0.3151053846**,
differs by **−0.1449841581**. This shows seed sensitivity on one base without
estimating a distribution; it remains outside initial-seed means. Original SG
and repeated SG J1 both failed during the third LP guard before 14,400 seconds.
Original SG J2–J4 and both J2 repeats never started; no prefix substitutes for
an accepted endpoint, and original SG/SGR sources are not pooled.
[SG failure](docs/research/final-round-20261001/sg-failure.md),
[R2 failure and lost repeat coverage](docs/research/final-round-20261001/r2-failure.md).

| Exact job | Terminal state | End, Berlin | Allocated GPU seconds |
|---|---|---|---:|
| Infrastructure 2932093 | COMPLETED 0:0 | October 1 10:03:33 | 11 |
| Original SG 2932138 | FAILED 1:0 | October 1 14:05:15 | 14,091 |
| Original R2 2932140 | FAILED 1:0 | October 1 18:28:45 | 28,966 |
| N 2932137 | COMPLETED 0:0 | October 2 02:40:37 | 59,503 |
| B 2932139 | COMPLETED 0:0 | October 2 02:54:50 | 59,633 |
| CPU manager 2932092 | COMPLETED 0:0 | October 2 02:54:53 | 0 |
| Repaired SGR 2932864 | COMPLETED 0:0 | October 2 04:05:30 | 44,884 |

**Combined closure verifies 551 retained files**, including accepted raw,
qualification, failures, runtime, validators, control/driver/dispatch and logs.
Accepted science comprises **169 files / 12 arms**. Total settled allocation is
**207,088 GPU seconds / 57.524444 hours**, including both failures, below the
80-hour approval and frozen 76.4-hour maximum. Source, physical bounds, seeds
and full 14,400-second science horizons stayed immutable. Peak was at most four
GPUs. No retry, further replacement, cancellation, remote cleanup, upload, commit
or push. Saved headroom grants no additional launch authority.
[Combined retained closure](run_data/final-four-sgr-20261001/retention-closed-20261002T021319.832130Z.json),
[paired calculations and mechanism receipts](run_data/final-four-sgr-20261001/analysis/J2-J4-complete-20261002T021319.832130Z.json),
[complete curves and source-bound figure hashes](run_data/final-four-sgr-20261001/analysis/complete-curves-20261002-v3.json).

[Final repository audit: 2,058 tests passed, three warnings](run_data/final-four-sgr-20261001/verification/20261002T022418.008453Z/audit.json).

Original source: `83d4bfdcf25162d4de1dc16e8b18b8b6fca4ca6c24e3bc29a7e66cbdc6d5395e`.
Replacement source: `ce2b229ecad53b071562812b9da36f92b2251263ed915c86446b8f9af01787b7`.
[Original launch](docs/research/final-round-20261001/launch.md),
[authorized replacement](docs/research/final-round-20261001/replacement.md).
The 00:08–00:59 Berlin SSH gap remains retained; Slurm advanced without SSH,
and observation resumed without resubmission. The campaign heartbeat is paused after final
report delivery; this chat stays open. No further compute or submission action.

## Current overnight N/NR campaign

**All three lanes are complete and retained.** N **2930587** ended October 1
**07:37:22 Berlin**, NR **2930588** at **07:37:09**, and zero-GPU CPU analysis
**2930575** at **07:37:35**. All five corrected jobs are COMPLETED `0:0`.
The independent cluster workers and validators completed through the SSH
observation gap. No workstation connection or sibling progress was required.

The final stable snapshot retains **241 files / 44,015,480 bytes**, with remote
and local hashes agreeing. All six complete four-hour feasible endpoints
reproduce under the retained frozen validator and match their own driver receipts.

| Case | N | NR | NR minus N |
|---|---:|---:|---:|
| O1 | 0.1708508010 | **0.1645577563** | -0.0062930447 |
| O2 | **0.1838760292** | 0.2162723717 | +0.0323963425 |
| O3 | **0.1696224484** | 0.1722757850 | +0.0026533365 |
| Equal-base mean | **0.1747830929** | 0.1843686377 | **+0.0095855448** |

N wins two cases and the mean; keep N as the reference. Removing O2 reverses
the mean to NR−N **-0.0018198541**. Removing O1/O3 favors N by **+0.0175248395**
and **+0.0130516489**, respectively. Three single-seed bases do not establish a
stable population effect or support promoting this NR policy. All NR arms
activated 64×24 refinement with its cost inside the native scientific clock.
N led O1 early but lost at four hours; NR led O2 at three but lost at four.

CPU analysis preserves 33 existing labels with cohorts separate and evaluates
**9/9 prospective N forecasts, zero gaps**, using three rules frozen before
endpoints. Local prefix/timestamp/hash reconstruction passes. At three hours,
recent-rate MAE is **0.0059256292** on these three cases. At O2's two-hour cutoff
its preceding 15-minute gain was zero, yet later gain was **0.1706577155**.
Continuation forecasts do not establish restart or branch-allocation value.

[Final results, complete plots, sensitivity and forecast evidence](docs/research/overnight-20260930/final-results.md).
[Closed final retention and terminal accounting](run_data/overnight-20260930/campaign-galvani-corrected/retained/20261001T053955.470099Z/retention-receipt.json).
[Earlier two-pair snapshot](docs/research/overnight-20260930/O2-interim-results.md).
[Verified launch receipt](run_data/overnight-20260930/launch-verified.json).
Final repository audit: **1,959 passed**; artifact, doctor, current graph, compile
and diff checks pass. [Audit receipt](run_data/overnight-20260930/paired-report/repository-audit.json).

Lifetime allocation usage is **90,613 GPU seconds / 25.170278 GPU hours**,
including all original failed GPU jobs and both corrected qualification jobs,
below the approved **104,400 / 29h** cap; peak two GPUs. Six full scored science
arms account for 86,400 seconds. Corrected infrastructure **2930576** used 2s
and NR qualification **2930577** used 890s; settled qualification total is 2,526s.

Initial mechanics **2930466** and **2930467** failed on GPU allocation before
scoring; no scientific outcome follows from those failures. Their 54 terminal
GPU evidence files are hash-verified locally. Initial GPU usage was **1,634s**;
new infrastructure plus qualification adds **892s** (settled total **2,526s**). Exact old CPU **2930464** was cancelled with
explicit approval and verified zeroelapsed accounting.

[Failure evidence and approved corrected-source amendment](docs/research/overnight-20260930/qualification-failure.md).
The new source is
`4c1afdd7c78a102dbfbdc45a0eae61bf03a54c9f021a94f9a6cccbe4c249e7ef`.
It restores the successful earlier runtime configuration and gates its identity
before evaluation, referring to retained historical exact-N qualification.
Both packages and six full science assignments stayed unchanged. No relaunch,
retry, replacement, further cancellation, remote cleanup, cluster switch or
upload occurred. Submitted N (366) remains unchanged; hidden-case ranking and
H100 transfer remain unverified. The overnight report is complete before 10:00;
the heartbeat stops after final delivery. No further compute is authorized.

## Completed second-seed repeats (September 30)

**All four authorized N/R repeats completed 0:0, are retained and validate
against frozen source. Keep N, already submitted as 366.** The last science
allocation ended at **13:53:33 Berlin**, before the 13:59 deadline. Final
campaign closure and analysis finished after the deadline; no replacement upload.

| Repeat | Exact job | Seed | Complete feasible endpoint | Completion, Berlin |
|---|---|---:|---:|---|
| F1 N | 2928374 | 930101 | **-0.0630782866** | 13:21:58 |
| F1 R | 2928373 | 930101 | -0.0436343483 | 13:15:21 |
| F3 N | 2928375 | 930103 | **0.0926970210** | 13:45:08 |
| F3 R | 2928376 | 930103 | 0.1751702685 | 13:53:33 |

N wins both repeated pairs. Repeat-only F1/F3 means: N **0.0148093672**,
R **0.0657679601**, difference **-0.0509585929**. Average repeats within each
topology, then weight F1/F2/F3 equally: N **0.0396932200**, R **0.1557772220**,
difference **-0.1160840020**. Leaving any topology out still favors N.
Keep initial-seed and repeat-only analyses separate; these repeats are not
new topologies, and no F3-S or S repeat is imputed. R is the refinement
challenger; S is the previous-submission comparator (213).

[Final repeat comparison, complete curves, raw traces and lessons](docs/research/2026-09-30-round3-repeat-final-results.md).
[Retention closure](run_data/round3-repeat-20260930/retention-closed.json)
binds all four arm closures, 29 retained files per arm, exact accounting and
support/dispatch/runtime-reuse receipts. Remote/local hashes match; the retained
frozen validator reconstructs every endpoint and matches on-node validation.
Driver completion and controller outcome/terminal hashes agree. Frozen source:
`4f9cb34cdaa036a717e2e96bf37accbe3f8acdac8e3a702348138d21b9a5dd38`.

All starts were admitted, with zero entry evaluations and complete 14,400-second
scored horizons. Science allocations used 14,687 / 14,681 / 14,670 / 14,664
seconds (F1 R/N, F3 N/R), each below 16,800. Infrastructure 2928369 completed
0:0 and used 70 seconds; exact unchanged runtime boundaries were qualified.
Total **58,772 allocated GPU-seconds** is below **67,440 authorized**;
scored science usage is **57,600 seconds**. No retry, replacement, cancellation,
shortening, remote cleanup or automatic upload. The four-repeat heartbeat was
deleted after final retention and validation; the old campaign monitor remains closed.
Final repository audit: **1,821 passed**; artifact, doctor, campaign graph and
compile checks all pass. The complete curves and values render in the review page.

F1's N-minus-R gap shrank from -0.401475 initially to -0.019444 in the repeat;
R's final best discovery arrived nine seconds before its budget ended. Repeated
ordering does not establish a stable margin. Preserve the dated
[13:05 incomplete snapshot](docs/research/figures/round3-repeat-20260930/loss-so-far.png)
separately from [complete curves](docs/research/figures/round3-repeat-20260930/loss-final.png).
H100 transfer and hidden-case ranking remain unverified.
[Exact prepared submission options](docs/research/2026-09-30-submission-options-and-repeat-reading.md)
remain available; current upstream static validation passes N/R/adapted-S,
while historical exact 213 is preserved and fails its direct-subclass check.

## Submission and next decision

**Submission 366 (N) was received for Public Round 3 at 02:51 Berlin:** portal
status **Submitting**, no score yet; an organizer will run it soon. The user
explicitly authorized this early submission of the strongest current candidate.
[Exact artifact and policy](submissions/current/manifest.json),
[upload and validation receipt](run_data/round3-submission-N-20260930/portal-submission-366.json),
[decision and deployment limits](docs/research/2026-09-30-round3-N-submission.md).
The unchanged tested N ZIP is `3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
Submission 213 remains preserved: Round 2 score **0.178576, rank 10/60**;
[previous exact manifest](submissions/history/submission-213.json).
The earlier deadline panel nominated R. The completed independent fresh panel
now favors N on both cases and their mean. The completed F3 supplement also favors
N; final scientific review supports keeping the exact N already submitted as 366.
[Final comparison, sensitivity and retention](docs/research/2026-09-30-round3-final-results.md).
H100 transfer remains unverified.
The user's September 29 direction is to use Round 3 as a development checkpoint:
target a different, credible method with plausible performance upside and useful
hidden-evaluation information, then continue improving it before the final deadline.
S (submission 213) remains the original-panel comparator; retaining it is not
the default Round 3 recommendation merely because local superiority is uncertain.
Novelty alone does not establish expected improvement. The approved panel is
closed; distinguish candidate evidence, information value and deployment readiness.

Round 3 closes September 29 AoE (September 30, **13:59 Europe/Berlin**);
the final deadline is October 15 AoE. See the
[official timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline).
H100 transfer remains unverified. N passed current upstream static validation and
three complete local cases; these do not establish official-container success or
hidden leaderboard rank. Only the last entry before the monthly deadline is
evaluated. This authorization covered one N upload; further uploads require approval.

## Approved Round 3 Galvani campaign

**Three independent one-GPU lanes have completed on Galvani.** The user requested
independent scheduling if the old bundle had not started. Exact bundle **2925981**
was still pending with zero elapsed and no workers; it was cancelled at **16:25:13
Berlin**. [All 25 mutable files and accounting are retained](run_data/round3-preparation-20260929/campaign-galvani-driver-fix/retention-cancelled-bundle.json),
with zero additional GPU usage. Its source and raw remain immutable.

The [current plan](docs/research/evidence/2026-09-29-round3-independent-plan.json)
keeps the same S/N/R ZIPs, seeds, nine assignments and **six complete four-hour
science arms**. Each lane independently runs mechanics, F1, validation, F2 and
final validation on the compute node. It needs no SSH connection or cross-lane
start barrier. Each allocation is **1 GPU / 4 CPUs / 32GiB / 09h45**. Latest
admission is before **21:00 September 29 Berlin**, final validation **06:45
September 30**, candidate freeze **08:00**. The prior 10:00 upload target was superseded by the user-authorized
N upload at 02:51; no further upload is authorized. Scheduler admission is not guaranteed; full horizons are
preserved for admitted lanes. No scientific retry or replacement is authorized.

| Lane | Exact job | Terminal state, September 30 Berlin |
|---|---|---|
| S | 2926282 | COMPLETED 0:0 at 01:01:54 on galvani-cn221 |
| N | 2926283 | COMPLETED 0:0 at 01:04:45 on galvani-cn226 |
| R | 2926284 | COMPLETED 0:0 at 01:13:20 on galvani-cn213 |

**All six full science arms are complete and validated.** Complete raw,
controller outcomes, driver receipts and exact terminal accounting are locally
retained; all 147 files passed remote/local hash checks. The
[original retention closure](run_data/round3-preparation-20260929/campaign-galvani-independent/retention-original-closed.json)
closes this original panel. Supplemental retention is also closed separately.

| Feasible endpoint loss, lower is better | S | N | R |
|---|---:|---:|---:|
| F1 | −0.1642674522 | **−0.3980800109** | 0.0033944974 |
| F2 | 0.3494340149 | **0.3210297116** | 0.3235969838 |
| Two-case mean | 0.0925832814 | **−0.0385251497** | 0.1634957406 |

N wins both cases, improving the mean over S by **0.1311084310** and over R by
**0.2020208903**. Leaving either case out preserves N's lead. R gains **0.0258370311**
over S on F2, but its larger F1 loss leaves its mean **0.0709124592 worse than S**.
This fresh panel does not confirm the earlier R nomination. The separately
reported F3 supplement also favors N. Two topologies and one
optimizer seed each do not establish hidden-score performance or repeatability.
[Results, sensitivity and exact evidence](docs/research/2026-09-30-round3-original-results.md).

F2 scored starts were September 29 **21:01:47 / 21:04:36 / 21:13:12 Berlin**.
All nine runtime compatibility fingerprints match, with constant GPU identity
within each lane. Cross-lane node/CPU/time differences remain possible confounders.
Original allocated usage is **90,711 GPU-seconds**, including all 58 pre-science
seconds, below the original **105,600** authorization. Hard allocation ends
**02:23:21 / 02:25:52 / 02:34:53** were unused limits, not completion times.

The user also approved a **fourth independent lane**, exact job **2927241**.
It **COMPLETED 0:0 at 06:05:19 September 30 Berlin on galvani-cn226**,
allocation start **21:56:17 September 29 Berlin**.
F3-N scored from **22:00:31** for its full four hours and completed successfully:
feasible loss **−0.0354388265**. Its complete raw and driver validation receipt are
retained, hash-verified and pass the frozen-source local validator.
[Immutable F3-N validation](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retained/pair/F3-N-local-validation.json).

F3-R began scoring at **02:05:11.935766 September 30 Berlin**, with zero entry
evaluations, matched source/assignment/runtime hashes and a nonempty trace.
[Immutable R start validation](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retained/pair/F3-R-start-validation.json)
confirms the same GPU as F3-N and the common runtime compatibility fingerprint.
R completed its full four-hour arm with feasible loss **0.1525389467**;
on-node and frozen-source local validation passed. Both arms used the same GPU
and CPU affinity. All **38 supplemental files** are retained and their hashes
reverified remotely and locally, including driver completion, controller outcome,
logs, raw and exact terminal accounting. The
[supplemental retention closure](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/retention-supplemental-closed.json)
is complete. Hard allocation end **07:11:17** was an unused limit.

| Supplemental common-case comparison, lower is better | N | R |
|---|---:|---:|
| F3 | **−0.0354388265** | 0.1525389467 |
| Three-case F1/F2/F3 mean | **−0.0374963753** | 0.1598434760 |

N wins all three common cases and their mean by **0.1973398513**; leaving any
one case out preserves N's lead. F3 was added after F1 and has no S arm; no S
value is imputed. Keep N (366). This is a small single-seed panel, with sequential
N-then-R timing and cross-lane node/CPU differences; hidden rank and H100 transfer
remain unverified. [Final evidence and candidate decision](docs/research/2026-09-30-round3-final-results.md).
The [supplement plan](docs/research/evidence/2026-09-29-round3-fourth-plan.json)
adds at most **36,000 allocated GPU-seconds** and peak **four GPUs**. Actual
qualification usage is **13 seconds** (one failed device-visibility probe plus
12 successful seconds), and its actual total is **29,355 GPU-seconds**;
combined actual campaign usage is **120,066**, below **141,600** authorized.
Its preregistered corrected ceiling is **33,541**, combined ceiling **139,129**
under the combined **141,600** authorization. The original three-lane caps remain
intact. No scientific retries or shortened arms occurred; no further upload is authorized.

The supplemental source is
`2bbf3652be4ac8cd037d5bbe55f790b660e164cd16f81a90044b08a854bd1270`,
prepared under `campaign-galvani-fourth-device-fix`; its [launch receipt](run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/launch-receipt.json)
and retained pair identity bind job **2927241**. Qualification **2927239** passed,
13 retained files validated. Failed qualification **2927233** remains retained and
hash-verified in `campaign-galvani-fourth`, with zero Objective evaluations.
The new controls exclude its device-visibility failure node `galvani-cn213`;
existing R on that node remains intact. The frozen 52-input/53-member source,
eight focused pair tests and all **1,812 audit tests** passed. Report F3 N/R as
additional evidence, separately from the frozen two-case S/N/R panel.

The [launch receipt](run_data/round3-preparation-20260929/campaign-galvani-independent/launch-receipt.json)
binds these exact identities and source
`e99b44d6c8536e3e31c2fcbab31931a72eec484b20171774303ca233e3ab7024`
to private remote root `.../round3-a 100-20260929-1630`.
[Local and frozen-source checks](run_data/round3-preparation-20260929/campaign-galvani-independent/local-audit.json)
pass **1,804 tests**, nine focused lane tests, archive/import/control checks and
artifact/catalog audits. [Source comparison](run_data/round3-preparation-20260929/campaign-galvani-independent/source-review.json)
confirms unchanged workers, validators, runtime policy, scientific ZIPs and assignments.
[Fresh preflight](run_data/round3-preparation-20260929/galvani-preflight/independent-1630.json)
and [staging readback](run_data/round3-preparation-20260929/campaign-galvani-independent/uploaded.json)
passed. Infrastructure **2926281 COMPLETED 0:0**, ten GPU-seconds, and its
[source-bound qualification](run_data/round3-preparation-20260929/campaign-galvani-independent/infrastructure-validation.json)
validated all 13 retained files. Actual usage before the three lanes is **58
GPU-seconds**. The prelaunch maximum was **58 + 3 × 35,100 = 105,358**; the approved
ceiling **105,588** stays below the original **105,600** cap, peak three GPUs.

The [launch and retention record](docs/research/2026-09-29-round3-galvani-launch.md)
preserves failed probes 2925626/2925662, held rollback 2925654, qualified gate
2925680 and failed bundle 2925682. That bundle stopped before any worker or
Objective evaluation; [all 26 files are retained](run_data/round3-preparation-20260929/campaign-galvani-cgroup/retention-bundle.json).
Gate 2925966 used ten GPU-seconds and qualified the later cancelled 1510 source.
Never recover or resubmit these terminal jobs. The local schedule-only
`campaign-galvani-later-start` proposal is superseded and must not be dispatched.

The earlier [expert synthesis](docs/research/2026-09-29-round3-decision-and-schedule.md)
nominated R before this fresh confirmation panel. N now leads the completed
original panel and completed F3 supplement; final review supports keeping N (366).
All campaign retention is closed; the heartbeat stops after delivery of this
decision. Retained raw preserve node/runtime/time provenance. H100 transfer remains
unverified. No cluster switch, further upload or remote cleanup is authorized. Submission 213 remains
unchanged. Historical source bundles, including the unapproved H100 proposal,
remain preserved.

## Completed overnight campaign

**NIGHT-REFINE-001 is complete.** All 17 allocations finished COMPLETED 0:0 and
are retained with raw, logs, controller outcomes and exact resource accounting.
All twelve full 14,400-second endpoints validate against the frozen source.
No failed or missing arms, or incomplete panels. Last allocation ended September
28 at **09:22:47 Berlin**. The retention heartbeat was deleted after complete retention; no new compute
or submission action is authorized by completion.

| Case | S | P | Q |
|---|---:|---:|---:|
| C2 | .183628 | .186363 | .179338 |
| C3 | .177397 | .412897 | .413447 |
| N1 | .194079 | .183624 | .184480 |
| N2 | −.060111 | −.030061 | .207845 |
| Equal-case mean | .123748 | .188206 | .246278 |

P/Q mean deltas versus matched S are **+.064457 / +.122529**. Stress deltas are
+.119117 / +.115880; fresh deltas are +.009797 / +.129178. Both methods win N1
but lose N2. P wins one of four cases; Q wins two. Keep submission 213.
Two stress cases and two fresh contexts filtered to 1–8 source powers, each with
one optimizer seed, do not estimate the hidden score or establish repeatability.

- [Final results and interpretation](docs/research/2026-09-28-night-refine-final-results.md)
- [Final checkpoint with all raw receipt links](run_data/night-refine/monitoring/final-checkpoint-20260928.json)
  and [complete analysis](run_data/night-refine/derived/summary.json)
- [Launch and exact registrations](docs/research/2026-09-27-night-refine-launch.md)
- [Preparation](run_data/night-refine/preparation.json), [deployment](run_data/night-refine/deployment.json)
  and [frozen source manifest](run_data/night-refine/prepared-eeae3efecbc5/manifest.json)
- Source `eeae3efecbc5d9f9c83842a20868611f5c7bd542f8dacac8137f87801201c71e`;
  archive `79ec7f5f3a30ca2469cf8aafecab9b19d677147c676be050dc91150843965748`.

## Recent completed evidence

| Campaign | Outcome | Detailed evidence |
|---|---|---|
| SUNDAY-POWER-001 | All 15 allocations retained; eight full A runs, six locally validated. Two 1–2 ULP reconstruction discrepancies remain provisional. Provisional equal-case mean .208957 versus S .159086; both replicate panels lose. | [Final review](docs/research/2026-09-27-sunday-final-review.md) and [closure](run_data/sunday-power/monitoring/final-checkpoint-20260927.json) |
| FRESH-PANEL-FU-001 | Eight full arms validated. S/U/F means .159086/.239771/.237404. U and F are harmful on this panel. | [F/U results](docs/research/2026-09-27-fresh-panel-fu-results.md) |
| FRESH-PANEL-H-001 | Three full arms validated; H lane 1 failed final serialization. Four-case H mean .150196 is provisional and concentrated in one large gain. | [H results](docs/research/2026-09-27-fresh-panel-h-results.md) |
| FRESH-PANEL-001 | Four complete S curves survived a post-run validator failure; eight dependent H allocations were cancelled before scoring. | [Failure and retention](docs/research/2026-09-26-fresh-panel-validation-failure.md) |
| FRESH-PAIR-001 | Seed 427: U .305777 versus native N −.003734. Seed 428 remains unused in this record. | [First read](docs/research/2026-09-26-followup-first-read.md) |

Initial S/H arrays match; pre-intervention trajectories can diverge under wall-clock
schedules. Local power gains do not establish a causal four-hour gain. Current
interpretation and decision rules live in the [research guide](docs/agents/research-approach.md).
Old F/U monitoring is paused; the completed Sunday heartbeat is stopped.

## Future development

The [fresh September 28 review](docs/research/2026-09-28-fresh-review.md) adds
raw probe/cost/trajectory profiling, a measured
[interactive explanation](docs/explainer/concept-lab/review-20260928/index.html), and an
updated living paper. Q's initial radii fail 40/40 acceptance attempts; P's
best probe point comes from model samples in 13/18 episodes. Those findings
do not erase unfavorable full endpoints or identify a causal loss mechanism.

**DEADLINE-PANEL-20260928 is complete; W = R nominated.** All 18 allocations
(one infrastructure smoke, five mechanics and twelve four-hour science runs)
finished COMPLETED 0:0 and are retained/validated. Final wave ended September 29
at **12:06:21 Berlin**. No failed or missing approved arms remain.

| Case | S | N | C | R | U |
|---|---:|---:|---:|---:|---:|
| G1 | .163749 | .184018 | .205537 | .192693 | .180642 |
| G2 | .153853 | .278134 | .162795 | .081416 | .404785 |
| Common mean | .158801 | .231076 | .184166 | **.137055** | .292714 |

R's common-case mean delta versus S is **−.021746**: G1 loses by .028944,
G2 wins by .072437. The frozen all-six selector durably nominated R. U's G1
lead among challengers did not generalize to G2. This is one seed per case and
selection on the same two cases, not independent confirmation or a rank forecast.

The separate three-case S/N panel has G3 S .411347 versus N .005269; means
S .242983 versus N .155807, delta **−.087176**. N's G3 gain drives that result;
R has no G3 measurement. Do not compare R's two-case mean with N's three-case mean.
R is a changed-method nominee for the user's Round 3 checkpoint objective;
N remains relevant. H100 transfer and a submission change are separate work.

Exact accounting totals **180,543 GPU-seconds (50h 09m 03s)** versus the approved
203,700 cap; peak concurrency was three A100 GPUs. All science starts preceded
10:30 Berlin. The exact campaign queue is empty and its observer exited.
The continuation heartbeat was deleted after complete retention.
Wave 5 / arms 12–14 were omitted as approved; no repeat, replacement, H100 run,
Codabench upload or cleanup occurred. All original authorization, source,
transport failures and mechanics recovery provenance remain preserved.

- [Final results and interpretation](docs/research/2026-09-29-deadline-final-results.md)
- [Raw-linked summary and all accounting](run_data/deadline-panel/proposed-20260928-1000/derived/final-summary.json)
- [Final checkpoint and 18 validation receipts](run_data/deadline-panel/proposed-20260928-1000/monitoring/final-checkpoint-20260929.json)
- [Immutable R nomination](run_data/deadline-panel/proposed-20260928-1000/selection.json)
- [Launch and recovery record](docs/research/2026-09-28-deadline-launch.md)

Use the small [local experiment harness](lab/README.md) for new methods. Its
public context and endpoint scoring do not inherit old S architecture, source
count, corpus novelty, precision, hardware, telemetry or advancement gates.
Campaign-specific modules remain for their recorded protocols and reproduction;
active frozen bytes, original validator outcomes and raw evidence stay unchanged.
The [constraint audit](docs/research/2026-09-28-self-imposed-constraints-audit.md)
explains the old boundaries; the [cleanup record](docs/research/2026-09-28-harness-cleanup.md)
records implementation and verification. Cleanup alone establishes no performance gain.

## Evidence navigation and limitations

- [Catalog](research_artifact/catalog/README.md), [current campaigns](research_artifact/catalog/current_campaigns.json),
  [experiment graph](docs/research/current-experiment-evolution.md)
- [September 27 retrospective](docs/research/2026-09-27-astra-retrospective.md),
  [night comparison audit](docs/research/2026-09-28-night-comparison-audit.md),
  [Round 2 results](docs/research/2026-09-20-round2-results-review.md)
- The living paper is `technical_report/main.tex`. `research_artifact/PAPER.md`
  and source snapshots are historical; EXP056–062 executed-source coverage is partial.
- Older EXP118–123 have source-specific retention limits. U420 job 2904809 lacks a
  verified terminal result in this record. These gaps authorize no resource access.
- Bulk raw arrays are ignored local data; remote WORK is not a backup guarantee.
- Research remote is private `SebastianBoehler/Learn2Design-2026-research`, branch
  `main`. No commit/push is part of this cleanup. System git/make hit an Xcode
  license issue; GitHub Desktop's bundled git and `.venv/bin/python` work.
