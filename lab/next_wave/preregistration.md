# NEXT-WAVE-001: paired clock check and distinct-method screen

Approved by the user on September 25, 2026. Exactly three concurrent Galvani
A100 lanes, two waves on already measured topologies, and no Codabench upload.
All six science arms run to 14,400 scored Objective seconds; pilot outcomes are
mechanics checks only and never early performance rejection. The approved
[proposal](../../docs/research/2026-09-25-next-wave-proposal.md) defines the
methods, expected raw signatures and interpretation limits. Exact seeds/base
hashes and arm ordering are in `protocol.py`.

| Wave | Lane 0 | Lane 1 | Lane 2 |
|---|---|---|---|
| 0, matched 426 | UPDATE_COOLING C | PORTFOLIO P contemporary repeat | FIXED_U contemporary anchor |
| 1, matched 425 | UPDATE_COOLING C | LOOKAHEAD on S | ROUTING on native16 |

Before wave 0, run 2,400-scored-second mechanics pilots for C426, L425 and
R425, each after a zero-evaluation infrastructure smoke. C must reach its
post-acquisition optimizer steps; R must reach the first 1,800-second routing
episode. The three pilots and all their source-specific raw validators must
pass before any wave-0 science arm. Wave 1 starts only after all three wave-0
science arms and their validators succeed. Within each wave, zero-evaluation
smokes precede each full arm. `afterok` dependencies and no requeue/retry keep
the three-lane bound; no 427/428 or new controls on 425 are scheduled.

Each pilot and full arm requests one A100, four CPUs, 32 GiB. Pilot Slurm
envelope 01:05; full envelope 04:35. Smokes request two CPUs, 8 GiB and five
minutes. The theoretical allocation envelope is roughly 1h05 + 4h35 + 4h35
plus smoke and queue, not an exact finish ETA. Start and finish times come from
Slurm after dispatch. No early loss cutoff. A missing or failed predecessor
blocks descendants; there is no automatic replacement.

Freeze the exact source archive, rank4 asset, test receipt, dependencies,
source/base/fork hashes, six assignments, pilot gates, expected raw fields and
controller nonces before submission. Use only `mlcloud-galvani`, live cluster
`galvani`, Slurm user `gfh527`, account `gehler`, partition `a100-galvani`,
QOS `normal`; obey `docs/operations/mlcloud.md`. Unrelated pending jobs
2905013/2905014 are outside this campaign. Preserve local and remote raw bytes
until source-specific validation and exact terminal accounting complete.

No method is promoted by this development panel alone. A C endpoint win tests
its **whole** changed cooling schedule (including higher initial alpha), not
wall-time dependence alone. L/R comparisons against historical 425 controls
are screens and require matched parent repeats before causal attribution. Any
small 426 advantage needs replication against the observed 0.251 P426 repeat
spread. Untouched 427/428 remain reserved for later frozen confirmation.

For R, each accepted child receives its complete 300-second coordinate freeze
and 600-second replacement protection measured from **actual scored insertion**.
The 7,800-second end of special protection in the research sketch is nominal;
last-episode probe time can move the exact end slightly later. No new routing
episode begins after the scheduled 7,200-second episode.
