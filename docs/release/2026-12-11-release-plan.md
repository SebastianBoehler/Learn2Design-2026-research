# Release plan: this repository as the preprint's code artifact (2026-12-11)

Supersedes the export route of `2026-10-30-release-readiness.md`: the repository is already public with its history,
so the tree is cleaned in place and no history is rewritten. Measured on a fresh clone of `af703f4a1` (macOS arm64,
Python 3.12.13, `requirements-lock.txt`). Nothing in this plan has been executed.

## 0. What a first-time reader meets today

The GitHub front page lists 29 root entries (`.claude`, `.journal`, `.weco`, 15 folders, 11 files), then the README.

| # | Observation (measured) | Section |
|---|---|---|
| 1 | Clone is 5.36 GiB packed, 8.52 GB checked out, 43,236 files. Recorder arrays (`*.rec/*.npz`) are 5.42 GB of it | 2.4 |
| 2 | README says most raw data is local-only and that `dataset/dataset.h5` is left out. Both are false for this tree | 4 |
| 3 | `pip install difo` and the `fast` extra (`differometor-fast[dfbench]>=0.2`) fail: neither name is on PyPI | 6.3 |
| 4 | The README's "rebuild the report's figures" command fails on a clean clone (home-directory path) after overwriting two tracked figure PDFs of the emailed report | 4.6 |
| 5 | 1,924 of 3,834 relative Markdown links do not resolve in the tracked tree (67 in `STATUS.md`, 11 in the research guide, 784 absolute `/Users/...` links in the claim ledger) | 6.6 |
| 6 | `.journal/` (hidden, dated name) holds 94 % of the bytes and the post-competition engine; `STATUS.md` is 2,180 lines; `lab/INDEX.md` omits 21 tracked packages, among them `agentkit/` (the `bin/lab` toolkit) | 2.2, 3, 2.3 |
| 7 | `technical_report/arxiv/main.tex` still sets `\embargotrue`; 32 text files carry embargo wording. `CITATION.cff` has the October title and date, no version, no preferred citation | 6.7, 4.9 |

What works: install from the lock file (20 s), the 30-second quick start (1 min 52 s wall on a loaded laptop), the
submission hash and validator, `technical_report/arxiv/figures.py` (five paired statistics of the report in 1 s from
committed data), `bin/lab --help`, `make lint`.

## 1. Inventory

Tracked size and count at HEAD; on-disk size where it differs.

