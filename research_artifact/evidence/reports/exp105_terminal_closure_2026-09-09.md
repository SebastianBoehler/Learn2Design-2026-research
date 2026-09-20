# EXP105 terminal closure and actual allocation accounting

Both authorized EXP105 deployments are closed. The exact successful remote
roots were removed at **17:56:32 and 17:56:45 CEST on September 9, 2026**, after
retained evidence and fresh scheduler checks passed. The owned-user queue was
empty in both cleanup observations. No science was rerun and no new job was
submitted. The failed advancement gate is unchanged.

## Evidence and lifecycle checks

The retained `capture-20260909-1739-terminal` directories contain **45 files
per deployment**: full raw rows, checkpoints, screening/selected-start arrays,
runtime probes, exact submitted batch scripts, stdout/stderr, identity and
terminal records, controller outcomes, and observer records. All 90 captured
files were rehashed locally and against the corresponding remote bytes before
deletion. Both source archives and their complete manifests were checked;
scientific fingerprint and single-expression fork checks passed. Frozen source
validators independently recomputed all four full endpoints and matched the
previous raw-hash-bound validators and successful summaries. No new Objective
evaluation occurred.

For each smoke/science job, the retained identity, frozen specification,
submitted script hash, successful controller result hash, terminal state and
successful detached observer were reconciled. Fresh accounting then verified
the exact cluster `galvani`, user `gfh527`, account `gehler`, partition
`a100-galvani`, QOS `normal`, and one allocated A100 per job. All four jobs were
`COMPLETED|0:0` and absent from a successful owned-user queue listing.

Four private nonce tombstones were verified against their retained attempt
records, then rehashed unchanged after cleanup. They remain outside the deleted
roots. Failed historical roots, old completed-campaign bytes, local raw evidence,
and all other resources were untouched. The remaining storage under each exact
removed deployment root is zero bytes; this is not a claim about other storage.

| Topology | Smoke job / allocation seconds | Science job / allocation seconds | Science node |
|---|---:|---:|---|
| 383 | 2861447 / 0 | 2861448 / 29,504 | galvani-cn203 |
| 384 | 2861449 / 1 | 2861450 / 29,486 | galvani-cn218 |

The science allocations total **58,990 seconds = 16.386111111 GPU-hours**.
Including the one-second smoke allocation, the actual debit is **58,991 seconds
= 16.386388889 GPU-hours**. Four exact job IDs were added to
`lab/round2_usage.json` only after confirming that none had an earlier debit.
Both stale active reservations were released. The ledger now records
**207.226388889 cumulative allocated GPU-hours** and no active allocation.

The governing budget remains time to the deadline; the old 104-hour cumulative
ceiling is superseded and must not be subtracted from this total to invent a
remaining allowance. The **40 science GPU-hours for confirmation and 12 GPU-hours
for contingency remain protected**. No confirmation topology was evaluated by
this closure.

## Scientific decision retained

Geometry wins topology 383 by 0.010698567679325977 loss but loses topology 384
by 0.023892411510048783. Mean geometry-minus-native is
**+0.006596921915361403**. The frozen requirement—both negative and mean at most
−0.02—fails. Cleanup establishes completion and evidence preservation, not
promotion, a new candidate, or submission authority.

## Exact retained records

- Deployment pointers: `run_data/exp105/latest-383.json` and `latest-384.json`.
- 383 root: `run_data/exp105/exp092-fresh-pair383-20260909-091549-cdbf7a33/`.
- 384 root: `run_data/exp105/exp092-fresh-pair384-20260909-091719-cdbf7a33/`.
- Each root retains `terminal-validation-20260909-155617-utc.json`,
  `cleanup-20260909-155617-utc-intent.json`,
  `cleanup-20260909-155617-utc-transport.json`, and
  `cleanup-20260909-155617-utc.json` with exact accounting, hash manifests,
  removed paths and preserved nonce hashes.
- Once-only debit record: `run_data/exp105/usage-closure-20260909-1757.json`,
  including before/after ledger hashes and released reservations.
- Closure adapter: `run_data/exp105/close_terminal_20260909.py`; it is an executed
  historical adapter, not a reusable cleanup launcher. Do not invoke it again
  against the now-deleted roots.
- Scientific endpoints and frozen gate remain in
  `exp105_paired_results_2026-09-09.md` and
  `run_data/exp105/paired-endpoints-20260909-1739-terminal.json`.
