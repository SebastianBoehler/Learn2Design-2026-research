# Public-release readiness (2026-10-30)

Updates `2026-10-18-restructure-proposal.md`, whose decisions stand. This repository stays private
as the full record. The public repository is a fresh-history export of a scrubbed tree. It is
released after the SPRIND embargo ends and the organizers agree. Nothing here is public yet.

## Findings (checked October 30)

**Secrets.** gitleaks over all history and the working tree found no keys or tokens. No `.env`,
key or credential file was ever committed. The only real hits are untracked Codabench portal
snapshots in `run_data/round2/portal-*.json`, which hold presigned S3 upload URLs and are ignored.
The other hits are hash fields in raw JSON. `docs/operations/mlcloud.md` keeps keys, MFA material
and SSH config out of the repository.

**Private or internal material (exclude from the export):**
- `technical_report/handoff-20261029-persona-review.md` and `technical_report/persona-review-20261029.md`:
  simulated reviews by named judges and organizers.
- `docs/research/2026-10-14-handoff.md`: names the RunPod account and its balance.
- `imb.py` (untracked; third-party build output) and `.journal/day-review-20261011/fastsim3/.mpl/` (cache).

**Identity and infrastructure strings (not secrets; scrub in the export only).**

| String | Count | Where |
|---|---|---|
| Cluster user `gfh527` | 1,331 tracked files | raw data, plus 259 `lab/*.py` |
| Lustre work path | 144 lab/tools files | |
| Slurm account `gehler` | 3 deploy and plan files | |
| `/Users/sebastianboehler` | 81 files | includes the RunPod key path in 10 `lab/experiments/exp0xx` files |
| SSH socket path | 1 file | `lab/correlated_proposals/ssh` |

Frozen raw keeps its strings here, because its SHA-256 identity is part of the evidence chain. The
export records a private-to-public hash map instead.

**Commit metadata.** Our commits use the GitHub noreply address. Other contributors' emails come
only from the organizers' public upstream history. A fresh history drops both.

**Size.** 10,952 tracked files, 628 MB tracked, `.git` 495 MB. The bulk is explainer MP4s
(~90 MB plus old versions), `dataset/dataset.h5` (73 MB, upstream), `lab/transfer/*/data`
(73 MB of result JSON) and `.journal/.../fused2` plus `fastsim3` data (~176 MB).

**Tests and tooling.** `make audit` passes 2,544 tests and fails 1: `research_artifact/tests/test_report.py`
asserts that `technical_report/main.pdf` has at most 4 pages, and it has 5. The submitted report is
`technical_report/submission-20261104/report.pdf`. `tests/` and `concept_lab/tests` pass but are
not part of `make test`. The fused2 tests need `differometor_fast` installed. There is no linter
config. Default ruff finds 2,306 issues, 1,901 of them semicolon or colon one-liners.

**Packaging.** `pyproject.toml` still carries upstream metadata and declares only upstream's
dependencies. Our code also needs matplotlib, scipy, optax, plotly, finesse, gwinc, tueplots,
Pillow, pytest and `differometor_fast`. `uv.lock` is ignored. `CITATION.cff` points at the private
repository and has a pre-release date.

**Licences.** The root MIT licence covers our code. Upstream MIT is in `upstream/LICENSE`, and
`THIRD_PARTY_NOTICES.md` covers the Imbernoulli-derived packages. Still to check: copied code in
the `lab/` wrappers of `ParallelAdamSubmission`, and a licence file for `fastsim3/vendor`.

## Plan

**Phase 1: in this repository, now (no history rewrite, frozen code untouched).**
1. Extend `.gitignore` to cover LaTeX build files, `.mpl/`, `.venv*`, `.claude/` and `imb.py`.
2. Point the page-count test at the submitted PDF, or retire the living-paper check. Add `tests/`
   and `concept_lab/tests` to `make test`. Guard the fused2 tests with a skip when
   `differometor_fast` is missing.
3. Rename the project in `pyproject.toml`. Add a `research` extra with the dependencies listed above,
   commit a lock file and fix the pytest section.
4. Add `lab/INDEX.md`, tagging each package as core, frozen campaign or experiment.
5. Add a newcomer README path: install, validate the submitted ZIP, one short local run, rebuild one
   report figure. Correct the attribution of `tools/`.
6. Add a ruff config. Fix only F401 and E401 in live code: `lab/campaigns`, `lab/analysis`,
   `lab/experiment*.py`, `tools/` and the S2fTX code. Reformat that live code. Frozen campaign
   sources stay byte-identical, because their hashes are recorded.

**Phase 2: export script (`tools/release/export.py`).**
1. Build the tree from a keep-list. Apply the exclude list above. Drop the tracked `.mpl` cache
   and `.controller.lock` files.
2. Replace the identity strings with placeholders (`$USER`, `$WORK`, `<slurm-account>`, `~`), and
   write a manifest that maps each private file hash to its public hash.
3. Move `fused2/` to `lab/s2ftx/` and `fastsim3/` to `lab/fastsim/`, with their data under
   `run_data/post-competition/`. Remove the 13 byte-identical `fastsim` duplicates.
4. Move the MP4s to a GitHub Release and link `dataset.h5` from upstream. Ship bulky result JSON as
   a Zenodo archive with a DOI.

**Phase 3: verify the export in a clean clone.** Install from the lock file, run `make audit`,
validate submission 629, and reproduce one headline number and one report figure.

**At release (after the embargo).** Remove the embargo flags (21–26 files). Set the `CITATION.cff`
URL, version, date and preferred citation. Release `differometor-fast` at the same time.

## Decisions for the author
- Placeholders for identity strings in the export (recommended), or keep them as they are.
- `differometor-fast` as its own repository released at the same time (as the README says), or vendored here.
- Bulky results in the tree, or in a Zenodo archive (recommended for `lab/transfer/*/data` and fused2 data).