| Path | Tracked | Role | Verdict | Reason |
|---|---|---|---|---|
| `README.md` | 102 lines | Front page | rewrite | items 2–4 above; outline in §4 |
| `STATUS.md` | 223 KB | Operational log, read by agents and `lab/research_context.py` | reorganize | §3 |
| `AGENTS.md` | 56 lines | Agent contract | edit a few lines | names `technical_report/main.tex` as the living paper; `.journal`; status workflow |
| `LICENSE`, `THIRD_PARTY_NOTICES.md`, `CITATION.cff`, `Makefile`, `pyproject.toml`, `requirements-lock.txt`, `conftest.py` | — | Licence, notices, citation, build, dependencies, test policy | keep; extend (citation: rewrite) | §4.9, §6 |
| `.gitignore` | 92 lines | Inherited from upstream plus ours | prune | ignores `.github`, `uv.lock`, `data/`, `results/`, `tmp*`, `*scratch*`; 1,581 tracked files under `.journal/2026-12-*` match an ignore rule and were force-added |
| `bin/lab` | 1 file | Toolkit entry point | keep | hard-codes `$ROOT/.venv/bin/python`; allow `$LAB_PYTHON` |
| `lab/` | 6,804 files, 85 MB (68 MB is `transfer/*/data`) | Harness, toolkit, studies, frozen campaigns, 358 test files | keep; refresh `INDEX.md` (§2.3) | names are recorded in receipts |
| `.journal/` | 32,837 files, 8.02 GB (21 GB on disk) | Engine `fused2/` (81 scripts), campaign raw, toolkit store `data/lab` (6.55 GB), solver archives, December review workspaces | rename to `journal/` | §2.2 |
| `submissions/` | 38 files, 4.5 MB | Manifests; `final-629/` exact ZIP, source, receipts | keep as is | protected |
| `run_data/` | 984 files, 12 MB (136 GB on disk, ignored) | September–October raw; tracked receipts are force-added | keep as is | recorded paths; `final-upload-20261016/` is local-only and mirrored in `submissions/final-629/` |
| `research_artifact/` | 358 files, 187 MB (4.2 GB on disk) | Catalog, frozen evidence (90 MB), explainer film (95 MB, 7 MP4s 79 MB) | keep; MP4s: owner decision | catalog and evidence are hash-bound |
| `technical_report/` | 129 files, 23 MB | `arxiv/` (current), `submission-20261104/` (as emailed), September draft at top level | keep paths; rewrite its README | README describes the September draft as current |
| `docs/` | 909 files, 76 MB | `research/` (648 dated notes), `talk-20261211/` (35 MB), `explainer/`, `publications/`, `log/`, `release/`, contracts | keep; fix links | §6.6 |
| `.weco/` | 44 files | Weco campaign records | keep as is | protected |
| `.claude/skills/l2d-research/` | 2 files | Agent skill for `bin/lab` | keep | force-added while `.claude/` is ignored; say so in `.gitignore` |
| `learn2design/`, `tests/`, `tools/validate_submission.py`, `competition_data/` (1,042 files, 15 MB), `upstream/` (6.6 MB) | — | Organizer scaffold, validator, round data of all teams, README, licence, media | keep as is | installed package and paths the code reads |
| `dataset/` | 7 files, 89 MB | Organizer dataset (`dataset.h5` 75 MB, dashboard 14 MB) | keep; fix README | already in history, so removing it saves nothing |
| `tools/` | 7 files (6.6 GB on disk: ignored `gravitune_cache/`) | GraviTune re-scoring, `release/export.py` | keep; retire `release/` | export route is superseded (§2.2) |
| `concept_lab/` (24 files), `output/pdf/` (5 PDFs) | 1.7 MB | Builds explainer data; status reports of October 8–16 | keep | imported by tests; cited by frozen manifests |
| `docs/release/differometor-fast-pre-scrub.bundle` | 0.9 MB | Pre-scrub history of another repository | remove from tree (owner) | undoes that repository's scrub; stays in history |
| Tracked junk | 5 `*.pid`, 3 `.controller.lock`, `fastsim3/.mpl/fontlist-v3.11.0.json` | Process files, cache | remove from index | already ignored patterns; not evidence |
| Local only (ignored) | `.venv*` 2.6 GB, `.worktrees`, `htmlcov/`, `.coverage`, `.DS_Store`, `__pycache__/`, `learn2design.egg-info/`, `tmp/`, `data/`, `.scratch/`, `imb.py`, `uv.lock`, `.learnings/`, `.private-reviews/`, LaTeX build files, `docs/interactive-paper/` (build leftovers) | Local state | ignore | invisible to readers; optional `make clean-local` |

By type: `.npz` 5.53 GB, `.json` 1.58 GB, Slurm `.err` 0.72 GB, `.sqlite` 121 MB (six identical 20 MB copies of one
atlas), `.mp4` 79 MB, `.h5` 75 MB. One file exceeds 50 MB (`dataset.h5`), none 100 MB. Five pickles are tracked
(`dx1-20261130/local/*/ckpt.pkl`, `gm1-20261129/models/*.pkl`); `DATA.md` should name the code that reads them.

## 2. Target tree and moves

### 2.1 Tree

```
README.md  DATA.md  STATUS.md (≤100 lines)  AGENTS.md  LICENSE  THIRD_PARTY_NOTICES.md  CITATION.cff
Makefile  pyproject.toml  requirements-lock.txt  conftest.py  .github/workflows/ci.yml
bin/lab
lab/                 INDEX.md lists every package: toolkit, studies, frozen campaigns
journal/             was .journal/ (path-only move); `.journal` remains as a tracked symlink
  README.md          what each folder is, in plain words
  day-review-20261011/fused2/        S2fTX engine; data/<campaign>-<date>/; data/lab/ = toolkit store
  day-review-20261011/fastsim{,3}/   solver archives
  2026-12-0*/                        December review workspaces
docs/log/status/2026-{09..12}*.md    dated entries moved out of STATUS.md
submissions/ run_data/ research_artifact/ technical_report/ .weco/        unchanged
learn2design/ dataset/ competition_data/ upstream/ tests/ tools/ concept_lab/ output/   unchanged
```

