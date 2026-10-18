# Context cleanup and evidence-horizon correction

User request, September 22: keep the repository useful as an agent research
harness without letting obsolete plans and short-run verdicts constrain ideas.
This changes active interpretation/navigation, not past observations or authority.

## Concrete problems found and addressed

| Before | Current treatment |
|---|---|
| STATUS had 4,086 lines, including superseded RUNNING states, old transfer PIDs and contradictory review gates | Compact current state with observation dates; original text hash-archived |
| Research guide had 511 lines of accumulating dated lessons | Compact current guide; detailed prior lessons remain in the archive |
| AGENTS called the EXP-076 paper snapshot the current narrative | Default reading now uses current status/guide and relevant evidence; living paper identified |
| README and current-submission README still referred to submission 48 | Corrected to submission 213 and verified Round 2 result |
| `make context` printed expired Round 2 deadlines and sustained-lane constraints | Reads current STATUS and submitted identity; no expired plan or new cloud action |
| Historical catalog `stop_*_family` / rejected labels could be mistaken for permanent science conclusions | Catalog reading guide plus explicit scope annotations on verified short-only examples |
| Round 2 plan described itself as current | Clearly marked historical and removed from default onboarding |
| AGENTS required all prelogging work to be instance-independent | Corrected to permit initialization from documented public topology context, as the official contract allows |

The archived text is preserved under `docs/history/archive/context-20260922/`, with source
paths, byte sizes and hashes in its manifest. `.snapshot` suffixes prevent an old
AGENTS file from becoming active instructions. No raw data, frozen experiment
source, submitted artifact or source-bound gate has been deleted or rewritten.
Other dated reviews/handoffs retain their original paths for evidence links;
the active guide explicitly makes their advice historical rather than binding.
The [contract audit](2026-09-22-contract-design-space.md) distinguishes official
limits, public API capabilities and our revisable experiment conventions.

## Verified examples of overbroad short-run interpretation

| Record | Actual candidate horizon | Current scientific interpretation |
|---|---:|---|
| EXP-075 parallel-8 | 600 seconds per arm | Repeat variability and short losses are real; four-hour performance was not tested |
| EXP-076R NAAdam/reset | 270 seconds per arm | Frozen short gate failed; the family was not evaluated at four hours |
| EXP-121 selected allocation | 600-second mechanics, then 2,700-second screens | Candidate stopped before four-hour testing; four-hour reference arms do not change that |

Sources: frozen EXP075/076R campaign/task records in
`research_artifact/evidence/raw_snapshot.zip`, their terminal reports,
`lab/probe_allocation/protocol.py` and EXP121's retained terminal decision.
`evidence_scope` fields add today's interpretation alongside unchanged old
decisions in the catalog. This is a checked sample, not an assertion that every
historical experiment's duration was individually re-audited tonight.

The same rule applies to every future read: verify executed candidate horizon,
activation, comparator and validity before using a family-level conclusion.
Unknown duration means unknown, not rejected. Short-only ideas are eligible for
new full-budget consideration without inventing a new variant as justification.
This does not authorize relaunching old jobs or erase valid full-budget losses.

## Context maintenance going forward

1. Keep current operations in one small STATUS; replace stale statements rather
   than appending a second conflicting truth.
2. Keep the guide about reasoning principles, not a mandatory optimizer menu.
3. Load historical evidence only for the current question. Follow raw fingerprints
   and exact runtime/horizon instead of accepting a summary adjective.
4. Separate whole-policy exploration, causal ablation and untouched confirmation.
5. Keep unresolved possibilities visible without claiming that they will work.

Verification: focused context-rendering tests, graph/catalog checks, archive hash
checks and direct context output. No new experiment, cluster inspection, heartbeat,
cleanup of remote storage or submission action is part of this change.
