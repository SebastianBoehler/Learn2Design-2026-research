# Handoff: persona review and finalisation of the technical report (October 29, 2026)

Paste this path into a fresh thread together with the reviewer personas. The new thread should read this file, then
`AGENTS.md`, then the report, and run the persona reviews described in "Workflow".

## 1. What this is

- **Deliverable:** `technical_report/submission-20261104/report.tex` → `report.pdf` (Learn2Design 2026 technical report,
  single author Sebastian Böhler, team/Codabench `s_boehler`).
- **Due:** November 4, 2026 AoE. The author plans to proofread and **upload it themselves** soon (possibly tonight) and use
  the remaining time for a follow-up paper. Check whether the upload form allows replacing the report before the deadline.
- **Format (hard):** 11 pt, single column, 2.5 cm margins. Text + acknowledgements ≤ 4 pages, references may follow
  (currently 4 + 2). **No paragraph may be split by a page break or a figure.** Figures count toward the 4 pages.
- **Confidential:** SPRIND embargo. Publish nothing, no artifacts, no external uploads, no web tools that send report text.

## 2. Standing constraints (from the author; keep them)

- Push only to the `private` remote, never `origin`. Commit after each accepted change set.
- Codabench and the report upload are the author's actions only.
- No cluster actions unless the author asks for a specific campaign action (see `AGENTS.md`).
- Paper/follow-up material (ICML/CVPR) belongs in the separate private repo `l2d-paper`, not here.
- Every claim must trace to raw data, submitted code, official round data or a dated note. When a sentence changes a
  number or a claim, add a row to `technical_report/claim_audit.md`; when a citation changes, update
  `technical_report/citation_audit/README.md`.
- Subagent or persona output is not author approval. Only the author approves wording that changes a claim.

## 3. Current state (commit 9ba1afbb on `main`, pushed to `private`)

- The full claim audit (Oct 28) and citation audit (RAG over full texts) are done: `technical_report/claim_audit.md`,
  `technical_report/citation_audit/README.md`.
- Today's author-led pass went section by section through pages 1–4 (see Section 4). The physics paragraph was re-checked
  twice (own data trace + independent skeptical-physicist review) and rewritten.
