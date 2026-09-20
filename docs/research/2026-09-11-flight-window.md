# Flight-window performance campaign

As of September 11, 11:32 CEST, the user treats submission 213 as final for
Round 2. This running campaign develops Round 3 candidates. No automatic upload
or Round 2 replacement is authorized. Future plans have no calendar admission
cutoff; preserve already running frozen source and its recorded execution limits.

EXP118 science jobs 2869122/2869124 started at 11:15:48/11:16:12 CEST; both own
startup smokes passed. The complete 26-run plan is scheduled inside those two
allocations. EXP119 replacement preparation is superseded without launch because
the original jobs started before the pending-only replacement could apply.

The user has extended the research window to approximately24hours, covering a
12hourflight and uncertain connectivity in Shanghai. The operational requirement
is durable work already submitted to Slurm before departure, not a promise that
a laptop heartbeat will later obtain SSH access. At most twoA100s; no replacement
of submission213. EXP118 supersedes unlaunchedEXP117.

The prospective exact protocol and source live at
`run_data/exp118/prepared-repo/lab/public_panel/preregistration.md`. Both allocations
contain the complete sequence and frozen conditional decision. Initial10minGPU
mechanism checks exercise both changes; early publiccase2/3controls precede the
first1hnew-method comparisons. Remaining publiccache work and the combination
comparison are followed by three4hcontemporary paired comparisons. Full primary
candidate twice on fresh397/399, runner-up once on398. No reserved formalholdout.

The two mechanisms address distinct blind spots: donor truncation may remove
useful basins; immediate screening loss may misrank local improvement potential.
We test retaining64donorcenters instead of16, refining the top64screened points
with24gradient evaluations each before choosing16chains, and their combination.
All target-dependent work is timed. The inherited1024screen,16chains and mixed
correction-clock policy otherwise stay fixed. This is not the native optional
screen_cascade, which re-jitters promising candidates without gradient refinement.

The local/global search distinction in [Wales and Doye](https://doye.chem.ox.ac.uk/abstracts/jpc97.html)
inspires basin refinement; [Jamieson and Talwalkar](https://proceedings.mlr.press/v51/jamieson16.html)
motivates selective resource allocation. Neither paper predicts this experiment's
success. Our own EXP109 early-loss/late-win reversal motivates full4htests and
retaining a runner-up. Candidate rankings from different publiccasepairs are
priorities for further testing, not evidence one candidate is universally superior.

Rank1's official Round1mean0.0196743695 is an observed historical target. It does
not establish a lower bound, a success probability for our changes or performance
on new hidden topologies. Existing development results support a large improvement
over our prior submission on the tested cases; nearzero reliability remains open.

Timing, exact jobs, sourcehashes and terminal outcomes belong in STATUS.md and
run_data/exp118. Preparation is not scheduling; record actual dispatch and startup
before telling the user that unattended execution is secured. Preserve raw negative
results and update the living research guide with supported outcomes.

## Timetable estimate after live startup

All times Vienna CEST, September 11 into September 12. Individual blocks are
already sequenced inside jobs 2869122/2869124, not separate reserved scheduler
starts. Estimate block0 at11:40 and five minutes between scored blocks for fresh
processes, probes and barriers. Frozen source and actual result timestamps govern.
Machine-readable estimates: run_data/exp118/timetable-20260911.json.

| Approximate scoring window | GPU A | GPU B |
|---|---|---|
| 11:23–11:34 | Combined/public2 mechanism check | Same check, independent allocation |
| 11:40–12:40 | Submitted/public2 | Submitted/public2 repeat |
| 12:45–13:45 | Submitted/public3 | Submitted/public4 |
| 13:50–14:50 | Refine64/public2 | Donor64/public2 |
| 14:55–15:55 | Refine64/public3 | Donor64/public3 |
| 16:00–17:00 | Submitted/public5 | Submitted/public6 |
| 17:05–18:05 | Submitted/public7 | Submitted/public8 |
| 18:10–19:10 | Submitted/public9 | Submitted/public10 |
| 19:15–20:15 | Combined/public4 | Submitted/public4 |
| 20:20–21:20 | Combined/public5 | Submitted/public5 |
| 21:25–01:25 | Prioritized candidate/fresh397 | Submitted/fresh397 |
| 01:30–05:30 | Runner-up/fresh398 | Submitted/fresh398 |
| 05:35–09:35 | Same prioritized candidate/fresh399 | Submitted/fresh399 |

Refinement may start slower because its 1536 additional candidate evaluations
consume the scored budget. It succeeds only if better starting positions repay
that cost. Donor64 changes coverage with the same 1024 screening evaluations and
16 final chains; it may help or dilute a strong prior. Their combination may
reinforce gains or expose a negative interaction. One-hour comparisons prioritize
long tests; only complete fresh four-hour paired outcomes support endpoint gains.
Public controls complete the reusable ten-case cache and measure repeat noise.
