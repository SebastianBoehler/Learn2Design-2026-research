# FIXED-REPLICATION-002 — keep two lanes with fresh matched evidence

User authorization September21 evening: add a second lane and continue two lanes
through roughly09:00 September22; total overnight envelope increased from40 to44
allocated GPU-hours, including PROPOSAL-FOLLOWUP-001. This explicit successor
supersedes its no-reassignment authorization boundary without changing its frozen
source, gate, rejected DE lane, results, or running job2902214. No competition change.

## Evidence and decision

Prior two development cases415/416 favored fixed proposals; fresh419 now loses
by+0.0120994193. Fresh421 comparison is running. DE420 lost+0.0864108349 and stays
stopped. Need a small prospective fresh-topology panel for fixed proposals, not
an inference from proposal activation or selected best results. Two new cases423/424
are fixed before scoring, with exact native controls and unchanged U policy.
No algorithm/hyperparameter selection occurs in this campaign. Both cases run
regardless of423 effect; scientific failures prevent dependent work. This avoids
selective additional testing based on a favorable423 result. Cases419/421 remain
separate earlier evidence; neither is reclassified as an untouched holdout.

| Arm | Topology | Method | Optimizer / proposal seed | Scored duration |
|---|---:|---|---|---|
| 0 | 423 | N | 200105 / 201105 | 4h |
| 1 | 423 | U | 200105 / 201105 | 4h |
| 2 | 424 | N | 200106 / 201106 | 4h |
| 3 | 424 | U | 200106 / 201106 | 4h |

N/U call the same unchanged CMA-POPULATION-001R factory:1024 initial candidates,
16 native Adam chains, original LR schedule/restarts. U adds64x4x32=8192 fixed
Gaussian proposals with sigma0.4 and unchanged centers/handoff selection. Proposal
work is charged to the4h clock. There is no DE retry or changed method.

Compare U-minus-N per topology, full and0.5/1/2/3h cutoffs. Report both new cases
and their equal-topology mean, plus earlier cases separately. A mean<=-0.01 with
neither new case harmed by>+0.02 supports proposing a larger panel and submission
comparison; otherwise mixed/negative evidence withholds that proposal. No automatic
promotion, significance or ranking claim. Missing/failed pairs are not imputed.

## Dependency and budget contract

Exact Galvani / usergfh527 / accountgehler / a100-galvani / normal, one A100 per job.
New lane0: smoke0 then N423/U423 sequential8h, allocation08:35.
New lane1: depends afterok on existing2902214, then smoke1 and N424, allocation04:35.
New lane2: depends afterok on new lane0, then smoke2 and U424, allocation04:35.
Thus existing lane + new lane0 consume at most2 GPUs; each successor replaces only
its own completed allocation. Three zero-evaluation smoke probes cap00:05 each.
Hard reservation18GPU-hours (16scored hours). Existing campaign terminal actual plus
running2902214 hard cap must combine with this reservation below44GPU-hours.
Under the usage lock, preserve historical cap and resize only its matching active
reservation to terminal actual plus running hard cap; do not charge time twice.

Target starts as soon as ready and expected final endpoints approximately09–10:30
Shanghai, dependent on queue/setup. User explicitly permits through09:00. Latest
scheduler deadline12:00 Shanghai (06:00 CEST), to bound queue slippage, is a ceiling
not permission to add work. Coordinator requires each complete assigned budget plus
30min; late allocations skip instead of shortening. No replacement/retry/new seeds.
The predecessor remains untouched even if it fails. afterok prevents its successor
from scoring then; report blocked/skipped dependencies, never cancel released jobs.

## Evidence contract

Local historical seed/base/topology audit includes latest predecessor observations;
zero-evaluation on-cluster freshness check rejects any corpus/history collision.
Preserve source/script/identity probes, full raw curves, initial/proposal/handoff
arrays and fingerprints, selected starts, runtime, phase logs and controllers.
Reconstruct full endpoint,8192-proposal activation, stable handoff pool and matched
base/initial pool before scientific interpretation. Recovered warmup OOMs are
classified from actual scoring and final phases. Full raw retention and exact
Slurm accounting once under shared usage lock precede terminal closure. No remote
deletion, no retry, no supersession of any earlier raw result.