- New result added today: the fast solver on the **final-round topologies** with the official seeds turns the official
  −0.418 into −0.549 (8/10 better; our solver's scores). Raw: `.journal/day-review-20261011/fused2/data/r4-dff-20261029/`.
- Key numbers: official final round −0.418, rank 13/110 (leaders −0.93/−0.91/−0.90); evaluation set = Round 3
  topologies, −0.419 → −0.581 with the fast solver (10/10); 20 fresh topologies −0.39 (A100).
- `make audit` has one known failure: `research_artifact/tests/test_report.py` still checks the old
  `technical_report/main.pdf`. Open question to the author: point it at `submission-20261104/report.pdf` and check that
  the acknowledgements end by page 4. Do not change it without the author's OK.
- Library ablation (lib0/lib50, 20 jobs on Ferranti) is still running; not needed for the report.

## 4. The author's feedback from this pass (use as the style guide)

The author has no physics background and reads as a careful, intelligent outsider. His recurring objections:

1. **No "model voice."** Sentences that read like an AI documenting or reassuring itself must go: disclaimers tacked on
   at the end ("which validates the implementation, not the shared model"), self-labels ("so the gap is method, not
   compute"), bracketed asides ("(Finesse agrees)"), meta-statements of rigor ("the October comparisons were fixed before
   their data"). State the fact plainly, or move the caveat to where it does work.
2. **First person plural, natural author voice.** "We", never "the author". The author would write it this way himself.
3. **Don't state the obvious or the redundant.** "Ten topologies new to all teams" is obvious for a hidden final round;
   say "held-out final round". Don't repeat the same qualifier in text and caption.
4. **Every set, round and number must be unambiguous.** Name which topologies (Round 3 = evaluation set; final round =
   held out; 20 fresh topologies). Remove numbers that serve no point (the public-round +0.179 was dropped).
5. **No unexplained jargon.** Replaced: "rungs" (→ the actual 20/30/40-step elimination), "demes" (→ two groups of
   eight), "sigmoid-logit coordinates" (removed: the challenge's default parameterisation, not a method choice),
   "breadth half", "stagnation". If a term is standard in its field but a GW physicist or general ML reader would trip,
   describe the operation instead.
6. **Tables need one rule.** Table 1 had rows with and without "vs"; now Δ = change − control, control = method of the
   time unless the row names one, split into adopted / not adopted.
7. **Accurate story of how the method arose.** The breadth-to-depth picture was the author's from the start; Codex kept
   refining the incumbent despite being told; switching to Claude (Opus 5.5, Fable 5.1) changed the course.
8. **Figures must be readable.** Labels must not sit on data (Fig. 2a mean label moved).
9. **Physics: no overclaim, literature-based.** Say what is established vs suggested; lead with the conservative
   comparison; give context a physicist expects (instability is common; aLIGO also needs control).
10. **Numbers in prose only when they carry a claim** (memory: report-prose-not-number-lists); report effect sizes and
   uncertainty, not pass/fail thresholds; drop values whose uncertainty swamps them (the 0.018 margin cost).
11. **Keep:** "Beyond the competition" at its current length; the accessibility theme (fast low-compute solver, open repo,
   history, interactive paper, explainer videos lower the entry barrier); the synthetic market example (framed as method
   validation with a planted optimum, no trading claim); acknowledgements wording (the author's own).

## 5. Open candidates for the reviewers (not yet decided)

- Abstract and Sec. 1 have not had the full plain-voice pass at sentence level since today's edits; check consistency
  with the revised Sec. 4–5 (e.g. abstract still says "found missing vacuum noise in the simulator" — fine — and should
  not imply the designs are buildable).
- Sec. 4 "The solution space" and "Reproducibility and access": check for model voice and redundancy.
- Fig. 1 schematic labels and Fig. 3/4 captions: telegraphic phrasing.
- Contributions list (i)–(vi): are they distinct and each backed by a section?
- The stability note `docs/research/2026-10-21-stability.md` still has empty Results/Validation placeholders; the report's
  stability sentence traces to raw `validation.json` and the jsonl rows. Filling the note is optional, not for the report.
- References: consistency of author lists ("et al." vs full), software entries, capitalisation.

## 6. Workflow for the new thread

1. Read this file, `AGENTS.md`, `STATUS.md` (top), `technical_report/submission-20261104/report.tex`, the PDF, the two
   audit files. Do not reload the whole research history.
2. **Run each persona as its own subagent, in parallel, read-only.** Give each the same brief:
   - the persona text (from the author), this file's Sections 1, 2 and 4, the report path and PDF path;
   - the evidence map (Section 7) so it can verify numbers itself;
   - "edit no files; return a ranked list of findings, each with: location (section/line), quote, problem, why it matters
     to you as this reader, proposed replacement text, and whether it changes a claim (yes/no + source)";
   - "the page is full: every replacement must be the same length or shorter unless you name what to cut";
   - "flag model voice, ambiguity, jargon, overclaims and unsupported numbers first; style preferences last".
   Do not hand reviewers your own conclusions; let them read the report cold.
3. **Consolidate** in the main thread: merge duplicates, verify every claim-changing finding against the source before
   accepting it (reviewers can be wrong with confidence), and drop findings that contradict Section 4.
4. **Present to the author** a short table: finding, which personas raised it, proposed fix, claim change yes/no. Ask
   before applying claim changes; wording-only fixes in line with Section 4 may be applied directly if the author says so.
5. **Apply, then verify** (Section 8) after each batch; commit with a descriptive message; push to `private`.
6. Send the final PDF to the author (SendUserFile) and summarise what changed. The author uploads.

## 7. Evidence map (where each part of the report comes from)

- Official results: `.journal/day-review-20261011/fused2/data/official-round4/` (runs, checkpoints, leaderboard, seeds).
- Final-round fast-solver replay: `.journal/day-review-20261011/fused2/data/r4-dff-20261029/`.
- Submitted method: `submissions/final-629/submission.py` (constants: `AUDITION_RUNGS`, `COMMIT_CHECKS`, `DEME_*`, …).
- Table 1 sources: `.journal/day-review-20261011/fable-log.md` (Oct 13–16), `STATUS.md` (Oct 9–16).
- Fast solver: `differometor-fast` core f6c48a2, `dff-20261026` runs, `r3_s2ft_reference.json`.
- Bands, GraviTune, donors: `fused2/data/results/galvani-20261021.jsonl`, GraviTune re-score notes in fable-log.
- Physics: `docs/research/2026-10-20-mechanism-analysis.md`, `2026-10-21-realistic-noise.md`, stability raw
  `fused2/data/stability-20261021/` (`validation.json`, `control_cost.jsonl`), tolerances `fused2/data/sens194.jsonl`.
- Other problems: `docs/research/2026-10-21-f2-market-result.md`, `2026-10-21-o2-photonics-result.md`,
  `2026-10-27-o6-qaoa-result.md`, esQueranto/PyTheus notes in `docs/research/`.
- GPU-hours: `fused2/data/accounting-20261028/gpu_hours.json`.
- Figures: `technical_report/submission-20261104/figures.py` (regenerate a figure with
  `.venv/bin/python -c "import figures; figures.fig_challenge()"` from that directory).

## 8. Verify after every change

From `technical_report/submission-20261104/`:

```bash
latexmk -pdf -interaction=nonstopmode -quiet report.tex
```

Then check: `pdfinfo report.pdf` shows 6 pages; `pdftotext -f 4 -l 4 report.pdf -` contains "Acknowledgements"; the last
text line of pages 1–3 ends a paragraph (render with `pdftoppm -f N -l N -r 80 -png` and look); no "undefined" in
`report.log`. If a page overflows, trim words in the same section rather than shrinking figures; a `\pagebreak` before
"Simulator issues" currently keeps that paragraph whole.