The tree stays close to today's on purpose. Receipts, manifests, the catalog and 880 rows of `data/lab/runs.jsonl`
record `lab/`, `run_data/`, `research_artifact/` and `.journal/...` paths, and the toolkit, three clusters' deployed
trees and several worktrees use them. The gains are in accuracy, packaging and two moves.

### 2.2 `.journal/` → `journal/`: decision

| | Keep and document | Rename, path only, with compat symlink (recommended) |
|---|---|---|
| Reader | Evidence and engine stay in a hidden folder. `ls`, Finder and `rg` (skips hidden paths by default) do not show them | Visible on disk and in search |
| Frozen bytes | Unchanged | Unchanged: `git mv` changes no blob. Raw JSON keeps `.journal/...` strings, which resolve through the symlink |
| Work | README and `DATA.md` text only | One pause of all agents (about 30 min), then mechanical edits |
| Ignore rules | Ten negation rules plus force-adds stay | Rewritten once for `journal/` |
| Risk | None | Open branches and worktrees need a merge with a raised rename limit; Windows checkouts need `core.symlinks` for frozen code |

Recommendation: rename. Do not use `export.py`'s content rewrite in place: it edits raw JSON and ZIP members and
re-derives their recorded SHA-256s, which was acceptable for a separate copy but would break byte identity with the
cluster copies here. Reuse only its `RELOCATE` pattern on maintained text.

```bash
git mv .journal journal            # renames the directory, so ignored content (13 GB) moves with it
ln -s journal .journal && git add .journal
```

| Breaks | Count | Fix |
|---|---|---|
| `lab/agentkit/project.json` paths | 19 values | rewrite to `journal/...` (still works unedited through the symlink) |
| Maintained Python and shell | 22 more files in `lab/`, `technical_report/arxiv/figures.py`, `paperfigs3.py`, `docs/talk-20261211/poster/A1/design_data.py` | apply `RELOCATE`; `make lint` |
| Tests | 20 files in `lab/tests` | apply `RELOCATE`; run them |
| November–December campaign sources (`lab/hx1`…`hx6`, `ct1`, `gm1`, …) | 55 files | leave byte-identical; the symlink serves them. The nine deployed source files (`ct1/*`, `hx1/context.py`, `hx1/sandbox.py`, `hx5/hx5_runner.py`, `job.sbatch`, `submit.sh`) contain no `.journal` string and the two deployed data files keep their bytes, so cluster source identity is untouched |
| Recorded paths in raw | 288 files under `fused2/data`, plus `runs.jsonl` and `ideas.jsonl` | leave; add the row to `docs/release/MOVED.md` |
| Recorded SHA-256s | 2,867 files under `.journal/` hold hash records | none change. Proof: the sorted list of blob IDs from `git ls-tree -r` is equal before and after, apart from the files edited above |
| Markdown links | `docs/research` 97 files, research guide, README, AGENTS, STATUS, publications, talk | extend `docs/release/fix_moved_links.py` with the new row and run it on living documents; dated notes get link targets only |
| `.gitignore` | 10 rules | port to `journal/`; drop `.journal/*` |
| `tools/release/export.py`, `lab/tests/test_release_export.py`, `make release-export` | 3 | retire: move to `docs/history/` or delete, and drop the `RELEASE_MANIFEST.json` branch in `conftest.py` |
| Local processes (`watch.pid`, queue pump, scheduled checks) | — | stop before, restart after; cluster roots do not contain the name |
| GitHub URLs to `.journal/...` on `main` | — | the preprint cites a tag (§7, phase 6), whose URLs never change |

The engine stays at `journal/day-review-20261011/fused2/`. Its `data/` folder (7.9 GB of raw) sits inside it and 91
Python files in `lab/` put that path on `sys.path`, so moving it into `lab/` is a second, larger migration with no
gain for the preprint. `journal/README.md` and a row in `lab/INDEX.md` explain the name instead.

### 2.3 Other moves

- `STATUS.md` log → `docs/log/status/` (§3).
- No move for `technical_report/` (the top-level September draft, `sections/attribution.tex` and `figures/` have 41
  inbound links and a test). Rewrite `technical_report/README.md`: `arxiv/` is the current report,
  `submission-20261104/` is as emailed, everything else is an earlier draft.
