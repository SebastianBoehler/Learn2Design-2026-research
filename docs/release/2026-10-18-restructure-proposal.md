# Repository restructure and public-release proposal (2026-10-18)

Status: approved 2026-10-18 (minimal-churn layout; public release later as a fresh-history repo;
MIT; dataset linked, not re-hosted). Executed on branch restructure/public-layout; see MOVED.md.

## 1. Inventory

The repo is a fork of `artificial-scientist-lab/Learn2Design-2026`: 423 commits, 303 ours,
~120 by organizers (shared root history). 4,718 tracked files; packed history 189 MB.

| Path | Tracked | On disk | What it is |
|---|---|---|---|
| `lab/` | 1,498 files, 15 MB | 37 MB | Our research code: ~75 campaign/method packages, `analysis/`, `doctor`, 311 test files |
| `research_artifact/` | 314 files, 102 MB | 3.7 GB | Catalog (`experiments.json`, `current_campaigns.json`), evidence (87 MB incl. 14 MB `raw_snapshot.zip`), tools/tests/src, explainer video (3.6 GB mostly ignored render cache/audio) |
| `technical_report/` | 83 files, 14 MB | 17 MB | Living paper `main.tex` + sections (incl. `attribution.tex`), figures, built PDFs |
| `submissions/` | 19 files | 84 KB | Current manifest, history manifests 449…598, candidate manifests. **Manifests only** |
| `run_data/` | 984 files, 15 MB (force-added) | **136 GB, gitignored** | Raw receipts. Final ZIPs, `receipt-629.json`, portal screenshots and submitted `submission.py` are **untracked** |
| `docs/` | 645 files, 35 MB | 34 MB | `research/` (510: dated notes, reviews, handoffs), `concept-lab/`, `interactive-paper/`, `search-explorer/`, `superpowers/` (agent plans), `operations/`, `agents/`, contracts `submission.md`/`scoring.md`, organizer `dfbench/` |
| `.journal/` | 0 (gitignored) | 13 GB | `day-review-20261011/` (126 MB): `fable-log.md` (1,174 lines, authoritative log since Oct 11), `fused2/` (active S2fTX tools), `fastsim3/`, `cleanroom/SPEC.md`, debates, builders. `day-review-20261010/individual-dispatch` is 13 GB of raw |
| `.weco/` | 44 files | 90 MB | Protected Weco campaign records |
| `.learnings/` | 0 (ignored) | 20 KB | Short lesson notes |
| `archive/` | 13 | 428 KB | Context snapshots from Sep 22 and Sep 27 |
| `output/pdf/` | 5 | 1.1 MB | Overview and final-pick reports |
| `concept_lab/` | 24 | 0.5 MB | Builds the concept-lab and explainer data |
| `learn2design/`, `tools/validate_submission.py`, `tests/`, `media/`, `dataset/` (75 MB `dataset.h5`, 14 MB dashboard), `competition_data/` (18 MB, all participants' rounds 1–3), `Learn2Design_details.pdf`, `*.jpg`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `LICENSE` | ~1,090 | ~110 MB | **Organizer upstream** (MIT © 2026 Artificial Scientist Lab). README.md is upstream plus 26 of our lines |
| Local only (ignored) | — | — | `.venv`, `htmlcov`, `.coverage`, `data/`, `tmp/`, `.scratch`, `.worktrees` (984 MB), `.claude/` (untracked, not ignored) |

Path coupling (files referencing the path): `learn2design/` 646, `run_data/` 797,
`research_artifact/` 113, `archive/` 63, `technical_report/` 41. The catalog and evidence
record source paths and hashes, so renaming `lab/`, `learn2design/`, `run_data/` or
`research_artifact/` would rewrite frozen records or break them.

## 2. Public-release audit

**Secrets.** No token patterns (GitHub, HF, OpenAI, AWS, RunPod, Slack, W&B values, private
keys) in tracked files or anywhere in history. The only `WANDB_API_KEY` hits read it from the
pod environment (`.weco/.../run_campaign.sh`). `.journal/` scan is also clean.

**Identity and infrastructure strings (not secrets, but personal or institutional):**
- `gfh527` (Galvani/Ferranti user) in 1,102 tracked files, `/mnt/lustre` in 674, `/weka/gehler/gfh527`
  in 1; group/account `gehler`. Mostly in `run_data/` (628), `lab/` (305), `docs/` (88).
- `/Users/sebastianboehler` in 56 tracked files (`docs`, `lab`, `research_artifact`, `.weco`).
- Codabench account `s_boehler` in 76 files (30 are organizers' public leaderboards; public anyway).
- `docs/research/2026-10-14-handoff.md` names the RunPod "sunderlabs" account and a balance.
- RunPod pod IDs/names in 75 files (stale, low risk).
- Emails: only GitHub noreply addresses in history, plus organizer contributors' emails in
  commit metadata of the upstream history (already public upstream).
- These strings are throughout history. Scrubbing the tree is not enough if history is published.

**Third-party code and data.**
- Upstream scaffold, dataset, competition data, docs/dfbench, media: MIT © 2026 Artificial Scientist
  Lab (root `LICENSE`). Redistribution is permitted with the notice; no separate data licence found in
  `dataset/README.md` or `competition_data/README.md`. Still better to **link** than re-host the 75 MB
  `dataset.h5` and the other teams' results; code reads both from the upstream layout (33 Python files).
- Imbernoulli `parallel_adam_submission.py` (MIT, fork of the organizers' repo): modified copies
  live in `lab/reset_age/`, `lab/round3_package/` and pre-557 packages; credited in
  `technical_report/sections/attribution.tex`. **MIT requires the notice to travel with copies of
  substantial portions**, so a public repo containing those files needs a `THIRD_PARTY_NOTICES.md`
  (the text exists at `.journal/day-review-20261011/attribution/THIRD_PARTY_NOTICES.txt`). Code
  stays unchanged; the notice goes at repo root. Clean-room packages (557 onward) need none.
- differometor, dfbench: MIT, used as dependencies; not vendored here.
- The fast simulator lives in its own repo (`differometor-fast`, local only); link, don't vendor.

**Large binaries.** Tracked: `dataset.h5` 75 MB, dashboard HTML 14 MB, `raw_snapshot.zip` 14 MB,
several 6–8 MB `curve.json`, 6 MB Plotly HTML in report figures, explainer PNG frames 2 MB each.
GitHub's 100 MB hard limit is not hit; a fresh public history would be ~150 MB without the dataset.

**Organizer-owned files not ours to present as ours:** `Learn2Design_details.pdf`,
`learn2design2026_with_neurips.jpg`, `media/*leaderboard*.png`, `competition_data/`, `dataset/`,
`docs/dfbench/`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`. Legally redistributable (MIT), but
the public README should say clearly which parts are upstream.

**Gaps in what is tracked.** The final Codabench 629 ZIP, its `submission.py`, `requirements.txt`,
endpoint library, receipts and portal screenshots exist only in ignored `run_data/` (~7 MB per
package). A public release must contain them; today a clone cannot reproduce the submitted artifact.

**`.journal/`.** `fable-log.md` is the single chronological record of predeclared rules, launches
and results since Oct 11; `cleanroom/SPEC.md` is the evidence for the clean-room claim; `fused2/`
and `fastsim3/` are the active post-competition method code. All are untracked, so they are not
backed up by git. Contains 3 path/user lines in the log, ~91 code/doc files with cluster paths.

## 3. Proposed layout (minimal churn)

Keep the names that frozen records point at (`lab/`, `learn2design/`, `research_artifact/`,
`run_data/`, `submissions/`, `.weco/`). Gather everything else into a few clear areas.

```
README.md              new public README (ours); upstream README kept as upstream/README.md
LICENSE                MIT, ours (see §4); THIRD_PARTY_NOTICES.md for ASL + Imbernoulli
CITATION.cff           report + repo citation
AGENTS.md  STATUS.md  Makefile  pyproject.toml
lab/                   research code and campaign packages (unchanged)
  fused2/, fastsim3/   promoted from .journal after the campaigns close (see below)
submissions/           manifests + final/ (629 ZIP, source, library, receipts) and checkpoints/
research_artifact/     catalog, evidence, tools, tests (unchanged)
technical_report/      living paper (unchanged name: 41 inbound links, not worth breaking)
docs/
  competition/         submission.md, scoring.md, evaluation-environment.md (ours)
  research/            dated notes, reviews, handoffs (+ docs/handoffs moved in)
  log/                 research log: fable-log snapshot(s), cleanroom SPEC, eurohpc notes
  explainer/           interactive-paper/, concept-lab/, search-explorer/ (+ concept_lab code stays)
  operations/, agents/
  history/             archive/ (context snapshots), output/pdf reports, superpowers/ plans, PAPER.md stays
upstream/              organizer files: dfbench docs, details PDF, poster jpg, media/, CODE_OF_CONDUCT,
                       CONTRIBUTING, tools/validate_submission.py + its test
learn2design/ dataset/ competition_data/   stay at root: installed package and data paths used by code
```

Moves in Step 2 (all `git mv`, links fixed with a checked script, `make audit` before/after):
1. Promote the final artifacts by **copying** (raw stays put): 629 package + receipts →
   `submissions/final-629/`; 598, 557 packages → `submissions/checkpoints/`. Update manifest paths
   only by adding the new tracked paths alongside the original raw paths.
2. `archive/`, `output/pdf/`, `docs/superpowers/`, `docs/handoffs/` → `docs/history/…`.
3. `docs/interactive-paper/`, `docs/concept-lab/`, `docs/search-explorer/` → `docs/explainer/`.
4. Contracts → `docs/competition/`; upstream-only files → `upstream/`.
5. `.journal/`: while campaigns are active, **no move**. Track a dated snapshot copy of
   `fable-log.md` and `cleanroom/SPEC.md` under `docs/log/`. After the campaigns close, copy
   `fused2/` and `fastsim3/` into `lab/`, track them, and leave a symlink at the old path.
6. Add `.claude/` to `.gitignore`.

Out of Step 2: renaming `lab`/`research_artifact`, touching raw, `.weco/`, cluster jobs, Codabench.

## 4. Licence and README

- **Licence:** MIT for our code and docs (matches upstream, differometor, dfbench, Imbernoulli;
  zero friction for reuse). Copyright line "2026 Sebastian Boehler" (or Sunderlabs: your call),
  keep the ASL notice in `THIRD_PARTY_NOTICES.md` for the inherited scaffold and data.
  Optional: CC BY 4.0 for the report/figures/log text if you want attribution on prose.
- **README outline:** one-paragraph result (final 629, rank 2, method in one sentence);
  what is here (table of the areas above); reproduce the submitted package (exact ZIP + hash +
  validator command); run a campaign (lab entry points, fast simulator link); evidence and how
  to read it (catalog README, research approach); report and explainer; what is upstream;
  attribution; citation; licence.

## 5. Public release: decisions for you

1. **History.** Publishing this repo with history exposes `gfh527`, local paths and account names
   in ~1,100 historic files and carries 189 MB of packs. Recommended: keep the private repo as the
   complete record; publish a **new repo with a single fresh commit** from the restructured,
   scrubbed tree (link the private history in the report as "available on request" if useful).
   Alternative: `git filter-repo` path rewriting (complex, rewrites all hashes the evidence quotes).
2. **Scrubbing in the public tree:** replace `gfh527`/`/mnt/lustre/...`/`/weka/...`/`/Users/...`
   with placeholders (`$CLUSTER_USER`, `$CLUSTER_ROOT`, `$REPO`) in docs and scripts; leave raw
   receipts in `run_data/` out of the public tree or ship them as an archive with a note.
   Note: scrubbing changes source hashes recorded in the catalog, so do it only in the public export.
3. **Dataset and other teams' data:** link to upstream instead of re-hosting (recommended).
4. **Copyright holder** for the LICENSE line.

## 6. As executed (deviations from §3)

- `docs/submission.md`, `docs/scoring.md` and the validator stay in place: they are upstream files
  that `lab/research_context.py`, tests and frozen snapshots reference. No `docs/competition/`.
- `output/pdf/` stays: submission manifests and `STATUS.md` cite it.
- `research_artifact/explainer_video/` stays: its 3.6 GB ignored render cache lives beside it.
- Root `LICENSE` is ours (MIT, Sebastian Böhler); the organizers' licence moved to `upstream/LICENSE`.
- `fused2/` and `fastsim3/` remain in `.journal/` until the campaigns close.
