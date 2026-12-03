# Local preparation for the 250-update same-state confirmation

Use the full state and exact candidate orders in [independent-trace.json](independent-trace.json).
The frozen parent is Ferranti 528717, topology BHGBCGGFF-LLLSSLSSSLHL, topology
seed 354802137, optimizer seed 834827941. The five arrays are logits, first and
second moments, best-so-far merit and the logits that attained it. Seven
checkpoint rows currently carry infeasibility penalties in their best merit.
Preserve those values and use the original merit < 1000 rule for feasibility.
Check their row order against the original audition IDs. Bind the input, evaluator
source, package versions, accelerator fingerprint and runtime configuration
before measuring any arm. Use float64, deterministic XLA GPU operations and the
original full-grid evaluator with chunk size 16.

Compare ordered audition A, ordered audition B, reverse audition, and all 128
candidate rows in ascending original ID. Restore all five state arrays from the
original step-50 checkpoint at each arm's start. For canonical execution, preserve
the exact eight 16-row chunk layout. Evaluate steps 50 through 300 inclusive and
update at ages 51 through 300 with the original 300-step schedule. Seed or RNG
must not change among arms. The existing transition uses no random draw after
the checkpoint. The four arms require 2,761 batch value-and-gradient evaluations
(251 evaluations per chunk across three audition chunks and eight canonical chunks).

Retain a durable receipt and complete arrays immediately after each arm.
At steps 50, 82, 150 and 300 retain current feasibility and loss, best feasible
loss, logits, moments and nonfinite gradient counts by candidate ID. Record the
first divergence and maximum loss and logit gaps over all evaluated steps, plus
first-call gradients and feasibility. Compare the three audition runs after
undoing the reversal and compare the same 16 IDs in the canonical run. Require
all matched feasibility flags to agree and maximum differences in current
and best feasible losses to stay at or below 0.001. Any nonfinite
gradient or missing arm blocks use of the canonical rows for selection.
Preserve partial observations for diagnosis. A complete pass permits reporting
measured reject headroom for this one exposed case. The original panel's gate
stays closed, and the protected shortlist still needs an independent test.

Leonardo 65983766 used a 55-minute limit and timed out at 58m 04s. Logs report
both audition arms finished, but no arm results were committed. The result hash
is null and the full-pool result is absent. Treat it as a terminal attempt, with
no saved mid-arm optimizer state. The earlier deterministic 33-evaluation
pair took 259.63 s on Leonardo and 379.06 s on Ferranti including setup and
compilation. These totals do not establish warm canonical throughput. A future
qualified allocation must measure warm chunk- and full-pool wall time with
synchronization, record setup and I/O separately, and freeze a resource limit
that covers 251 evaluations at each of the 11 chunk-equivalents plus measured
overhead and an explicit margin. Detect infeasible runtime before advancing
selection. If using a split worker to fit an allocation limit, first verify
split-versus-uninterrupted equivalence with chunk layout, evaluator, full state,
and next Adam age all preserved.

This is a local design and a verified input receipt. Execution remains gated on
a complete frozen worker, qualified runtime, and scoped authorization. The
timed-out attempt provides no resumable on-cluster state.

The local bundle matches the 22 files in the archived dependency manifest.
It also includes the grid catalogue required to initialize the broadband
evaluator, sourced from the same matching evaluator commit. The historical
manifest omitted that catalogue, so its original deployed hash is unavailable.
