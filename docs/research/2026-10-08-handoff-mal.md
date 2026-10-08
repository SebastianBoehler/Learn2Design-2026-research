# Handoff: MAL lead, x9 running (October 8, ~21:50 Berlin)

For the next thread (Codex). Read `STATUS.md` (October 8 entries), then
[first principles](2026-10-08-first-principles.md) and the
[literature review](2026-10-08-literature.md). Deadline: October 15 AoE. Submission
449 is current; replacing it needs the user's explicit approval (user uploads manually).

## Where we stand (A100, vs fresh exact 449, same topology and optimizer seed)

| Variant | Fresh topologies | Round 3 (8 cases) | Package |
|---|---|---|---|
| MA (merit-admission audition) | −0.073 over 12 (11/12, LOO −0.100…−0.053) | −0.251 (7/8) | `run_data/final-ma-20261008/package.zip` aa6e82b2…, static VALID, `--run-local` exit 0 (f1) |
| **MAL v1** (MA + library v1: 35 deep endpoints, 11 topologies) | **−0.197 over 12 (11/12, LOO −0.216…−0.151)** | −0.236 (7/8) | `run_data/structgen-20261008/mal-v1/package.zip` 299d7d0d…, static VALID |
| MAL v2 (library v2: 58 entries, 18 topologies) | running (x9) | — | `run_data/structgen-20261008/mal-v2/package.zip` 5417d3cf…, static VALID |

Closed today: light-mass mutants (x8), Urania zoo templates (−0.137 on our metric).

## Update October 9, ~01:05: x10/x11 queued (see STATUS)

MAL v2 ≈ MAL v1 (paired +0.018 over 10 topologies); the 1800 s audition cap and the
initial-merit library screen are the suspects. MAL3 (fewer near donors, whole library)
and MAL4 (+ exact C4 rotations of deep designs, three rungs) are being tested on fresh
panels 5 and 6 with exact-449 and MAL v1 controls. Compare with
`lab.submission_clean.compare ... --sync r3diag-x9-20261008 r3diag-x10-20261009 r3diag-x11-20261009 --table`.
Decision: the arm with the best fresh mean over panels 5+6 (paired, robust to dropping a
topology) becomes the candidate; ties go to the simpler MAL v1.

## Running: x9 (jobs 2949784–2949815, root `r3diag-x9-20261008`), ends ~00:00–02:00

- Fresh panel 4 = Random(20261010).randint(1, 2**31−1) × 6: 752030431, 500702941,
  1421832150, 1720468559, 90581388, 1576346417, optimizer seed 20261010:
  `clean` (exact 449) vs `mal` (v1) vs `mal2` (v2). Panel 4 is prospective for both.
- `mal2` on panels 1–3 (first optimizer seed; pairs with x5 `mal` and x1/x3/x4 `clean`).
  Library v2 contains endpoints from panel 1–3 topologies; MAL excludes the target's own
  topology, so these pairs are leak-free but not fully prospective.
- `runlocal` of mal.zip and mal2.zip (official validator, 4 h).

Collect: `.venv/bin/python -m lab.submission_clean.compare run_data/policies-20261007/raw --sync r3diag-x9-20261008 --table`
(arms appear as `mal`, `mal2`). Run-local rows: rsync `r3diag-x9-20261008/tasks/x9-runlocal-*/result.json`.

## Decision rule for the upload recommendation

- Recommend MAL v2 if panel 4 mean(mal2 − clean) ≤ −0.10 and mal2 is not worse than mal by
  more than noise (≈ 0.03) on panel 4 + panels 1–3; else MAL v1 (already shown −0.197).
  Either needs its run-local exit 0. Present both to the user; the user uploads.
- Upload size ≈ 95 MB (Claude-in-Chrome uploads cap at 10 MB).

## Next experiments (ranked, see first-principles §6)

1. Library flywheel: run MAL on many new fresh topologies purely to harvest deep endpoints;
   rebuild with `PYTHONPATH=. .venv/bin/python -m lab.structgen.library --out <json>`;
   build with `lab.submission_clean.build --variant MAL --library <json>`; validate on a
   newly drawn panel with exact-449 controls.
2. D4-augmented library transfer. 3. Operating-point re-lock of transplants. 4. Finesse
   continuation. 5. Skeleton-diverse admission.

## Mechanics (proven today)

- Plan: `PYTHONPATH=. .venv/bin/python -m lab.r3_replay.plan --out <stage> --root <remote root> --assets run_data/r3diag-20261006/stage/assets --wave <w> --time-limit 04:45:00 --job pkgx:-1:<pkg>@<topo>@<opt>:14400 ...`
  (kinds added today: `lmtest`, `runlocal`; zsh: `${=J}`).
- Stage: fresh root mode 700; `repo/lab` (campaigns r3_replay reset_age nls geometry
  submission_clean basins structgen); `assets` copied from an existing root; package dirs
  `<root>/<pkg>/`; verify sha256 (`LC_ALL=C sort -k2`); launch per task on the login node with
  `lab.r3_replay.launch` (see any `stage-x9` task). Monitor with explicit job-ID lists
  (`sacct -j <comma list>`; a range `a-b` is read as one job).
- GPU memory: batched gradients of > ~8 designs OOM on the 40 GB A100s; chunk.
- Local CPU: full optimizer runs need > 36 GB RAM — smoke only code paths (see
  `test_structgen.py` and the audition smoke pattern in STATUS).
- Pending jobs named `fusion-nn008-*` under the account are not ours; leave them.