- No move for `output/pdf/`, `concept_lab/`, `tests/`.
- `lab/INDEX.md` gains the missing rows. Maintained: `agentkit/` (toolkit; 35 files), `atlas/`, `valley/` (when
  committed), `lib6/`, `r1/`, `r2/` (method modules the toolkit runs). Frozen November–December campaigns: `hx1`–`hx6`,
  `ct1`, `dl1`, `dx1`, `fl1`, `gm1`, `gs1`, `gx1`, `pb1`, `st1`, `st2`, each with its protocol note in
  `docs/research/`. It also names the files deployed to clusters, which are hash-bound (`galvani.deploy` in
  `project.json`).

### 2.4 Size

No history rewrite means a full clone stays at 5.4 GiB whatever the tree holds. Three steps, in order of cost:

1. Document a partial clone in the README and `DATA.md`.
   ```bash
   git clone --filter=blob:none --no-checkout https://github.com/SebastianBoehler/Learn2Design-2026-research
   cd Learn2Design-2026-research
   git sparse-checkout set --no-cone '/*' '!**/*.rec/*.npz' '!/journal/**/*.err' && git checkout main
   ```
   The patterns were checked on a local clone (with `.journal`): 2.3 GB and 35,875 files, no recorder array or Slurm
   log. The blob filter against GitHub is still to be run in phase 1. Without `journal/` altogether the checkout is
   0.5 GB.
2. Stop committing recorder arrays from now on. `lab/atlas/recorder.py` output goes to an ignored folder and to a
   dated archive (Zenodo) with a tracked SHA-256 manifest. Only `lab microscope`, `lab atlas` and
   `lab/analysis/an1_points.py` read them. They average 7.5 MB per recorded run and reach 20 MB at four hours, and the
   pack is already above the 5 GB that GitHub recommends as the upper bound. Add a CI guard: fail when a commit adds a
   file above 10 MB.
3. Owner decision: remove the existing 5.42 GB of recorder arrays from the tree after the archive has a DOI (they
   remain in history and in the archive, with the manifest in the tree). This shrinks checkouts and shallow clones,
   not full clones. `make data-recorder` fetches and verifies them.

## 3. `STATUS.md`

- Root `STATUS.md` keeps the title and the "Readout" section (today 13 lines) and gains "Active campaigns" (cluster,
  batch IDs, authority scope), "Open decisions" and "Where the log is". Cap 100 lines.
- The 82 dated entries and the older `##` sections move verbatim to `docs/log/status/2026-12.md`, `2026-11.md`,
  `2026-10-*.md` (October is 2,050 lines: split at its existing `##` headings) and `2026-09.md`, newest first inside
  each file, with `docs/log/status/README.md` as the index. These are moved text, so the 300-line guide applies to the
  split, not to rewriting them.
- Agent workflow: `AGENTS.md` item 1 stays true. Its last paragraph becomes "add the dated entry to
  `docs/log/status/<year>-<month>.md` and update the readout in `STATUS.md` when the state changes". The skill
  (`.claude/skills/l2d-research/SKILL.md`), `lab/agentkit/README.md`, `lab/hx6/briefs.py` (frozen) and
  `research_artifact/catalog/current_campaigns.json` name `STATUS.md` only as a file, so they keep working.
  `lab/research_context.py` reads the whole file; `make context` then returns the short page, which is what an agent
  context should receive.
- The claim ledger cites `STATUS.md:85` and similar line numbers. Entries are prepended, so these drift with every new
  entry already. Replace them with the entry's date-time heading and the new file, and record the commit the ledger
  was checked at (`"checked_at": "af703f4a1"`).
- Check: the concatenation of the new files equals the old log (`diff` on sorted entry blocks);
  `lab/tests/test_research_context.py`; link check.

## 4. README outline

1. **What this is** (5 lines): the competition, the entry (629, −0.418, rank 13 of 110), one sentence on the method,
   one on the post-competition work, links to the arXiv PDF and the submitted report.
2. **Results with receipts** (table, at most 8 rows, each with its file): official score
   (`journal/.../official-round4/leaderboard.csv`, `submissions/final-629/receipt-629.json`); same method on the fast
   solver; coarse-first at 30 min and 4 h; reskeep256 at 4 h (`STATUS.md` readout, claim ledger). Every row names its
   clock and case set.
