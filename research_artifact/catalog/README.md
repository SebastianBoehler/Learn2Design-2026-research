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
# Current overview and new fifth lane

The [October5 refreshed Overview](../../run_data/overview-20261005T2205/index.html)
contains230 complete local histories/51 bases, all16 W3 science arms and allsix
repeat pairs. [Verification](../../run_data/overview-20261005T2205/verification.json)
reconstructs retained raw with zero Objective calls; the earlier Overview remains preserved.
The new [GADE lane preregistration](../../docs/research/review-20261003/gradient-de-lane-20261005.md)
records the directly authorized one-GPU October7 20:00Berlin cutoff and nine
outcome-exposed historical contexts using retained N anchors. Current operational
state and exact scheduler identities are in [STATUS](../../STATUS.md).
