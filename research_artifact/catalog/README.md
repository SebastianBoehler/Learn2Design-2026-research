# Reading the experiment catalog

`experiments.json` records historical campaign decisions and evidence pointers.
Its status strings are not live scheduler observations or permanent restrictions
on which algorithms may be researched. `STATUS.md` is the current entry point.

`current_campaigns.json` is the living overlay for post-snapshot campaigns. Each
record binds its state and decision to a source fingerprint, protocol, result or
status record, local receipt paths, and reproduction scope. Add lineage edges
only when the preregistration or result record supports them. Run
`make campaign-audit` to check repository links and available local receipts;
run `make current-graph` to render the overlay with the historical catalog. The
frozen EXP-076 exploration tree remains an immutable snapshot.

In particular, `rejected`, `stop_*_family`, or `failed gate` preserves the
decision made by that campaign under its own budget and rules. Before carrying
that decision into a new design, inspect the executed candidate's actual scored
horizon, comparator, mechanism activation and validity. A short performance
screen does not establish four-hour failure; a four-hour reference elsewhere in
the same campaign does not make the short candidate a four-hour test.

Use these descriptions in new summaries:

- **Short-horizon observation; four-hour performance untested.**
- **Implementation/mechanism failure; performance unresolved.**
- **Valid four-hour comparison on the stated development cases.**
- **Fresh-topology confirmation**, only where actually completed and verified.
- **Unknown horizon/closure**, when the exact record has not been checked.

Do not delete unfavorable measurements or change frozen gate outcomes. Apply the
current interpretation above when deciding future work. Select relevant entries
by research question rather than loading every historical conclusion as a prompt.
See [research approach](../../docs/agents/research-approach.md).
# October6 independent review and current experiments

[Seven-persona synthesis](../../docs/research/review-20261006/synthesis.md) reconciles
method history, failures, official Round3 and meta-learning opportunities. The
[complete Round3 analysis](../../docs/research/review-20261006/round3-review.md)
verifies all409 published files and acknowledges the competitive rank regression
from10/60 to17/67. Checkpoint bounds and missing executed module limit inference.

The [updated eight-page Overview](../../docs/research/review-20261006/overview.pdf) covers
245 complete local histories across54 bases and1700 official endpoints. Original
W4 has12/16 complete retained arms, original60/64; three initial W4 comparisons
favor N on their equal-case mean. GADE has3/9 complete arms and an unresolved
independent local exact method replay. Running stages are not imputed.

[MTB protocol](../../docs/research/review-20261006/sixth-lane-protocol.md) fixes four
complete exposed contexts, productive qualification and the separate one-GPU
October7 20:00Berlin retention scope. [Source and launch state](../../docs/research/review-20261006/sixth-lane-launch.md)
distinguishes local preparation, queue acceptance, GPU start and scientific gates.
Existing W4/GADE sources and budgets remain protected; no replacement heartbeat.
Current operational evidence and exact identities live in[STATUS](../../STATUS.md).