3. **Repository map**: the §2.1 tree as a table, with "maintained" or "frozen as it ran" per row.
4. **Install**: Python 3.11–3.13, tested on 3.12.
   ```bash
   uv venv --python 3.12 && uv pip install -r requirements-lock.txt -e .   # exact environment
   uv pip install -e ".[research]"                                        # or: latest compatible
   ```
   Extras: `research`, `fast` (once it installs, §6.3), `figures` (new: playwright, pypdf), `physics`, `transfer`,
   `explainer`, `citations`, `cuda12`/`cuda13`. System tools for figures: Chrome, Ghostscript, poppler, a TeX
   distribution. `lab` is not an installed package: run from the repository root.
5. **Quick start on CPU** (each verified on the clean clone): `make verify-submission` (hash and validator, under 1
   s); `make quickstart` (30-s random search on one public case, about 2 min with compilation); `make report-stats` (1
   s); `make test-fast`.
6. **Reproduce the report** (`technical_report/arxiv/main.tex`). Present state and gaps:

   | Item | Script today | From committed data | Gap |
   |---|---|---|---|
   | Statistics in §§4–5 (faster solver, 60-min gap, coarse-first on three panels) | `arxiv/figures.py` | yes, verified | none; becomes `make report-stats` |
   | F1–F5 | `arxiv/paperfigs.py` with the poster generators in `docs/talk-20261211/poster/A1/` | not run here | needs Playwright with Chrome, pypdf, Ghostscript, `pdftoppm` and network (Google Fonts); undeclared. Bundle the font; add the `figures` extra |
   | F6, F7 | `arxiv/paperfigs2.py` | not run here | same; `fig5_anchors.json` and `design.json` are committed, their builder `design_data.py` reads `journal/.../hx5-20261129` |
   | F8 | `arxiv/paperfigs3.py` | not run here | band edges are typed in from the solver's `gravitune_grids.json` |
   | Other numbers in the text | `docs/publications/numbers.yaml`, `check_numbers.py` (0 unregistered numbers in `main.tex`) | registry names a source per number | six entries unverified per `arxiv/RELEASE.md`; no command per number. Add a `command:` field and `make report-numbers`, which runs each and compares |
   | Submitted report figures | `submission-20261104/figures.py` | no | reads `~/Documents/GitHub/differometor-fast/...` and overwrites the tracked PDFs beside it. The folder stays as emailed: remove the command from the README; if the figures must be rebuilt, add a wrapper outside the folder that supplies the grid file and writes elsewhere |
   | PDF | `arxiv/Makefile` | yes | set `\embargofalse` (owner) |

   Proposed root targets: `install`, `test-fast`, `test`, `lint`, `links`, `quickstart`, `verify-submission`,
   `report-stats`, `report-numbers`, `report-figures`, `report-pdf`, `data-check` (verifies the SHA-256 manifest of
   `DATA.md`), `clean-local`.
7. **Data layout** (short; details in `DATA.md`): the three stores (`journal/`, `run_data/`,
   `research_artifact/evidence/`), what is tracked, sizes, the partial-clone recipe, the archive DOI. State once:
   frozen files are byte-identical to what ran, because receipts record their SHA-256. They therefore keep cluster
   user names, account names and absolute paths of the machines they ran on, and old folder names.
   `docs/release/MOVED.md` maps old paths to new ones.
8. **Toolkit and agents**: `bin/lab`, `lab/agentkit/README.md`, the skill, `AGENTS.md`.
9. **Related tools, citation, licence**: difo (`github.com/SebastianBoehler/difo`) with the install line that works;
   organizers' repository; `CITATION.cff` with the arXiv title, version `1.0.0`, today's release date,
   `preferred-citation` (arXiv ID when assigned) and the archive DOI; MIT, upstream MIT, Imbernoulli notice, CC BY 4.0
   for the report text if the owner wants it.

## 5. Identity strings

Files containing the cluster user `gfh527`, Slurm account `gehler`, `/mnt/lustre`, `/weka/`,
`/Users/sebastianboehler`, the Leonardo user `sboehler` or account `aifac_p02`: 5,686 tracked files.

