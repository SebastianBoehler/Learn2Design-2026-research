# Persona review of the technical report (October 29, 2026)

Nine read-only reviewers (Klimesch, Krenn, Hennig, Wright, Green, Miao, Dax, Yu, Lu) read
`submission-20261104/report.tex` at commit 085cc54b cold, with handoff Sections 1, 2, 4 and 7. This note merges
their findings. "Checked" means the lead thread re-read the source named; "reviewer" means only the reviewer
checked it. Nothing has been applied. Claim changes need the author's approval.

## How it lands

Every reviewer called the report careful and traceable: paired tests, retained failures, a bounded negative section,
the held-out library check, and the Finesse cross-check. Their shared criticism is that it **undersells the physics**
and **dresses the simple core in fallback machinery**. In a few places it also says more than the data show.

- **Creative prize (Krenn, Klimesch, Miao, Green).** The finding is that the deep designs share one layout, beat the
  passive (Mizuno) bound through laser-pumped radiation-pressure gain, ignore injected squeezing, and that the layout
  transfers between topologies and bands while the values re-tune. Right now this sits only in the last paragraph of
  p. 4. The "skeleton" that Sec. 4 points to is never described, and the title, abstract and contributions sell only
  optimizer engineering.
- **Simplest prize (Wright, Hennig).** Most of the method could be said in one sentence: transplant solved designs,
  eliminate cheaply, then spend the rest of the budget on the best one or two (batch 16 → 2, about 6× the steps per
  second). The Method section hides this under restarts and re-seeds that in practice run in about 1 of 40 logged runs.

## A. Errors (claim changes, verified)

