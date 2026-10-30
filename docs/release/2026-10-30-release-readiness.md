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

## Status (October 30, evening)

**Done in this repository.**
- `.gitignore` covers LaTeX builds, caches and extra venvs.
- The page test checks the submitted PDF. `make test` covers all four suites. A root
  `conftest.py` turns failures on missing untracked `run_data/` files into skips, so a clean
  checkout runs the suite: 2,232 tests pass and the rest skip with the missing path.
- `pyproject.toml` has our own name and extras (`research`, `physics`, `transfer`, `explainer`,
  `citations`). `requirements-lock.txt` pins the working environment.
- `make lint` / `make format` (ruff) cover the code without recorded source hashes. Campaign and
  experiment sources stay byte-identical.
- `lab/INDEX.md` lists what is maintained and what is frozen. The README has a tested quick start
  and the correct final rank (13 of 110).

**Export.** `make release-export OUT=<new dir>` runs `tools/release/export.py`:
- It drops the private files listed above, the MP4s and `dataset.h5`. The export tooling itself
  stays private.
- It moves `.journal/` to `journal/` and keeps symlinks and executable bits.
- It replaces cluster accounts and home paths with placeholders of the same shape
  (`/mnt/lustre/work/account/user`, `/Users/user`, `user`, `account`), also inside ZIPs.
- It rewrites recorded SHA-256s of changed files, writes `RELEASE_MANIFEST.json`, and makes one
  commit in a new repository. No identity strings remain.
- In the export, installed from the lock file, `make test` matches the clean checkout except for
  six tests of a combined fingerprint over frozen sources that contained a home path (EXP-072 to
  EXP-076). The export lists them in its manifest, and `conftest.py` marks them as expected
  failures there.

**Left before publishing.**
- Remove the embargo flags (21–26 files). Set the `CITATION.cff` URL, version, date and preferred
  citation, and the public repository URL in the report.
- Release `differometor-fast` at the same time (see below).
- Publish the raw-data archive (about 1 GB of packages the skipped tests use, plus bulky result
  JSON) on Zenodo with a DOI, and attach the MP4s to a GitHub Release.
- Check the licence notices for the `ParallelAdamSubmission` wrappers in `lab/` and add a licence
  file for `fastsim3/vendor`.

## Decisions (October 30)
Placeholders for identity strings in the export: yes. Private material: excluded. Bulky results:
Zenodo. `differometor-fast` is its own repository and a PyPI package, released at the same time.
All repositories stay private until the organizers agree.

## differometor-fast (October 30)

The package is a drop-in for differometor: `import differometor_fast as df` provides differometor's
top-level names, and `patch_differometor()` switches code that imports differometor. Its parity
tests now cover differometor's own Voyager and aLIGO setups (three modulation modes, frequency
sweeps of 1 to 100 points including 1–10 Hz, carrier sweeps, gradients), all within 1e-11 of
the refined reference. The dependency pins are relaxed to `differometor>=0.0.5,<0.0.7` (0.0.6
changed only plotting) and `jax>=0.9.0.1` (tested on 0.9.0.1 and 0.12.0.1). Version 0.2.0 builds,
passes `twine check --strict`, and its wheel passes the tests in a clean environment without
dfbench. CI runs on push; `publish.yml` uploads a GitHub release to PyPI by trusted publishing.

Three commits (October 25–26) named the Ferranti account, user and `/weka` paths in an H100
benchmark note. History was rewritten to the export placeholders. `f6c48a2` (cited by the
October 28–29 runs) and all earlier commits keep their hashes. The rewritten commits:

| Original | Rewritten | Commit |
|---|---|---|
| `a8c1229` | `05fd97b` | H100 benchmark (Ferranti job 484939) |
| `5e3cfb3` | `ed3a0dc` | docs: speed against Finesse 3 re-measured |
| `c6da58c` | `6e2847b` | docs: Finesse startup includes its import |

The drop-in and packaging work is `d7706ed` on top. The cleaned history was force-pushed to the
private GitHub repository on October 30; CI passes there (Python 3.11 with dfbench, Python 3.13
with the newest jax and differometor).

The original history is kept here as `docs/release/differometor-fast-pre-scrub.bundle`, which the
export leaves out. The research repository's `fast` extra installs the package from PyPI.

**Left before publishing differometor-fast.** PyPI has a pending trusted publisher for this
repository, `publish.yml` and the `pypi` environment (added October 30; it does not reserve the
name). Make the repository public, then publish a `v0.2.0` GitHub release; the workflow uploads it. Before that, rerun the GPU parity on the release commit if the engine changes.
