# Flight schedule: exact accepted allocations

All42jobs were accepted and released through exact held-submit/readback controllers.
The42identities and script hashes are retained in [allocations.csv](evidence/2026-09-23-flight-schedule/allocations.csv).
The [source identity](evidence/2026-09-23-flight-schedule/source.json) binds the immutable bundle.
This is acceptance, not a claim that pending scientific arms have completed.

Cluster`galvani`, user`gfh527`, account`gehler`, partition`a100-galvani`, QOS`normal`.
Remote root:
`/mnt/lustre/work/gehler/gfh527/learn2design/flight-search-20260923-013118-e504ed0a`.

| Stage | Lane1 | Lane2 | Lane3 |
|---|---|---|---|
| Mechanics600s | DE423 /2908039 | COUPLING423 /2908041 | JOINT423 /2908043 |
| 0 | DE423 /2908045 | COUPLING423 /2908048 | JOINT423 /2908050 |
| 1 | DE424 /2908052 | COUPLING424 /2908055 | JOINT424 /2908057 |
| 2 | N425 /2908059 | U425 /2908061 | S425 /2908063 |
| 3 | N426 /2908065 | U426 /2908067 | S426 /2908069 |
| 4 | DE425 /2908071 | COUPLING425 /2908074 | JOINT425 /2908076 |
| 5 | DE426 /2908079 | COUPLING426 /2908081 | JOINT426 /2908083 |

Each science job requests04:35 and receives14,400scored seconds. Its preceding
zero-evaluation smoke follows the prior same-lane job by`afterok`; science follows
that smoke by`afterok`. The pilot has its own first smoke. The accepted graph has
three independent chains; it does not require the laptop or a desktop heartbeat.

All source and batch-script hashes matched the42local immutable ledgers. The
240bundled source files remained byte-identical after local documentation updates.
The controller checked live identity/resource/script fields while held before
releasing each exact allocation. No unreleased or ambiguous controller attempt
remained at successful dispatcher exit.

Scoring-start cutoff:2026-09-24T08:00:00Z, or16:00Shanghai /10:00Berlin.
Already-started arms keep their complete horizon. Queue time is not predictable;
there is no automatic shortened arm, retry, repair, reassignment or expansion.

## Validation

-213focused tests passed on unchanged frozen bytes.
-Broad audit:1332tests passed; one historical STATUSsource caveat was missing.
  Restored that factual caveat and reran its exact failing test:passed.
-Artifact validator, lab doctor and compileall passed.
-`make audit` itself was blocked by the laptop's unaccepted Xcodelicense; its
  component Python commands were run directly. The license was not accepted.
-Actual A100mechanics results and first science starts are recorded below once observed.

Slurm defaulted to`Requeue=1`. The no-retry policy was enforced with exact
identity-checked`Requeue=0`updates on all39still-active jobs; three completed
probes were preserved. [Readback](evidence/2026-09-23-flight-schedule/no-requeue.json).
The first observer encountered an aged-out completed probe after21updates;
accounting-first reconciliation verified the entire exact set. No job was
resubmitted and the frozen source/script bytes remained unchanged.

## Live observation

At09:48:31Shanghai, all three pilots were COMPLETED0:0 and their allocation
results confirmed source-specific full mechanics replay. [Pilot receipts](evidence/2026-09-23-flight-schedule/pilots.json).
Actual scored horizons: DE600.381s, COUPLING600.203s, JOINT600.435s.
These are valid short mechanics observations, not four-hour comparisons.

First science allocations2908045/2908048/2908050 were RUNNING, with recorded
allocation starts09:46:57/09:47:14/09:47:44Shanghai. At09:52:24Shanghai, all
three had also entered scoring: DE09:50:39.824, COUPLING09:50:50.973,
JOINT09:51:28.124. Each retained zero pre-clock evaluations, the exact base/source,
A100-PCIE-40GB runtime and`Requeue=0`.
[Scored-start records](evidence/2026-09-23-flight-schedule/first-scored-starts.json).
First endpoints are due no earlier than13:50–13:51Shanghai today. Later starts
remain dependency/queue-dependent; six full stages imply about24hours of scored
work per lane plus setup/validation. This estimate is not scheduler reservation.