| # | Finding | Raised by | Proposed fix | Check |
|---|---|---|---|---|
| A1 | l.222–224 band margins are wrong. Median 0.49, not 0.4. The largest margin is 5–1379 Hz (1.64), not 29–166 (0.67, 9th of 26). Broadband, which GraviTune optimised alone, has 0.31, not ≤0.1 | Hennig, Lu (+Klimesch, Yu on joint optimisation) | "The median margin is about 0.5. It is largest where GraviTune's re-scored best is shallow (1.6 at 5–1379 Hz) and about 0.1 or less on the lowest-frequency bands and on cosmology, supernova and post-merger." Also say that 22 of 26 GraviTune designs were optimised only jointly. `claim_audit.md` "median ≈0.4" does not reproduce | checked (`figures.verified_bands()` + rescore JSON) |
| A2 | l.225 "the advantage is the method's" is a self-label and misattributes the gap. Without donors our pipeline beats GraviTune's optimizer by only about 0.1 (0.13 on 29–166, 0.08 on supernova), so most of the 0.9 is the donors. The GraviTune optimizer is also our reconstruction | 8 of 9 (self-label); Yu, Klimesch (attribution); Hennig (reconstruction) | "…a reconstruction of GraviTune's optimizer ends about 0.9 shallower in every paired run; without donors our pipeline beats it by only about 0.1." | GT medians checked (fable-log l.1509–1514); t1B pairing reviewer only |
| A3 | Vacuum noise: the report never says the challenge scores are unaffected | Krenn, Green, Klimesch, Miao | Add: "The challenge template has no open circulator ports, so challenge scores, ours included, are unaffected." Optionally also in the abstract | checked (fable-log l.1239; Finesse note) |
| A4 | Method l.84–86: once the search commits, the in-group restarts at 50/80 % and the 52 % re-seed stop. The commit fired at the first check (33 %) in 39 of 40 logged fast-solver runs. Also "the two best lineages" should be "up to two" (one replay kept one) | Klimesch, Wright | "…in-group restarts at 50 % and 80 % act only if no chain is yet feasible with negative loss." | code checked (`submission.py` l.638–643); log count reviewer only |
| A5 | Table 1 "commit at 33 %" (−0.039, 20) tested S2, which keeps Adam's moments. The shipped fresh-state version measured S2f − S2 = +0.006 (SE 0.027, 29 pairs) | Wright, Hennig | Keep the S2 row; add under adopted: "fresh optimizer state at commit, +0.006, 29". An adopted null result builds trust | checked (fable-log l.874) |
| A6 | Table 1 row 1 (−1.08, n=6) is a mean that two rescues drive: median −0.45, SE ≈0.55, "adaptively accumulated development pairs", horizon unconfirmed, no claim-audit row | Lu, Wright | "−1.08 (median −0.45)", or report the median with footnote "6/6 better" | checked (`2026-09-08-retrospective…` l.36) |
| A7 | Table 1 "L-BFGS vs Adam (stalls) +0.10" is the weak un-jitted variant. The fair jitted test: L-BFGS − small-step Adam +0.029 (SE 0.012, 0/12), but ahead of Adam on the scheduled LR | Wright | "L-BFGS vs small-step Adam$^a$ +0.029, 12" | checked (fable-log l.636) |
| A8 | l.175 "40 % … comes from corrected numerics" is a conclusion by elimination. The reference's loss error at deep designs is far too small to explain 0.065; gradient error and phase timing (max of time and evaluations) are alternatives | Klimesch, Hennig, Wright, Dax, Lu | "…roughly 40 % of the gain (95 % CI 20–70 %) appears already at equal evaluation count; the rest comes from extra evaluations." | arithmetic checked (0.065/0.162) |
| A9 | l.173–174 final-round replay has no uncertainty. The logged bootstrap CI of the gain is 0.01–0.24, and two topologies got worse by 0.15 and 0.21 | Hennig, Dax | "…into −0.549 (95 % CI of the gain 0.01–0.24, 8 of 10 better; our solver's scores)" | checked (fable-log Oct 29) |
| A10 | l.181–182 "under 5,000 logged evaluations per run": Round 3's rank 1 ran about 98 % of its compute through unlogged `value_function` calls, so logged counts do not measure compute | Wright, Lu | Cut the clause: "…reached −0.83 or better on every topology, which suggests methods that start deep anywhere." | checked (fable-log l.923) |
| A11 | l.205 "7.5e-6 at our deep designs" vs the Fig. 4 caption's 9e-5. The plain reference reaches 6.4e-5 (194 broadband designs) and 9.1e-5 (band designs). The fast solver vs refined reaches 1.3e-8 on bands, not 1e-10 (l.200) | Dax | "(up to about 10⁻⁴ at our deep designs)"; "agrees with the iteratively refined reference to 10⁻⁸ or better" | checked (`fused2/data/verify/*.jsonl`) |
| A12 | Physics l.247 "local feedback stabilises few deep designs and costs most of their depth". It stabilises 14 of 68 deep/band/robust designs (1/19 broadband deep), and only at 10–100 kHz bandwidth. At those bandwidths every costed design ends above the reference, so it removes all of the depth. Controls: 47/60. `claim_audit.md` says 14/58 | Miao (+Krenn, Green) | "Position feedback on each mirror stabilises 14 of 68 deep designs, only at 10–100 kHz, and removes their depth." Fix the 14/58 in the audit | counts checked (`stability-20261021/*.jsonl`); cost reviewer |
| A13 | Physics l.248–251 realistic loss shows only the favourable re-tune. As submitted, every design loses 1–3 decades at 30 ppm, and 6 instead of 5 ppm already costs about a decade. Also 25/29 designs put a 4 km beam on a 10 g mirror too small to hold it | Green, Miao | "They are tuned to the model's exact loss: 6 instead of 5 ppm costs about a decade. Re-tuned for 30 ppm…still beat the ideal Voyager by 0.10–0.37 decades, though circulators stay lossless and most designs hang a 4 km beam on a 10 g mirror." | checked (realistic-noise note, headline) |

## B. Precision and scope (mostly wording; verify before applying)

- **B1 Finesse scope** (Green, Dax). l.200–201: Finesse is an independent code for the *same plane-wave model*, so it
  checks implementation, not formalism. The 19 designs are the deepest of four sets. Suggested: "Finesse 3, an
  independent code for the same plane-wave model, reproduces the 19 deepest designs of four sets." Fig. 4 caption:
  "three solvers" → "The reference, its refined form and our solver" (checked: Finesse note l.63–66, l.108).
- **B2 Physics wording** (Miao, Green, Krenn).
  - Scope the rigid-mirror and squeezing sentence to deep designs.
  - Mizuno's bound is beaten by "squeezed light or an active element"; then squeezing-off ruling out the first is the
    argument.
  - Say "so depth does not come from more stored light".
  - Define deep vs controls; drop the redundant "(16–21 dB)".
  - Miao would add "rigid mirrors lower the signal 10³–10⁵-fold but the quantum noise only 2–8-fold" (reviewer, from
    the mechanism note §3).
- **B3 Other problems** (Yu, Hennig). "problems whose instances share structure" reads as a predictor that was never
  measured (QAOA shares structure, yet shuffled donors match real ones there). "Everywhere the gain came from the
  starts…" covers only the market and esQueranto runs. The photonics "cold-start success does not predict transfer"
  clause rests on 40 nm results the previous sentence calls grid artefacts; cutting it saves about one line.
