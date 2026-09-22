# Overnight first results, September 22 at 07:14 Shanghai

Two new full four-hour comparisons completed successfully. Fixed proposals plus
unchanged native Adam lost slightly on421 and won substantially on423. These are
local research endpoints, not an official hidden-panel score or rank estimate.

| Evidence cohort | Topology | Native | Fixed + Adam | Fixed minus native |
|---|---:|---:|---:|---:|
| Earlier initial pair | 419 | 0.2608820362 | 0.2729814555 | +0.0120994193 |
| Original conditional replication | 421 | 0.1404546309 | 0.1467351035 | +0.0062804726 |
| New prospective panel, first case | 423 | 0.3566827048 | -0.2065099613 | -0.5631926661 |
| New prospective panel, second case | 424 | Running | Running | Pending |

Lower is better. The original419/421 replication has two small losses (mean
+0.0091899459); the separately authorized423/424 panel is incomplete. Do not let
one large gain obscure those losses or pool the cohorts into a confirmation claim.
Earlier415/416 are development evidence and remain separate.

## When the advantage appeared

Full downloaded curves, their remote hashes and exact4h endpoints have been
reconstructed locally for all four overnight arms. On423:

| Scored time | Native | Fixed + Adam |
|---|---:|---:|
| 30min | 0.462378 | 0.527593 |
| 1h | 0.447139 | 0.462334 |
| 2h | 0.403145 | 0.120317 |
| 3h | 0.367596 | -0.134810 |
| 4h | 0.356683 | -0.206510 |

Fixed first crossed zero at7579.018s (2h06m19s). It was behind at1h, ahead at2h,
and continued improving through4h. A1h winner-selection gate would have discarded
this eventual winner. On421 fixed stayed behind at every checked0.5/1/2/3/4h cutoff;
its disadvantage narrowed to+0.00628 at4h. Neither case supports judging proposal
quality from its unrefined loss or assuming every weak prefix eventually recovers.

The methods shared exact base and initial1024-candidate pool hashes within each
pair; topology, optimizer and proposal seeds match. Each pair ran sequentially
within the same GPU allocation. Fixed completed8192proposals on both cases:
888.46s on421 and973.08s on423. Native main search began at112.07/123.24s;
fixed main search at1000.50/1095.80s, with proposal work charged to the4h clock.
This is a complete-policy comparison; it does not isolate which candidate, chain,
selection decision or timing effect caused the gain. Repeated seeds are still absent.

## Interpretation and next decision

- The unchanged Adam-based pipeline attained a negative endpoint on423. There is
  no demonstrated positive-loss ceiling for this pipeline. A negative result on
  one topology does not establish a negative mean on unseen challenge topologies.
- The large difference is consistent with the proposal stage reaching a better
  starting region for later refinement. Basin identity and the winning lineage
  still require candidate/chain evidence; this is a hypothesis, not a proved cause.
- Benefit varies by topology: two small fresh losses and one large fresh gain.
  This motivates testing when proposals help and their downstream refinement value,
  rather than assuming more proposals uniformly improve all tasks. No adaptive
  policy has been tested by these results.
- Wait for424 before applying the frozen new-panel criterion: mean423/424 delta
  <=-0.01 with neither new case harmed by>+0.02. That only supports proposing a
  larger panel and submitted-method comparison, not automatic promotion.

## Current operation and retention

Original13jobs terminal0:0; DE422 was intentionally skipped. Original scientific
source/gates/results unchanged. Successor2903320 completed0:0 at05:41:09Shanghai.
Both remaining424 science jobs are RUNNING: native2903323 started scoring04:33:33
and is due08:33:33; fixed2903325 started05:46:14 and is due09:46:14.
Heartbeat remains PAUSED by user request. No new experiment or retry launched.

Bounded resumable retention is active under localPID39943, helper
`run_data/overnight-20260922/pull-completed.py`. Check the exact process and
`progress.json` before retrying. Current inventories cover284files255589146bytes,
including137813733previously retained bytes reused locally; about117775413new
bytes need transfer. Completed arms, terminal logs/controllers and immutable live
job controls are included; mutable424 artifacts are intentionally not frozen yet.
Small metadata and all four overnight curves have transferred and verified.
Bulk arrays and full local pool validation remain in progress. No full campaign
closure or final once-only accounting is claimed.

Earlier DE420 strict local transition replay still has a roundoff-scale mismatch
while all raw hashes match and the remote gate validated. Preserve that limitation;
do not relax its frozen validator. This does not affect the locally reconstructed
N/U endpoint curves reported here. Full terminal observer reconciliation remains due.

Evidence:
- `run_data/overnight-20260922/compact-curves.json`
- `run_data/overnight-20260922/local-curve-verification.json`
- `run_data/overnight-20260922/transfer-plan.json` and source-bound inventories
- `run_data/proposal-followup/prepared-3e0a0f024858/observation-20260921-231348.json`
- `run_data/fixed-replication/prepared-bc84f727f840/observation-20260921-231347.json`

### Completed raw retention at 07:43 Shanghai

The completed-evidence inventories (284 files, 255,589,146 bytes, including
137,813,733 bytes reused from existing local retention) are now downloaded and
hash-verified. Full local validators pass for N419, U419, N420, U421, N421, N423
and U423. This upgrades the earlier curve-only verification to full retained
arrays and proposal/handoff pools for these seven arms. DE420 retains its strict
local arithmetic replay discrepancy at floating-point roundoff scale; its original
remote gate and result are unchanged. Live424 data is excluded until terminal.
These retention checks do not constitute final controller/accounting closure.
Evidence: each campaign's `retained-20260922/local-verification.json` and
`run_data/overnight-20260922/progress.json`.


### 09:47 Shanghai: completed424 and prospective panel decision

| Case | Native | Fixed proposals + Adam | Fixed minus native |
|---|---:|---:|---:|
| 423 | 0.356682705 | -0.206509961 | -0.563192666 |
| 424 | 0.151674871 | 0.187245162 | +0.035570291 |

The equal-topology mean difference is-0.263811187. The mean criterion passes,
but424 exceeds the predeclared+0.02 harm bound, so the panel's gate for proposing
a larger study fails. No automatic promotion or rank conclusion follows.
424 fixed proposals completed8192 evaluations in857.554 seconds; native Adam
started at110.339 seconds, fixed Adam at966.723 seconds within their respective
four-hour budgets. At1/2/3/4h the fixed-minus-native losses were+0.155030,
+0.244284,+0.050054,+0.035570. The later recovery did not yield a final win.

Both jobs completed0:0. Native424 finished08:33:44, fixed424 finished09:46:24.
Native424 is fully retained and validated locally. Full remote U424 result/curve
hashes and endpoints are verified; local bulk retrieval runs underPID50283.
Final local U424 validation and full controller/accounting closure are pending.
Evidence: `run_data/morning424-20260922/{compact-curves,paired-summary}.json`
and `run_data/native424-20260922/local-verification.json`.