| Area | Files | Treatment |
|---|---|---|
| Raw and campaign data under `.journal/.../fused2/data` | 4,099 | frozen, byte-identical |
| `run_data/`, `research_artifact/`, `.weco/`, `submissions/` | 715 | frozen |
| Frozen campaign sources in `lab/` (September–December) and root modules | 294 | frozen |
| December review workspaces in `.journal/` | 284 | frozen |
| `lab/tests` | 83 | mostly fixtures for frozen records; replace only in tests of maintained code |
| Engine scripts in `fused2/` (sbatch and chain scripts) | 22 | frozen (cluster tree identity) |
| Dated notes and logs (`docs/research` 151, `docs/log`, `docs/history`, `docs/explainer`, `STATUS.md`, the October report draft, the research log) | 161 | leave: they are records |
| Maintained code | 23: `lab/agentkit` (10: `project.json`, `cluster.py`, README, three `job.sbatch`, two `cluster.env`, two `submit.sh`), `lab/telemetry` (3), `lab/analysis` (2), `lab/r3_replay/plan.py`, `lab/submission_clean/compare.py`, `lab/transfer` (4, three of them logs or results), `concept_lab/refresh_exp092.py`, `tools/release/export.py` | replace, below |
| Maintained documents | `docs/operations/mlcloud.md`, claim ledger (2), `docs/release` (2) | ledger: repository-relative paths; operations guide: keep, it describes our clusters |

The strings are public and stay in history, so this is about portability, not privacy: a reader should be able to
point the toolkit at their own cluster. Proposal:

- Split `project.json`. Science stays (stages, case sets, BASE, noise, score horizons, deploy map). Cluster identity
  (`account`, `remote_root`, `engine_source_root`, `ssh_alias`, Leonardo user and account, caps) moves to
  `lab/agentkit/clusters.json`, read from `$LAB_CLUSTERS` when set, with a committed `clusters.example.json` holding
  placeholders. Our own `clusters.json` stays committed so agents keep working unchanged.
- `job.sbatch` and `cluster.env` carry the account, partition, log path and remote root as literals. `sbatch`
  command-line options override `#SBATCH` lines, so `submit.sh` can pass them from the config. These files are deployed and hash-bound
  (`galvani-source-identity.json`): change them only at a campaign boundary, together with a new identity reference.
- `lab/analysis/*`, `lab/telemetry/smoke*.py`, `lab/r3_replay/plan.py`, `lab/submission_clean/compare.py`,
  `concept_lab/refresh_exp092.py`: read `L2D_REMOTE_ROOT` and `L2D_SSH_ALIAS`, or reclassify the file as frozen in
  `INDEX.md` when it is a dated one-off (`final_round_plan_20261001.py`, `sunday_attempts.py`).
- Home paths: the 784 absolute links in `claim-ledger.md` become relative.

A pattern scan of all tracked text and gitleaks on the checkout (files up to 5 MB, 2.05 GB scanned) found no token or
key; the eight gitleaks hits are the words "key idea" and a JSON field named `key`.

## 6. Engineering quality

### 6.1 Tests on a clean clone

Fresh clone of `af703f4a1`, new venv from `requirements-lock.txt` (20 s with a warm uv cache), the `make test` command
with the cache plugin off: **2,508 passed, 301 skipped, 4 failed** in 15 min 33 s. The machine was running another
full suite at the time, so the README's "about 7 minutes" is neither confirmed nor refuted. The run leaves the tree
clean. Skip reasons were not broken down; the October 30 run attributed them to untracked `run_data/`.

| Failing test | Alone | Cause |
|---|---|---|
| `test_hx4.py::test_fresh4_disjoint` | fails | the set's seeds intersect the seeds found in committed data; it reads as a pre-draw guard that the later runs on fresh set 4 invalidated. Turn it into a check of the recorded draw, or retire it |
| `test_hx6_probes.py::test_round_open_check_close` | fails | probe history reports 0 exact matches where 1 is expected; cause not investigated |
| `test_hx3_campaign.py::test_plan_lines` | passes | fails only in the full run: a different module named `campaign` is already imported. Tests that put campaign folders on `sys.path` need unique module names or `importlib` loading by path |
| `test_zero_shot.py::test_zero_shot_defaults_bitwise_equal_s2ftx` | — | `differometor_fast` is not in the lock file and not installable (§6.3); should skip with that reason |

