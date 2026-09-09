# EXP105: shared-runtime geometry breadth and replication, September9

Authorized September9: two sustained lanes, two full four-hour arms per lane;
user accepts results after17:00. This is an explicit follow-up after EXP101
failed its advancement gate, not a replacement decision or post-hoc retuning.

## Frozen scientific question

Does unchanged logit geometry repeat its observed383 advantage under a shared
runtime, and extend to development topology384? These are development instances:
383 was already observed in both methods;384 was observed only in native.
Neither is untouched confirmation. No new policy or optimizer knob is introduced.

383 order: rank4_logit_diversity then rank4; optimizer92107, proposal92207.
384 order: rank4 then rank4_logit_diversity; optimizer92108, proposal92208.
Exact base hashes are protocol.FRESH_BASES. Each method receives14400 scored
seconds, runs in a fresh process with independent optimizer state, and shares
its allocation's pinned environment and zero-evaluation probe. Orders balance
method-first position across topologies, without claiming full counterbalancing.
Public corpus and original/fork SHA identities remain frozen in assets and raw.

Primary endpoint: per-topology final best feasible loss; delta=geometry-native.
Development advancement signal requires both deltas<0 AND mean delta<=-0.02,
the same practical effect threshold as EXP101. No significance claim from n=2.
Failure closes this breadth claim; no automated neighbor tuning or replacement.
Passing permits candidate review, not submission or confirmation automatically.
EXP101's original failure remains in every combined review. Do not pool away it.
Secondary diagnostics:1h/2h/4h paired losses, threshold hitting times, evaluation
counts, full1024 candidate-pool equality and selected16 membership/difference.
These diagnostics cannot override the primary gate. Both arms must validate;
partial/failing arms do not produce a winning pair.

## Runtime, lifecycle, budget and cleanup

SSH mlcloud-galvani; cluster galvani; user gfh527; account gehler;
a100-galvani partition, normal QOS; one A100-PCIE-40GB,4CPU,32G per science job.
Two science jobs run concurrently; each contains two sequential4h arms.
Science16GPUh total; allocation ceiling9h each includes setup/compile overhead.
Each deployment has its own zero-Objective5min smoke and afterok dependency.
Do not spend the reserved40scienceGPUh confirmation or12GPUh contingency.
Stop scientific execution on any source, base, evaluator, device, zero-evaluation,
runtime, screen or result gate failure; no automatic replacement. No authorized
cancellation of released jobs. Normal scheduler queue may shift all estimates.

Source archive, exact per-deployment root, nonce, batch and immutable Slurm IDs
are frozen before dispatch by run_data/exp105/queue_day.py. Private exact roots
are below /mnt/lustre/work/gehler/gfh527/learn2design/exp092-fresh-pair*. They
become eligible for cleanup only after terminal accounting, validated raw JSON,
NPZ screen files, logs, controller/observer outcomes, source and runtime evidence
are hash-verified locally and owned queue excludes their exact IDs. Retain
nonce tombstones. Never clean another campaign or historical archive.

The shared environment removes the prior cross-install NumPy comparison gap
within each pair; across allocations keep full runtime differences visible.
This does not guarantee identical node load or scientific throughput. No hidden
panel evaluation or leaderboard rank claim is authorized by this experiment.
