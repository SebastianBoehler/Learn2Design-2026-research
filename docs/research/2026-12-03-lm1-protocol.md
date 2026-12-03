# LM1 protocol: constructed starts with light mirrors (December 3, 2026)

Owner authorisation, December 3: "feel free to ... schedule and queue and start runs on your clusters again",
"when done feel free to run exp on the clusters again". Leonardo `aifac_p02_1675` only. Last experiment of the
campaign.

**Question.** DX1 found that Voyager-style template starts plateau at +0.16 (c6, c8) to +0.43 (c2, c9). The
[December 3 review](../../.journal/2026-12-03-clean-cut-review/lead/clean-cut.md) showed two confounds: every
template mass started at 200 kg, while our deep designs get +1.45 to +3.20 of loss from 3–8 mirrors below 0.1 kg,
and the power projection used the previous step's powers. Does removing both change where template starts end?

**Mac preflight (stock objective, x64).** On the c9 and c2 cap-calibrated templates, light ETMs, ITMs or SRM
(0.01–10 kg) with signal-recycling and differential arm detunings never beat the heavy start at fixed optics:
the best light setting is worse by 0.34 or more, and lighter wins by at most 0.05 at detuned points that are
themselves above +2.6 (`lead/preflight-scan.jsonl`, `preflight_read.py`). No fixed-optics light-mirror source
exists on these templates, so the paired pilot proposed in the review has no qualifying source. LM1 tests the
remaining route: joint optimisation of optics and masses from light-mass starts.

**Arms** (four Round 4 cases with templates: c9, c2, c8, c6; one run each; 64 rows; 14,400 s; lbox chart;
lr 0.005 → 0.0002 over 20,000 steps; settings of DX1's `o-*-lp` runs otherwise):
- `proj`: light-mass template starts, DX1's power rescale (isolates the mass change against DX1's heavy runs).
- `pen`: the same starts, power limits by penalty only (removes the stale-state rescale as well).

Starts: `lab/dx1/tstarts.py --mass light` sets each of the template's own mirrors (ETMs, ITMs, PRM, SRM, BS) to
0.01–1 kg with probability 0.5 (at least one), then locks as before; rows are kept in draw order, not by start
loss, because lighter starts score worse before optimisation.

**Controls.** DX1's heavy template runs on the same cases (existing raw, `dx1-20261130/raw`); no new control runs.

**Read.** Best feasible loss per run (fast core, re-checked on the stock objective), against the heavy plateau of
the same case and the DX1 chain-to-chain spread; for the best endpoint of each run, the in-bounds mass ablation
(light block to 200 kg) and the power caps. Reported as effect sizes per case; four cases support no population
claim. An endpoint that is deeper than the heavy plateau and loses depth under mass ablation is a constructed
optomechanical source. If none appears, DX1's negative extends to light-mass starts under both power treatments.

**Cost.** One 30-min debug job with 4 GPUs for the starts, then one 8-GPU job of about 4.3 h: about 36 A100-h.

## Additions, December 3, 15:50 Berlin (owner: "queue a few more experiments also across clusters", "also just on the mlcloud one queue a few runs")

**LM1 extension (Leonardo).** The three other cases with templates (c3, c4, c7), both arms, plus a second
optimiser seed (75) of both arms on c6 for the chain-to-chain spread: jobs 66076219 (`lm1-ts2`, starts) and
66076233 (`lm1-opt2`, 8 GPUs, 4:35). The first start job 66072490 completed 0:0 in 27 min and wrote
`tstarts-lm-{c9,c2,c8,c6}.jsonl`; start losses +1.1 to +4.7, as expected for light mirrors before optimisation.
About 36 A100-h more.

**GS1 fraction curve (Galvani).** GS1 planned global25 and global60 and dropped them before ten cases ran
([GS1 result](2026-11-29-gs1-result.md), line 84). global40 against ctl (−0.133 at 4 h) is our one confirmed
4-h gain, and the December 3 review showed that a 1,200-s screen cannot see this kind of method, so its
dose-response has to be read at native length. Arms: `--global-frac 0.60` and `0.25`, otherwise GS1-G's global40
line; ten Round 4 cases, official seeds, 14,400 s, one run each; GS1-G's tree, venv and submit controller
unchanged. Queue `sb/gs1g/queue/gs1g-frac`, ten lanes, first jobs 3193670–3193679, each finished job starts the
next task; task list `gs1-20261128/plan/galvani-frac-tasks.txt`. Controls: GS1-G's global40 and ctl on the same
cases and cluster (existing). Read: paired differences to global40 with bootstrap CIs over ten cases at 1, 2 and
4 h; one draw resolves about 0.06 per case. About 86 A100-h. Fair-share on Galvani was 0.31 with 552 jobs
pending on the partition at submission, so these may not start tonight.

## Addition, December 3, 22:45 Berlin (owner: "schedule and queue some more runs that will run then overnight")

**Fresh-start coverage dose (Galvani, GS1-G lanes).** The global phase races the 1,184 library transplants plus
`--fresh-starts` uniform resonant starts (default 256) until 40 % of the budget, then hands the 16 best distinct points
to S2fTX. The fraction curve showed the 4-h gain flat from 0.4 to 0.6, so the open lever inside the phase is what it
covers, not how long it runs. Arms: global40 with `--fresh-starts 1024` and with `--fresh-starts 0`, otherwise GS1-G's
global40 line; ten Round 4 cases, official seeds, 14,400 s, one run each. Twenty tasks appended under the queue lock to
`sb/gs1g/queue/gs1g-frac/tasks.txt` (lines 21–40, task list `gs1-20261128/plan/galvani-fresh-tasks.txt`); the ten live
lanes start them as the fraction runs end. Cluster `src/ct1` hashes match the repo. Control: GS1-G global40 (fresh 256)
on the same cases. Read: paired differences at 1, 2 and 4 h with bootstrap CIs (`lab/gs1/readout_frac.py`). Caveat:
more candidates in a fixed phase means less racing per candidate, so 1024 can lose; a monotone trend 0 → 256 → 1024
would say coverage limits the phase. About 86 A100-h; expected done late morning December 4.
