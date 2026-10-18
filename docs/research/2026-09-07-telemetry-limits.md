# What the existing rank-4 telemetry can establish

September 7, 2026. Read-only audit of topology380's completed native rank-4 arm.
No new Objective evaluation, GPU job, or algorithm change.

## Observation versus reconstruction

The frozen worker exports only `seconds`, `losses[]`, and `feasible[]` for each
Objective log entry, plus run identity, first-evaluation hash and a final string
`phase_log`. It does not export vectors, gradients, batch purpose, slot IDs,
lineage IDs, selected donor indices or replacement indices. The first-evaluation
hash identifies the first evaluated batch, not all starts or their descendants.

The frozen preparation enables full batched loss and feasibility histories.
However, **an entry index within an eight-item batch is not a stable chain ID**:
initial screening and subsequent optimization reuse the same logging interface.

For this specific frozen recipe, source inspection allows a narrower inference:

- `screen_pool=1024`, recovered `screen_chunk=8`, no screen cascade: the first128
  entries are candidate-screen evaluations, not live-chain histories.
- The live population has16 positions. `_chunked_vg_aux` evaluates positions0–7
  and then8–15 once per Adam step, with effective gradient chunk size8.
- Optional EMA, ES evaluation and polish streams are disabled; no resume occurred.
- All10622 captured entries have width8; subtracting128 yields10494 entries,
  exactly5247 pairs of Adam chunks. Counts agree with84976 evaluations.

Thus after this prefix, batch element j in the first chunk maps to physical
position j, and in the second chunk to j+8. This is a **source-specific inferred
position**, not a generally valid log schema or a persistent candidate identity.
Do not apply this parser to another recipe without checking its call sequence.

## A concrete descriptive result

Using feasible finite entries completed by14400seconds, the final minimum
0.19045413498523192 occurs at inferred position11 (zero-based), step5186,
14233.571seconds. Every position minimum below0.3 occurs in positions8–15,
the second deme in this run. This describes where successful evaluations occurred;
it does not establish which donor or selection event caused them, or that the
second deme's policy is generally superior.

Selection and kicks overwrite positions. A position can contain several
candidates over time; clones can share ancestry across positions. Therefore the
minimum over a position's entire history is not one chain's lifetime performance.
The native selection also retains per-position archive merit while overwriting
some current positions, so archive state and current-candidate lineage differ.

`kick` and `select` messages contain exact optimizer step numbers. Given the
verified call order, an event can be bracketed after that step's second chunk and
before the next step's first chunk. For example, topology380's first selection
falls between7201.762 and7203.127 scored seconds. This is more precise than
`prog=0.50`, which is rounded to two decimal places. Printed `elapsed` is relative
to the post-screen loop timer, not the full scored clock.

A subtle warning: selection's printed `best_merit` is indexed by extrapolated
selection order. It need not equal the global best feasible loss. Current
per-position merits can also reset after kicks; the Objective incumbent persists.
A rising phase-log number does not mean the scored incumbent was lost.

## Claims the current record does not support directly

- Geometric basin coverage, distance traveled, gradient alignment or saturation:
  parameter and gradient histories are absent.
- Which exact injected donor produced the winner, its parent lineage, newborn
  survival time, or replacement regret: explicit event-to-position lineage is absent.
- Whether two positions occupy the same attraction basin: position counts and
  similar losses are not basin identifiers.
- What continuing a replaced position would have achieved: no counterfactual run.
- Whether a later improvement was caused by the preceding event: temporal order
  alone does not distinguish the intervention from continued refinement or other
  simultaneous population changes.

Some indices might be replayed by reimplementing historical controller logic;
that would be a separate audited reconstruction, not information directly logged.
Rounded progress, retained archives, tie ordering and unrecorded state make casual
replay unsafe. No such lineage reconstruction is claimed here.

## Minimal telemetry for a future intervention experiment

1. Each evaluated chunk: evaluation-sequence ID, optimizer step, stage name,
   ordered physical position IDs, candidate IDs, and existing losses/feasibility.
   A new candidate gets a new ID whenever its position is overwritten.
2. Each replacement: exact scored time, before/after sequence IDs, overwritten
   positions, new IDs, parent/donor IDs, reset fields, and reason. Track archive
   identity separately from the current candidate's identity.
3. Periodic summaries: per-candidate age, feasible incumbent, recent improvement,
   remaining time and measured per-step wall-clock. Preserve raw values used by
   the decision, not just rounded prose.
4. Matched intervention forks: a complete optimizer/controller checkpoint including
   X, moments, global step, per-position archives, RNG and donor state, schedules,
   protection/stagnation state and consumed budget. Parameters alone are not a
   matched state. Compare continued and changed tails under equal remaining time.

Losses and feasibility are already copied to host by the native loop; emitting
compact IDs and summaries from these arrays need not introduce extra simulator
calls. Event code already constructs host parameter arrays for replacements,
which may allow event-only hashes without an additional parameter transfer.
Neither fact proves negligible overhead: serialization, synchronization and
shared-filesystem writes still count against the wall-clock budget.

Existing [host snapshot benchmark](../explainer/concept-lab/MEASURED.md) measured median
0.257ms and p95 0.374ms for real4×192 host vectors, including local durable write.
It did not measure GPU transfers or Lustre contention and cannot certify this
proposed telemetry. Benchmark the precise future schema and then measure its
end-to-end overhead before using it in a scientific comparison. Keep current
running and queued artifacts unchanged.

## Provenance

Derived audit: `run_data/research_20260907/top380_slot_audit.json`.
Raw row: `run_data/exp093/exp092-night380-20260906-211437-62cc3d0d/science/raw/rank4-result.json`.
Raw SHA256: `5472ce9efda156aa1e5bdbdfb95af125f2a11b4f76762f29178a123881372ca2`.
Frozen source: `62cc3d0dddd16e65966e3bc257546e6c7f95d742df0fec953acccb128e3bc437`.
Archive SHA256: `8e465f279b87c86fec4045b2cf3d1e6f6fc8a562e08d52990b00bfda28a3b85f`.
Native recipe, worker and preparation files were checked directly against archive
bytes. Source-specific reconstruction is descriptive and not a new validation gate.
