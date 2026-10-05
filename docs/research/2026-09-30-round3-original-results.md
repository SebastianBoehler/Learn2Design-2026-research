# Round 3 original fresh panel: complete

September 30, 2026, approximately 01:21 Europe/Berlin. All three exact Galvani
lanes completed with Slurm exit code `0:0`: S 2926282 at 01:01:54, N 2926283 at
01:04:45, R 2926284 at 01:13:20. All six full 14,400-second science endpoints
and all three mechanics checks passed both on-node and frozen-source local
validation. No scientific retry or shortened arm occurred.

| Feasible endpoint loss, lower is better | S | N | R |
|---|---:|---:|---:|
| F1 | -0.1642674522 | **-0.3980800109** | 0.0033944974 |
| F2 | 0.3494340149 | **0.3210297116** | 0.3235969838 |
| Equal-weight mean | 0.0925832814 | **-0.0385251497** | 0.1634957406 |

| Paired difference | F1 | F2 | Mean |
|---|---:|---:|---:|
| N minus S | -0.2338125587 | -0.0284043034 | **-0.1311084310** |
| R minus S | +0.1676619496 | -0.0258370311 | +0.0709124592 |
| R minus N | +0.4014745083 | +0.0025672722 | +0.2020208903 |

N wins both cases and their mean. Leaving either case out preserves N's first
place. Its F1 advantage is much larger than its F2 advantage; these two cases do
not establish repeatability or a hidden-score forecast. R improves on S on F2,
but its larger F1 loss makes its mean worse than S. R versus S reverses when
leaving either case out. The earlier deadline-panel R nomination therefore lacks
confirmation in this fresh panel. No causal claim about refinement follows from
whole-policy endpoints.

All nine runtime fingerprints agree; within each lane the GPU identity is constant.
Different nodes and CPU affinities across lanes, shared-node load and different
scored starts remain possible timing confounders. This is A100 evidence; H100
transfer remains unverified. Submission 213 is unchanged.

The user-approved fourth lane 2927241 remains running F3-N, scored start September
29 22:00:31 Berlin. N's full endpoint is expected around 02:01, then validation
and full F3-R automatically. Estimated supplemental completion remains 06:05–06:30;
07:11:17 is its hard allocation limit. Final candidate review awaits those two
endpoints. This supplement was chosen after F1; report its three-case N/R
comparison separately from this original two-case S/N/R panel. F3-S is absent.

## Frozen evidence and retention

- [Source-bound panel summary](../../run_data/round3-preparation-20260929/campaign-galvani-independent/original-panel-summary.json).
- [Original retention closure](../../run_data/round3-preparation-20260929/campaign-galvani-independent/retention-original-closed.json): 147 remote files retained and hash-verified, exact terminal accounting and successful controller outcomes, all nine local validation receipt hashes. Original allocated usage is **90,711 GPU-seconds**, including 58 before science, below its 105,600 authorization. Supplemental retention remains open.
- Complete raw are under `campaign-galvani-independent/results/{mechanics,F1,F2}-{S,N,R}`; immutable validation receipts and driver/log/controller/accounting rows are under `retained/lanes/{S,N,R}`.
- [Endpoint plot](../../run_data/round3-preparation-20260929/analysis/original-panel-20260930/original-panel.png), with PDF/SVG and plotting source alongside it. F2 uses an enlarged axis to expose the small N/R difference.