- **B4 Agent story** (Krenn, Klimesch, Hennig, Lu). "using both helped" is unmeasured; cut it. Lu: the 6 October review
  was Claude's ("A review by Claude (6 October) found…"), which fits style item 7.
- **B5 Abstract and contributions** (Klimesch, Hennig, Lu).
  - Abstract: "the gap lay in which basin…" → "mostly in"; refinement alone recovers about a third (Fig. 3).
  - Abstract: "followed from a measurement" clashes with Sec. 3's "picture from the start" → "rests on a measurement".
  - (iv): "each choice" → "the main choices" (16 chains, two groups and the per-donor cap were never tested).
- **B6 Library cost** (Yu). "an estimated 1,100 GPU-hours" traces to no source. It first appears in bb5930f7 and looks
  like 278 × 4 h. Needs a derivation and an audit row, or removal (checked: no source found).
- **B7 Compute** (Yu, Lu). Of the "7,000 more" GPU-hours, about 1,670 were CPU JAX jobs holding an idle V100/2080
  (`gpu_hours.json`). "Method comparisons agreed between A100 and H100" has no number; cut it.
- **B8 Speed headline** (Dax). The 20× is one topology at batch 8, warm, and 15× at batch 1. The 13× evaluations per
  four-hour run is the end-to-end number. The `differometor-fast` README says "13–21×" and "~37×" memory; reconcile
  before release.
- **B9 Smaller.**
  - "exploit-then-explore": the copy anneals and does not explore, so cut it (Wright).
  - Give the n for "every paired band run" (42; 24 against four times the compute; Yu, reviewer only).
  - "a variant of our pipeline": name the variant (Yu).
  - Fig. 1 caption "whichever is larger" → "the larger of the elapsed time and evaluation fractions" (Hennig).
  - Fig. 3 y-label "loss at 4 h" → "final loss": the capped arm stops early (Dax).
  - Table 1 caption: the arithmetic needs "paired differences vary by 0.10–0.15" (Hennig).

## C. Additions that earn their space (for the prizes)

1. **Describe the shared layout** (Krenn). "Most deep designs share one layout: two kilometre arms on the same
   circulator and a detuned cavity of 10 g mirrors at high power…" (mechanism note §4; about 2 lines). Mention it in
   contribution (vi) and the abstract.
2. **One-sentence essence at the start of Method** (Wright): "In essence, 16 Adam chains start from the best of about
   200 solved designs from other topologies; once one is feasible and below the reference, the rest of the budget goes
   to the best one or two."
3. **Lead the band paragraph with the lesson** (Klimesch): the discrete layout transfers, the values re-tune.
4. Optional: the finished library ablation (lib0/lib50) as one sentence, if it completes before upload (Hennig,
   Wright). Do not cite partial numbers.
5. Optional: the fresh-topology pairing against submission 449: −0.39 vs +0.25, 19/20 better (Yu; checked fable-log
   Oct 24).

**Space.** The additions cost about 4–5 lines. The cuts (photonics clause, logged evaluations, PBT label, "using both
helped", A100/H100 sentence, merging the CMA-ES/DE rows) free about 4 lines.

## D. Display

- **Table 1:** a per-row SE (or k/n) column replaces the blanket caption sentence (Hennig, Wright, Dax, Lu,
  Klimesch). Mark the within-run row.
- **Fig. 4b:** filled vs hollow squares for the 4 dedicated vs 22 joint GraviTune bands (Klimesch, Yu). Sort by margin
  or mark the three Fig. 4a bands (Hennig, Lu). Mark the broadband point as vacuum-corrected.
- **Fig. 1:** "219 → 96 → 32 → 16" vs the text's 80/16: the figure counts include the 16 random starts (Klimesch). The
  stage-3 label could read "≤2 lineages, batch 16→2" (Wright).
- **Fig. 2b:** the dashed −0.40 public-dataset line is a weak reference. Hennig suggests the leaders' mean or the band
  of ranks 8–14; Klimesch asks whether it is per topology or global.
- **Follow-up paper only:** a 3×3 schematic of one deep design (Krenn) and free-vs-rigid signal and noise spectra with
  the Mizuno floor (Miao).

## E. Open checks (not verified)

- Dax: official final-round run 9 (−0.08) might have hit the 1,800 s audition cap, as one fresh-topology run did
  (+0.405). If confirmed, it is a one-clause failure diagnostic.
- Miao: whether Miao et al. 2015 states that readout-based feedback keeps the gain. Do not cite it for that without
  reading the paper.
- Reviewer-only numbers above (t1B pairing, 39/40 commit timing, 42 band pairs, rigid-mirror noise 2–8×).
