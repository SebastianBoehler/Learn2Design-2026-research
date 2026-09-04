# EXP-083: first-divergence instrumentation on RunPod

Authorized September 4: use remaining RunPod credit for research. Exact reserved
name `learn2design-exp083-divergence-20260904`; persist returned ID before SSH.
One secure A100 SXM4 80GB, $1.59/hour maximum GPU rate, 40GB disposable container,
no attached volumes. Maximum provider lifetime 165 minutes; maximum total exposure
including current ambient storage approximately $4.47, below the observed $4.68.
No top-up. Count at most 2 science hours and 0.75 overhead against the existing
104-hour ceiling, with EXP-082 plus this pod occupying the two allowed GPU slots.

Scientific question: which of input parameters, gradient or loss first diverges
across repeated exact-control trajectories? Does first-32 instrumentation alter
endpoint variability? This is numerical diagnosis, not candidate promotion.
24 fresh-process runs: topology320/optimizer75101, exact submission48, 300 seconds,
12 plain and 12 observed. Alternate order each paired repeat. Capture all losses
and feasibility; observed arm records parameters, gradients and hashes for first
32 evaluations after logging. No additional objective evaluations. Instrumentation
is inside the clock and may affect runtime; plain arm measures this confound.

Validate identical base/fork and exact control before each run. Record evaluator
and runtime; A100 80GB differs from Galvani 40GB, so cross-host equality is not
assumed. Package versions match EXP-081. Freeze all deployed source checksums.
Analyze first parameter/gradient/loss differences and common-count best-feasible
spread separately by arm; report all rows and incomplete pairs. No optimization
or scientific gate based on a favorable endpoint; no hidden-score inference.

Provider hard termination bounds spend even if observer disconnects. Stop launching
rows with less than 12 minutes remaining; row timeout 10 minutes. Fetch completed
JSON and logs periodically with remote/local SHA verification. On success/failure,
fetch durable results before deleting this exact pod. No resubmission. Preserve
all existing network volumes and other resources. Do not deliberately burn credit
with idle compute; a small unspent residue is acceptable for safe retrieval.
