# Evidence contract

Raw JSON is authoritative. `raw_snapshot.zip` contains exact repository-relative
bytes from completed evidence through EXP-076; `manifest.json` records every
member's byte size and SHA-256. The standalone validator checks the archive without
accessing `.weco`.

The archive also preserves the early Weco proxy's per-step JSONL, candidate source,
and output traces. These are exploration-process evidence, not competition-score
rows; retaining them prevents failed autoresearch directions from collapsing into
only their final summary.

## Derived views

- `tables/run_catalog.csv`: deduplicated run-level catalog from the frozen atlas.
- `tables/experiment_summary.csv`: method/budget/evidence-scope aggregates.
- `tables/paired_gates.csv`: normalized paired gates and exact mean deltas.
- `tables/official_baselines.csv`: challenge baseline values.
- `tables/exp051_topology_pairs.csv`: exact ten-topology Adam/candidate endpoints.
- `tables/exp052_exp053_mechanism_forks.csv`: exact four-topology reset-action fork.
- `reports/campaign_atlas_report.md`: compiled campaign overview.
- `reports/full_campaign_retrospective.md`: interpretation and evidence boundaries.
- `reports/exp049_exp053_thread_retrospective.md`: final reset evidence, execution
  failures, fixes, efficiency lessons, and submission rule.
- `reports/final_implementation_review.md`: implementation/clock audit at handoff.
- `reports/offline_analysis_summary.md`: no-GPU prefix-transfer and checkpoint
  geometry diagnostics, explicitly without a four-hour prediction.

Derived tables never override raw evidence. Measured gate claims point directly to
frozen raw rows or reports; procedural audit and preflight nodes remain explicitly
separate from action-value evidence. EXP-054's numerical failed-promotion decision
is preserved with an explicit clock/checkpoint caveat. The artifact was rebuilt
only after every scored EXP-054 row persisted and all scoped pods stopped. EXP-055
was crystallized only after all six strict pairs and the gate report persisted.
EXP-056--061 were frozen after their complete local or paired gates, and EXP-062
only after ten strict rows and its rejected gate persisted.

EXP-063 is a completed zero-evaluation protocol audit under source fingerprint
`1e7020f1a785f2383b285073869833df89612e87190d75d335a341a1c66cd641`,
not the final executed EXP-065 fingerprint. EXP-064 is the completed compatibility
preflight under final fingerprint
`32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405`.
EXP-065 is the latest measured policy evidence: five independent topology pairs,
two rescue wins, two archive wins, and one tie; mean
rescue-minus-archive delta `-0.275701`; worst rescue regression `+2.166648`.
The uniform-action lane is closed and the selector-data lane is open, but no
controller was trained. EXP-066 was not run and contributes no measured rows.
EXP-067 is an explicit zero-evaluation, posthoc hypothesis freeze included via
`run_data/exp067_policy_hypothesis/preregistration.json`. Raw positive cosine is
ascent-like, `descent_alignment = -raw_cosine`, and the geometry is the last
evaluated gradient/update leading into the fork. The zero threshold still needs
frozen testing on fresh topologies; submission 48 is unchanged.

The through-075 rebuild retains every prior cutoff-67 archive member
byte-identically and fails closed if a frozen overlapping path changes. It adds
terminal EXP-068--075 source/results and selected procedural ledgers without
rewriting historical bytes. EXP-075 contributes a zero-evaluation identity
audit and runtime probe, 14 exact-hash-manifested rows, and its rejected frozen
gate. Robust primary improvement and throughput passed; worst harm and exact
same-state repeat consistency failed. Exact pod cleanup was confirmed before the
snapshot advanced, and submission 48 remained unchanged.

EXP-076 adds a zero-evaluation authority audit, terminal campaign ledger, and
exact-hash durable setup failure. It contains no scientific result row. The
failure occurred before remote runtime/evaluator binding, so public NAAdam,
reset-NAAdam, and p2/p4/p8 remain unevaluated.

EXP-076R preserves that scientific source and adds a successful Python 3.11
setup, zero-evaluation H100 runtime/evaluator probe, terminal campaign ledger,
rejected Stage-A gate, and nine exact-hash-manifested rows. Official NAAdam and
its reset increment both failed their frozen replicated gates; conditional
p2/p4/p8 was not authorized. Exact pod cleanup was confirmed before snapshot
advance, and submission 48 remained unchanged.

## Archive URI format

`archive:.weco/path/to/file.json` means the exact member named
`.weco/path/to/file.json` inside `raw_snapshot.zip`. `source:path` addresses a
member of `src/source_snapshot.zip`; `artifact:path` addresses an ordinary file
inside this artifact. A proof pointer is invalid if its target is missing.
