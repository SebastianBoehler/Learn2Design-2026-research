# EXP098: first four-hour arms complete

Evidence captured September8 15:57 CEST. Both Slurm allocations remain running;
the second method is actively scoring in each. This is not a complete paired
comparison and does not change the frozen nomination gate.

| Topology | Completed method | Four-hour loss | Evaluations | Historical native | Delta to historical native |
|---|---|---:|---:|---:|---:|
|377|Current selection|0.16109061594393745|83744|0.17578890302504138|-0.014698287081103933|
|379|Native repeat|0.38075131095045806|80376|0.42058379994689504|-0.03983248899643699|

377 scored14400.3701seconds;379 scored14401.4316seconds. Per-method wall time
was14629.8984/14630.8304seconds. Both complete raw traces pass their own archived
validator, exact counts, monotonic finite clocks, Boolean feasibility flags,
finite feasible minima within14400seconds, and recorded on-cluster validation.
Every captured file matches its remote SHA256; both source archives and every
manifest member were verified. Shared runtime, base/seeds, zero-entry evaluations,
parent GPU separation and historical first evaluated batch match.

379 is a native repeat, not selection. Its historical ordering changed from a
one-hour lead to a two-hour deficit and back to a four-hour lead. This illustrates
why historical checkpoint gaps cannot replace the contemporary paired endpoint.
377's selection result is also compared only descriptively with historical native
until its new native counterpart finishes.

Counterparts now scoring:377 native6064evaluations/1031.76seconds;379 current
selection3088evaluations/553.59seconds at capture. Both new startup probes match
their allocation's source/shared runtime/base/seeds, show zero preclock evaluations,
and pass parent GPU separation. Their first evaluated batch awaits the first
checkpoint; startup metadata alone does not verify it.

Keep normalized package RECORD, allocation and instrumentation caveats. Matching
first batches does not establish complete-screen or trajectory equivalence.
Full pairs remain expected19:40–20:00 CEST; allocation hard ends20:27/20:35.
Review at22:30 remains scheduled; overnight matrix is not yet queued. No cleanup,
new launch, promotion or final consumption accounting while allocations run.

Derived evidence: run_data/exp098/first-arms-terminal-20260908-1557.json.
Raw/probes/validation/log/controller files: each exact EXP098 root's
heartbeat-20260908-1557 directory and accompanying hashes/runtime-comparison JSON.
Source70c490bf24557b037745814364613ea081e03f0bcac17c3fb349439f55044394.