Not run: the five untracked `test_valley_*.py` files (another agent is editing them) and the 18 test files inside
`.journal/` (`fused2/test_*.py`, `fastsim*/`), which `make test` does not collect (the October 30 note says they need
the fast solver).

### 6.2 CI (`.github/workflows/ci.yml`; remove `.github` from `.gitignore` first)

- `lint` (1 min): `ruff check` and `ruff format --check` on `LINT_PATHS`, extended by `lab/agentkit`, `lab/atlas`,
  `lab/valley`, `lab/experiment*.py`, `docs/publications`, `technical_report/arxiv`.
- `test-fast` (target under 10 min, Ubuntu, Python 3.12, CPU): `actions/checkout` with `filter: blob:none` and a
  sparse checkout that leaves out `journal/` data; install from the lock file (it is a version freeze without platform
  markers; confirm it resolves on Linux, else add `requirements-ci.txt`); run `lab/tests/test_agentkit_*`,
  `test_experiment*`, `test_atlas*`, `test_valley_*`, `test_research_context.py`, `research_artifact/tests`, `tests`,
  `concept_lab/tests`. Extend `conftest.py` so a missing file under `journal/` skips like one under `run_data/`.
- `artifact` (1 min): submission SHA-256 and validator, `report-stats` against stored output, link check on living
  documents, no added file above 10 MB.
- Weekly or manual: full `make test` on a full checkout. No GPU job.

### 6.3 Dependencies

- `fast` extra and README install line: publish the solver under one name and pin it, or use a direct reference,
  `difo @ git+https://github.com/SebastianBoehler/difo@<tag>`. Maintained code imports `differometor_fast` in 9 study
  files, 12 campaign files and 27 engine scripts; say whether difo still provides that module name.
- Undeclared imports in maintained code: `playwright`, `pypdf`, `qrcode`, `python-pptx` (figures, poster, slides) →
  `figures` extra; `scikit-learn` (engine `lp1`); `pytheus`, `esQueranto` (transfer testbeds) → `transfer` extra or a
  note that they install from source.
- `pyproject.toml` installs only `learn2design`. Keep that, and say so. `uv.lock` is ignored by an upstream rule;
  either commit it or keep `requirements-lock.txt` as the single lock. Not both.
- The lock is macOS arm64 CPU. Add the GPU environment that produced the cluster results as
  `requirements-gpu-lock.txt` from a cluster `pip freeze` (the toolkit already hashes it for identity).

### 6.4 Licences

- `fastsim3/vendor/fastsim/` (23 files, with `SOURCES.sha256`) and `fastsim/` are our own earlier solver; add a
  `LICENSE` or one line in `journal/README.md` and in `THIRD_PARTY_NOTICES.md` saying so, so "vendor" does not read as
  third-party code without a licence.
- Still open from October 30: confirm whether `ParallelAdamSubmission` wrappers in `lab/` copy Imbernoulli code beyond
  the two builders already listed.
- Add to the notices: Google Fonts (Source Sans 3, OFL) if bundled; GraviTune data used by `tools/gravitune_*`; other
  teams' results in `competition_data/` and `fused2/data/official-round4/` (organizers' release, MIT).
- `CITATION.cff` and `pyproject.toml` say MIT; add `license-files` and an SPDX line.

### 6.5 Lint

`make lint` passes on its 74 files. Outside them ruff reports a few fixable findings in `lab/agentkit`, `lab/atlas`,
`lab/campaigns`, `lab/analysis`, `lab/transfer`, `technical_report/arxiv` and `docs/publications`; `lab/r2` needs
manual fixes. Extend `LINT_PATHS` to all maintained code, exclude frozen packages with `[tool.ruff] extend-exclude` so
`ruff check .` means something, and drop the `[tool.black]` and `[tool.mypy]` blocks, which no target uses.

### 6.6 Links

Broken relative links by place: `docs/research` 959 (mostly to ignored `run_data/` and `.journal/` paths), claim
ledger 784 (absolute home paths), `STATUS.md` 67, research guide 11 (three to ignored `.journal/day-review-20261010`,
six to the private `l2d-paper` repository). Add `make links` (the checker is 40 lines) and gate the living documents
on it: README, AGENTS, STATUS, `docs/agents`, `docs/publications`, `lab/**/README.md`, `lab/INDEX.md`, catalog README.
For dated notes, say in `docs/research/README.md` that links to local raw are kept as written.

