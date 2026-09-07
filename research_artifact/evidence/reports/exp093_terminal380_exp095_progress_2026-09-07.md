# Evening reference results and successor verification

September7 19:18 CEST. EXP093 topology380 job2853556 completed0:0 at
18:42:25,43841 allocated seconds (12.1780556 GPU-hours). All three complete
raw histories independently validated against its own frozen archive
8e465f279b87c86fec4045b2cf3d1e6f6fc8a562e08d52990b00bfda28a3b85f
and source62cc3d0dddd16e65966e3bc257546e6c7f95d742df0fec953acccb128e3bc437.
All archive manifest members verified. Lower loss is better:

| Method | Four-hour loss | Evaluations |
|---|---:|---:|
| Control | 1.832581233860754 | 39503 |
| Rank4 | 0.19045413498523192 | 84976 |
| Rank14 | 0.5589148143957957 | 84272 |

Rank4 beats both reference alternatives on all four completed development
comparisons377–380. This does not identify the causal mechanism or establish
hidden-topology performance. Summary bytes match successful controller outcome.
Terminal root retained; no cleanup claimed.

EXP095 topology381 rank4 independently validated: loss0.18294052924427356,
83120 evaluations,14402.201744556427 scored seconds, final accepted evaluation
14398.843735694885s. At1h loss0.45169299487863657; at2h0.3207060404208598.
Control still scoring (9313 evaluations at3436.8809673786163s); no paired claim.
Expected completed pair around22:25CEST.

Topology382 smoke2856937 completed0:0 at18:42:38,0 accounted seconds; result
hash matches controller outcome. Science2856938 started18:42:46, one A10040,
4CPU32G and9h cap. Its own archive496dffd9293ef7cd73b65c802f01f0fdc3d2b434372e064c99a9bb0d4424b941
and all manifest members verified; sourceb4115af752540889977c1ff0cfe0560990073a4fe153105acf9d92fbcbc45568,
zero-evaluation/corpus/evaluator/GPU-free-parent gates passed. Control has5052
evaluations at1869.9050278663635s. Expected control~22:45, rank4/full~02:55Sept8.

Remote/local SHA256 manifests and independent validations use prefix
heartbeat-20260907-1918 in each exact deployment root. Scheduler evidence:
run_data/exp095/heartbeat-20260907-1918-accounting.txt.
Two GPUs allocated; EXP096 fixed-LR377/379 successor dependencies intact.
No duplicate launch, promotion, cancellation, push or submission mutation.
