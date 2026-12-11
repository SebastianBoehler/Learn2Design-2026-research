# Current-facing claim sweep · 2026-12-11

Second pass after the [accuracy sweep](accuracy-sweep-20261211.md), over current-facing text outside
`docs/research/`, `docs/history/`, `docs/log/` and `docs/release/`. It applies the corrections in the
[claim ledger](claim-ledger.md) and the [critique](critique.md), with `technical_report/arxiv/main.tex` as the
reference wording. 61 changes across 26 files. Raw receipts were the authority where a ledger row cites them.

Commit `9348fc44d` (same day, coordinating thread) retired `technical_report/submission-20261104/` from the tree.
This sweep updates the links that still pointed there. The emailed report and its errata remain in git history at
`3869c68e9`.

## Changes

| File and line | Before → after | Evidence |
|---|---|---|
| [`README.md:9`](../../../README.md#L9) | "committing to the two best distinct lineages" → at fixed checks, up to two of the best | Ledger B4, `submissions/final-629/submission.py`, arXiv §3 |
| [`STATUS.md:11`](../../../STATUS.md#L11) | reskeep256 "between fourth and fifth" unscoped → names fast solver and our A100/H100 clusters; not a placement | Ledger F1, F2 |
| [`docs/talk-20261211/README.md:9`](../../talk-20261211/README.md#L9) | Same interval without solver/hardware scope → slide's fifth-place phrasing is a cross-solver, cross-hardware comparison | Ledger F1, F2 |
| [`docs/agents/research-approach.md:507`](../../agents/research-approach.md#L507) | PZ1 "the lock carries all of the library's advantage" → at 1,500 steps the advantage did not survive losing its tunings | PZ1 note; KL1 and PF1 on the same page show a joint and a population share |
| [`docs/agents/research-approach.md:514`](../../agents/research-approach.md#L514) | "only a model of whole designs … can supply it" → the per-coordinate table we tested did not supply it | KL1 note (one tested table) |
| [`docs/publications/preprint-202612/plan.md:14`](plan.md#L14) | Report "preserved as submitted" in tree → in git history at `3869c68e9`, retired from tree | Commit `9348fc44d` |
| [`docs/publications/preprint-202612/plan.md:57`](plan.md#L57) | First place "−0.07 at 15 min" unscoped → −0.07 on VALLEY's 50-topology curve, −0.04 on official ten-case checkpoints | `related/valley-2612.12932v1.tex:248`; `official-round4/checkpoint_summary.csv` (seament 15 min −0.041572) |
| [`docs/explainer/story/index.html:23`](../../explainer/story/index.html#L23) | "CONFIDENTIAL · SPRIND EMBARGO" → "OCTOBER 2026 SNAPSHOT" | Embargo lifted Dec 11 (owner) |
| [`docs/explainer/story/index.html:205`](../../explainer/story/index.html#L205) | Gap opened early "not through speed" → clause removed | Ledger C3/C4: faster solver closes about a quarter of the gap for S2fT |
| [`docs/explainer/story/index.html:213`](../../explainer/story/index.html#L213) | Source path in retired folder → `competition_figures/r3_s2ft_reference.json` | Commit `9348fc44d` |
| [`docs/explainer/story/index.html:230`](../../explainer/story/index.html#L230) | "every deep design … 800 of them on 237 layouts, each with four rotations"; missing key → donor median → 278 designs, 800 entries with rotations; positional key; median, then bound midpoint | Ledger B1, B2; arXiv §3 |
| [`docs/explainer/story/index.html:290`](../../explainer/story/index.html#L290) | "Across everything we tried … optimizer changes at noise level" → before the deadline; the optimizer changes we tested | Post-deadline coarse-first and VALLEY results (arXiv §5, §7) |
| [`docs/explainer/story/index.html:300`](../../explainer/story/index.html#L300) | "PRELIMINARY · EMBARGOED"; official score "not yet available" → −0.418, rank 13 of 110 | Ledger A1 |
| [`docs/explainer/story/index.html:304`](../../explainer/story/index.html#L304) | Throughput timeless; "agreeing to about 10⁻¹⁰ in loss" → October 17 H100 benchmark; about 3×10⁻⁹ relative to a refined reference on the CPU parity panel | Ledger C2 (fast vs refined 3.08e-9) |
| [`docs/explainer/story/index.html:305`](../../explainer/story/index.html#L305) | −0.419 → −0.497 (Δ −0.079), 60 % numerics split, fused −0.054 → retained rerun −0.419 → −0.581 with about 13×; plotted Oct 17 bars labeled indicative | Ledger C1 (unverifiable, files not retained), C5 |
| [`docs/explainer/story/index.html:307`](../../explainer/story/index.html#L307) | Tag "measured · report Fig. 3a" → "measured · October 17 run, files not retained" | `story.json` solver means −0.419/−0.497/−0.551 differ from the report figure's −0.581 |
| [`docs/explainer/story/index.html:315`](../../explainer/story/index.html#L315) | "All 113 of 140 designs … unstable, including GraviTune's and our no-donor controls" → every one of the 133 analysed designs has unstable modes; check also flags aLIGO | Ledger G7; arXiv §7 |
| [`docs/explainer/story/index.html:323`](../../explainer/story/index.html#L323) | "Everything else, including every clever optimizer we tried, was small" → up to the end of October, other changes to our Adam-based search | First place's quasi-Newton result ([VALLEY](https://arxiv.org/abs/2612.12932)); ledger C3 scope |
| [`docs/explainer/story/index.html:324`](../../explainer/story/index.html#L324) | Link to retired `report.pdf` → `technical_report/arxiv/main.tex` | Commit `9348fc44d` |
| [`docs/explainer/story/index.html:328`](../../explainer/story/index.html#L328) | "commit at 33 %" → "commit from 33 %" | Ledger B4 |
| [`docs/explainer/story/index.html:335`](../../explainer/story/index.html#L335) | "Confidential until … embargo" → written from the Oct 29 report; current account is the arXiv draft | Embargo lift |
| [`docs/explainer/story/README.md:3`](../../explainer/story/README.md#L3) | CONFIDENTIAL banner → dated provenance, lift, unretained solver bars | As above |
| [`docs/explainer/story/cut_clips.sh:4`](../../explainer/story/cut_clips.sh#L4) | "Keep the page private" comment → dated, lifted | Embargo lift |
| [`docs/explainer/interactive-paper/README.md:3`](../../explainer/interactive-paper/README.md#L3) | Companion to the old draft, undated → October build, Round 3 evidence, early gaps are bounds, superseded | Ledger A4 |
| [`technical_report/README.md:3`](../../../technical_report/README.md#L3) | "Living LaTeX draft for the confidential … submission report" → points to arXiv draft, emailed report in history, audits, competition_figures; `main.tex` marked superseded | Commit `9348fc44d`; `main.tex` date line |
| [`technical_report/README.md:37`](../../../technical_report/README.md#L37) | "Current draft" → "That draft started from" | Same |
| [`technical_report/main.tex:16`](../../../technical_report/main.tex#L16) and [`:22`](../../../technical_report/main.tex#L22) | Working draft with "Current submission N366" and running campaigns → dated superseded header naming 629 (−0.418, 13 of 110) and the arXiv draft | Ledger A1 |
| [`technical_report/sections/attribution.tex:14`](../../../technical_report/sections/attribution.tex#L14) | Audition "prior-weighted admission"; commit "on the two best lineages" → fixed cuts, prior-ranked admission; at fixed checks, up to two | Ledger B2, B4 |
| [`technical_report/claim_audit.md:3`](../../../technical_report/claim_audit.md#L3), [`citation_audit/README.md:3`](../../../technical_report/citation_audit/README.md#L3) | Paths in retired folder → note git-history location | Commit `9348fc44d` |
| [`technical_report/competition_figures/figures.py:4`](../../../technical_report/competition_figures/figures.py#L4) | Docstring run path in retired folder → current path (docstring only) | Same |
| [`technical_report/arxiv/RELEASE.md:3`](../../../technical_report/arxiv/RELEASE.md#L3) | "Prepared before the embargo lifts … nothing uploaded" checklist → Dec 11 state: lifted, `\embargofalse` and `\newestfalse` set, repository public in place as `origin`, export/rename steps superseded, difo public, no arXiv upload | `main.tex:22-23`, `git remote -v`, AGENTS.md |
| [`technical_report/arxiv/RELEASE.md:12`](../../../technical_report/arxiv/RELEASE.md#L12), [`:20`](../../../technical_report/arxiv/RELEASE.md#L20), [`:24`](../../../technical_report/arxiv/RELEASE.md#L24), [`:33`](../../../technical_report/arxiv/RELEASE.md#L33) | Open boxes for done items; step 3 current → ticked; step 3 marked superseded; solver release done as difo | Same |
| [`research_artifact/PAPER.md:3`](../../../research_artifact/PAPER.md#L3), [`:14`](../../../research_artifact/PAPER.md#L14) | `status: active`, "EXP-082 is running" → `historical`; dated note naming 629 and the arXiv draft | Ledger A1 |
| [`research_artifact/logic/next_research_steps.md:1`](../../../research_artifact/logic/next_research_steps.md#L1) | "Current research direction" with active deadline and ceiling → September 2026, historical note | STATUS.md readout |
| [`research_artifact/logic/constraints.md:3`](../../../research_artifact/logic/constraints.md#L3) | "frozen submission 42" rule unqualified → dated note; final is 629; authority in AGENTS.md | `submissions/current/manifest.json` |
| [`research_artifact/explainer_video/README.md:86`](../../../research_artifact/explainer_video/README.md#L86), [`:90`](../../../research_artifact/explainer_video/README.md#L90), [`:104`](../../../research_artifact/explainer_video/README.md#L104), [`:106`](../../../research_artifact/explainer_video/README.md#L106), [`:126`](../../../research_artifact/explainer_video/README.md#L126), [`:129`](../../../research_artifact/explainer_video/README.md#L129), [`:146`](../../../research_artifact/explainer_video/README.md#L146) | "confidential", "may not be posted while … embargo" (7 places) → lifted Dec 11; pointer to script corrections | Embargo lift |
| [`research_artifact/explainer_video/APPROACH_OUTLINE.md:3`](../../../research_artifact/explainer_video/APPROACH_OUTLINE.md#L3) | CONFIDENTIAL banner → dated; correction box for beats 6, 7, 9 of the rendered film | Ledger A3, B1, B4; arXiv abstract |
| [`research_artifact/explainer_video/APPROACH_OUTLINE.md:45`](../../../research_artifact/explainer_video/APPROACH_OUTLINE.md#L45) | "embargo flag" → "post-competition" | Embargo lift |
| [`research_artifact/explainer_video/out/arcade-trailer-sources.md:3`](../../../research_artifact/explainer_video/out/arcade-trailer-sources.md#L3) | Do-not-post banner → dated, lifted | Embargo lift |
| [`…/arcade-trailer-sources.md:12`](../../../research_artifact/explainer_video/out/arcade-trailer-sources.md#L12) | Report path → git-history location | Commit `9348fc44d` |
| [`…/arcade-trailer-sources.md:18`](../../../research_artifact/explainer_video/out/arcade-trailer-sources.md#L18) | "800 designs, 237 topologies" → 800 entries: 278 designs and their rotations | Ledger B1 |
| [`…/arcade-trailer-sources.md:23`](../../../research_artifact/explainer_video/out/arcade-trailer-sources.md#L23)–25 | Beat 5 "−0.419 → −0.497" listed as measured → "measured, not retained", with the retained −0.581 rerun; embargo flags → post-competition | Ledger C1, C5 |
| [`research_artifact/explainer_video/out/ruggedness-sources.md:1`](../../../research_artifact/explainer_video/out/ruggedness-sources.md#L1), [`ruggedness-dial.html:4`](../../../research_artifact/explainer_video/out/ruggedness-dial.html#L4), [`:29`](../../../research_artifact/explainer_video/out/ruggedness-dial.html#L29) | "CONFIDENTIAL / under the embargo" → dated, lifted | Embargo lift |
| [`lab/INDEX.md:10`](../../../lab/INDEX.md#L10) | Solver "in `fused2/` and `fastsim3/`" (ambiguous path) → full `.journal/…/fastsim3/` path; public release is difo | `git ls-files .journal/day-review-20261011/fastsim3` |
| [`lab/hx6/README.md:46`](../../../lab/hx6/README.md#L46) | "push to `private`" (remote no longer exists) → `origin`, when authorized | `git remote -v`, AGENTS.md |

## Verified without change

- `technical_report/arxiv/main.tex` carries every listed correction: −0.418 rank 13 of 110; ≈24× logged evaluations
  and a quarter of the 0.516 gap scoped to the Adam-based method; independent 10-point grid; 2nd/3rd deep within
  15 min with first place overtaking after about two hours, citing VALLEY; transfer "near" locks as a prior; the
  power limit "under Adam polishing"; the November 28 panel as a fixed reference; positional transfer with median then
  bound midpoint; fixed audition cuts; up to two chains at fixed commit checks; `\embargofalse`.
  `check_numbers.py` exits 0.
- README, AGENTS, STATUS readout, `docs/publications/README.md`, `numbers.yaml`, `.claude/skills/l2d-research/`,
  `lab/agentkit/README.md` and `research_artifact/catalog/README.md` agree with the first sweep's corrections.
- `docs/poster/learn2design-poster-draft.tex` already states upper bounds, 13th of 110 and up to two lineages.
- `docs/FAQ.md`, `docs/dfbench*`, `docs/evaluation-environment.md`, `docs/submission.md`, `docs/scoring.md`,
  `docs/sensitivity_loss_explorer.html` and `upstream/` are organizer material and were left unchanged.

## Problems not fixed

**Frozen campaign sources (`lab/INDEX.md`: source hashes recorded in run receipts).**
- `lab/hx1/task.py:32-34` (HX1 agent brief, also read by `lab/hx3`): "22x more evaluations … closed only about a
  quarter of the gap", "the gap opens in the first hour", "−0.82 (our deepest)". Correct values are ≈24× logged
  evaluations, the first-hour gap holds for 2nd/3rd place only, and −0.82 is the November 28 panel's deepest.
- `research_artifact/explainer_video/studio/*.py` hold the films' voice lines and `EMBARGOED` cut sets. Editing them
  changes the next render. The corrections are listed in `APPROACH_OUTLINE.md`.
- `docs/explainer/story/build_data.py:77` reads `fig.FAST_S2FT` and `fig.FAST_S2FTX`, which
  `technical_report/competition_figures/figures.py` no longer defines. The script cannot rebuild `story.json`,
  and the committed solver bars are the unretained October 17 cohort. Fixing it changes code behaviour.

**Presented artifacts.** The rendered films (arcade trailer, approach explainer) say "commit at 33 %", "commit to
the two best lineages", "every deep design … 800 on 237 layouts", "where you start matters more than how you walk"
and −0.419 → −0.497. The talk PDF and slides still use fifth place for reskeep256 and strong early-gap wording.
The printed poster keeps the withdrawn split caption. Each README now records the correction.

**Upstream and organizer material.** No claim problems found. These files remain unchanged.

**Dated records left as written.** `STATUS.md` dated entries (for example December 5 12:30 "i.e. 5th place";
October 30 22× inputs), `docs/report/2026-10-21-technical-report-outline.md:81` ("private repository, public release
planned") and `technical_report/draft-20261021/`. Each carries its date. Current state is in the STATUS readout.

**Needs the owner.**
- `CITATION.cff` still uses the October draft's title, "Stateful Search and Feasible Archives for Learn2Design 2026", and
  `date-released: 2026-10-16`. `RELEASE.md` reserves this change for the owner.
- `tools/release/export.py:3` describes a private full-record repository and a fresh-history export. The repository was
  released in place. Whether a private copy still exists is not visible from this checkout.
- `technical_report/main.pdf` is a tracked compiled checkpoint. It predates the new superseded header and was not
  rebuilt.
- `technical_report/sections/` (included by the old `main.tex`) contains early-October status sentences, for example
  running campaigns and N366 as current. They are covered by the header and were not rewritten one by one.
- The claim ledger header still says the written lift is unverified and `main.tex` sets `embargotrue`. Both are stale
  after the owner's confirmation and commit `3869c68e9`. The ledger is an audit record, so it was not edited here.

## Verification

- `.venv/bin/python docs/publications/check_numbers.py technical_report/arxiv/main.tex`: exit 0.
- `pytest research_artifact/tests lab/tests/test_doctor.py lab/tests/test_o6_qaoa.py`: 50 passed.
  `pytest lab/tests/test_hx6_transcript.py test_interactive_paper.py test_release_export.py test_research_context.py
  test_doctor.py`: 17 passed.
- `research_artifact/tools/validate_artifact.py`: valid (24 claims, 30 experiments). `python -m lab.doctor`: valid.
- `git diff --check` clean. No code behaviour changed: the only `.py`/`.sh` edits are a docstring and a comment.
- `research_artifact/PAPER.md`'s September hash in `docs/research/2026-09-07-six-perspectives/evidence-summary.json`
  now identifies the pre-note version, which git history keeps. No test or audit reads that record.
