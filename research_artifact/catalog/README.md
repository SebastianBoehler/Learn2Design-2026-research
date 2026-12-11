# Reading the experiment catalog

`experiments.json` records historical campaign decisions and evidence pointers.
Its status strings are not live scheduler observations or permanent restrictions
on which algorithms may be researched. Start with the [current readout](../../STATUS.md) for the final
submission and later results.

`current_campaigns.json` is the overlay for campaigns registered after the frozen snapshot. Each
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

For the connection to living scientific records and agentic reproducibility,
see the [Wang et al. citation note](../../docs/research/2026-10-17-living-scientific-records.md).
It maps the paper's accessible abstract to our artifact structure and distinguishes
local retention from the contents of the public repository. Some receipts point into local `run_data/` or
`.journal/`; use the recorded reproduction scope to see which checks can run from a public clone.

For agent evaluation on verifiable physics calculations, see the
[TheoPhysEval reading note](../../docs/research/2026-10-18-theophyseval.md).
It separates calculation success from research judgment and optimizer performance.
## October 8 historical overview

The [full chart report](../../output/pdf/Learn2Design-overview-20261008-full.pdf) and
[evidence summary](../../docs/research/overview-20261008-full.md) use local evidence
through 20:06 Berlin. They follow the annotated October 5 design, with full case
panels and 209 recent four-hour endpoints, 89 added since the morning snapshot.
MAL's 12-context difference is −0.197432; on eight newly sampled panel-2/3 contexts
it is −0.232615. MA's two-seed mean is −0.073244; its identical 12 single-seed contexts
give −0.084533. PTC2's complete fresh panel loses +0.011453. Claude-era diagnostics,
all official rounds, historical raw, source hashes and a physical file inventory
are retained in `run_data/overview-20261008-full/`. No x9 final is locally retained.
Recorded plans are dated observations, not live scheduler state. The
[morning snapshot](../../docs/research/overview-20261008-morning.md) and
[01:03 snapshot](../../docs/research/overview-20261008.md) preserve the earlier cutoffs.

# October6 independent review and historical snapshot

[Seven-persona synthesis](../../docs/research/review-20261006/synthesis.md) reconciles
method history, failures, official Round3 and meta-learning opportunities. The
[complete Round3 analysis](../../docs/research/review-20261006/round3-review.md)
verifies all409 published files and acknowledges the competitive rank regression
from10/60 to17/67. Checkpoint bounds and missing executed module limit inference.

The [October 6 eight-page Overview](../../docs/research/review-20261006/overview.pdf) covers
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