### 6.7 Accuracy items

- Embargo: set `\embargofalse`, rebuild `main.pdf`, update the ledger's embargo field and the 32 files (film and story
  sources may keep the wording if marked historical).
- Align `technical_report/README.md`, `AGENTS.md` ("living paper"), `docs/log/README.md` and
  `research_artifact/catalog/README.md` with the current state.
- `lab/correlated_proposals/ssh` (wrapper around a local SSH socket) sits in a frozen package: leave it, and name it
  in `INDEX.md`.

## 7. Execution order

| Phase | Content | Effort | Pause all agents | Proof |
|---|---|---|---|---|
| 1. Truth pass | README per §4 (no moves assumed), `DATA.md`, `CITATION.cff`, `technical_report/README.md`, `lab/INDEX.md`, embargo flag, fix `fast` install line, remove the failing figure command, licence notes | 0.5 day | no | every README command run on a fresh clone; partial-clone recipe run against GitHub |
| 2. Hygiene | remove tracked junk and the bundle from the index, prune `.gitignore`, `make links`, relative links in the ledger, extend lint paths | 0.5 day | no | `make test`, `make lint`, `make links`; `git status` clean after a test run |
| 3. `STATUS.md` split | §3 | 2 h | yes, 15 min (the file changes several times a day) | entry-block diff empty; `make context`; link check |
| 4. `.journal` → `journal` | §2.2 | 0.5 day | yes, 30 min for the move, then agents rebase | blob-ID list equal; `make test` result equal to before; `bin/lab idea tree`, `bin/lab score` on one batch and `bin/lab run identity` unchanged; `shasum` of the 629 ZIP |
| 5. CI and reproduction targets | §6.2, §4.6 targets, `numbers.yaml` commands, `figures` extra | 1–1.5 days | no | CI green on `main`; `make report-stats` output equal to stored output |
| 6. Tag and archive | tag `v1.0.0`, GitHub release, Zenodo DOI for the tag and for the recorder archive; preprint cites the tag | 2 h plus upload time | no | tag URL opens; `make data-check` |
| 7. Portability | §5 config split, sbatch options from config | 1 day | at a campaign boundary only | `lab run identity` against a new reference; toolkit tests |
| 8. Optional | remove recorder arrays from the tree after the DOI exists (§2.4, step 3) | 2 h | yes, 15 min | `make data-recorder` restores byte-identical files |

Phases 1–3 make the front page correct and can finish before the preprint is posted. Phase 4 is safe before or after,
provided the preprint cites the tag of phase 6.

## 8. Decisions for the owner

1. Rename `.journal/` to `journal/` with the symlink (recommended), or keep the hidden folder and document it.
2. Recorder arrays: stop committing new ones (recommended), and whether to remove the existing 5.42 GB from the tree
   once archived.
3. The name and install route of the fast solver in this repository (`difo` or `differometor-fast`; PyPI or a git
   reference).
4. Set `\embargofalse` and remove the embargo wording now.
5. Remove `differometor-fast-pre-scrub.bundle`, the embargoed-draft tarball and, optionally, the seven MP4s (79 MB, to
   a GitHub release) from the tree.
6. Archive host and licence for the data (Zenodo, CC BY 4.0), and whether the report text is CC BY 4.0.
7. Whether the preprint links `main` or the tag.

## Owner decisions (2026-12-11)

1. `.journal/` → visible `journal/` by `git mv`, with a tracked `.journal` symlink; executed once the running
   claim sweeps and the VALLEY review have finished, with all agents paused.
2. Recorder arrays (`*.rec/*.npz`) stay committed; no Zenodo archive.
3. Fast solver: the owner publishes difo to PyPI; the README then installs it with `pip install difo`. Frozen
   campaign code keeps its legacy `differometor_fast` import.
4. The preprint links `main`; no tag or DOI.
5. Done already: `\embargofalse` in the arXiv draft; the emailed report retired from the tree (history at
   `3869c68e9`), its data module moved to `technical_report/competition_figures/`; the difo pre-scrub bundle
   removed from the tree.
