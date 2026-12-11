# Claim audit of the technical report (October 28, 2026)

Every number and claim in `submission-20261104/report.tex` (the emailed report, now in git history at `3869c68e9`) was traced to raw data, the submitted code, the official
round data or a dated research note. Four reviewers split the report by section. Each finding was re-checked against
the source before the text changed. Citations are audited separately in `citation_audit/README.md`.

## Figures (checked against their plotted data)

- **Fig. 2:** our ten official final-round runs (`fused2/data/official-round4/s_boehler/`). The 240-min points equal
  the organisers' `runs.csv` scores; the earlier checkpoints are their conservative upper bounds. The dashed −0.399 is the
  re-scored best design in the public dataset.
- **Fig. 3:**
  - Reference runs carry the official Round 3 seeds (`r3_s2ft_reference.json`, mean −0.419).
  - Fast-solver columns are `dff-20261026` (−0.484 capped, −0.581). The capped runs stop at the reference's evaluation
    count; the caption now says so.
- **Fig. 4:**
  - (b): ours deeper on 26/26 bands; plotted designs are feasible under all three solvers.
  - (a): 10 runs per arm and band.
  - Captions now say 5–20 topologies per band (was 5–10) and a relative 9e-5.

## Corrections to the text

| Was | Now | Source |
|---|---|---|
| library of 800 designs on 237 topologies | 278 designs on 75 topologies (800 entries with stored rotations) | `endpoint_library.json` in the submitted package |
| "16 best of 1,024 screened random starts" | 16 diverse random starts picked from 1,024 screened points | `SCREEN_BASE`, `diversity_pick` in `submission.py` |
| cut to 96 then 32; at most two per donor topology | random starts stay, transplants cut to 80 then 16; two per topology *string* | `cut_alive`, `PER_TOPOLOGY_CAP` |
| annealing copy's step decays to zero | decays linearly to 0.002, a tenth of the leader's final step | `TAIL_LR_END`, `LR_FINAL_FRACTION` |
| −0.419 "in line with the official score on unseen topologies" | the evaluation set is a development set; held-out tests are the final round and 20 fresh topologies (−0.39) | library holds designs from the other nine topologies |
| 20–26× throughput, "a twentieth of the GPU time" | about 20× at the reference's best batch size; full runs make 13× the evaluations | `differometor-fast/docs/h100-2026-10-25.md`; `dff-20261026` |
| solver "exposed" missing vacuum noise; reference errors "near the power limits" | found by a separate check; errors at saturated, near-resonant points (7.5e-6 at deep designs) | `2026-10-19-pruning-study.md`; `2026-10-17-fast-simulator-findings.md` |
| GraviTune "best moves from −1.135 to +0.61" | the former best scores +0.61 instead of −1.135 | GraviTune band re-score |
| shuffled donors recover 29 % | about a quarter (7–41 % by band; pooled 24 %) | `galvani-20261021.jsonl`, 30 pairs |
| band margin narrow only at the lowest frequencies | median about 0.4; 0.1 or less on low bands and on the bands GraviTune optimised alone | recomputed per band |
| 8,300 + 2,700 GPU-hours (60 % measured) | about 16,000 + 7,000 GPU-hours | Slurm accounting, `fused2/data/accounting-20261028/gpu_hours.json` |
| "runs fall into one valley within half an hour (Fig. 2a)" | basin mostly set within half an hour in earlier runs; descent continues to 4 h (Fig. 2a shows the final round) | official checkpoints; `2026-10-08-first-principles.md` |
| Table 1 "at 4 h" for all rows; "each comparison fixed before its data" | secant/L-BFGS after 2,000 evaluations, audition at 60 min; only the October comparisons were predeclared | fable-log Oct 13–15 |
| own library vs incumbent −0.28 (n=16; bundled rotations and rungs) | −0.17 (n=34, library alone) | `STATUS.md` Oct 9 13:00 |
| one-hour audition +0.004 (n=12, partial) | faster audition +0.031 (n=24, at 60 min) | fable-log Oct 13 23:00 |
| periodic tuning chart −0.016 | removed: run after the deadline and confounded by a wrapping bug | fable-log Oct 17, Oct 18 |
| Codex loop (GPT-6.1 Sol); Weco gains "reversed at four hours" | GPT-6 Astra, later GPT-6.1 Sol; Weco gains did not carry over to held-out topologies or longer runs | handoffs Sep 9–30; retrospectives |
| "every deep design sits at its power limits ... by 0.8–1.05 decades" | typically; a median of 0.8–1.05 per design set | `mechanism-20261020/metrics.json` |
| re-tuned designs "stay 0.54–0.71 decades ahead of a Voyager under the same assumptions" | all eight tested beat a Voyager degraded alike (not re-tuned) by 0.54–0.71, the ideal one by 0.10–0.37 | `2026-10-21-realistic-noise.md` |
| depth stages "changed no success rate, helped only cold starts, hurt out-of-sample skill" | barely changed success rates | `2026-10-23-depth-transfer-result.md` |
| photonics "twice finer grid", cold-start argument implicit | 20 instead of the benchmark's 40 nm; 40 nm cold starts 83 % and donors still help | `2026-10-21-o2-photonics-result.md` |
| O6 QAOA not mentioned | added: donors beat cold, shuffled did as well, layer interpolation better | `2026-10-27-o6-qaoa-result.md` |
| Table 1: mixed "vs" rows, "October comparisons fixed before their data" (CUPED, Cawley cited) | one Δ rule (change − control, control = method of the time unless named), adopted / not adopted columns; predeclaration clause and its two citations dropped | fable-log Oct 13–16 |
| physics: deep designs "beat the passive bound"; Voyager margin vs a degraded, not re-tuned Voyager; "dynamically unstable" bare; 10 % margin at 0.018 | all designs exceed the Mizuno bound, deep ones by more (controls 0.35–0.53); lead with the ideal-Voyager margin 0.10–0.37 and say circulators stay lossless; 133/133 unstable with context (aLIGO model also flagged, ~300× slower growth; local feedback stabilises 14/58 deep designs, costs ~0.6 at 10 Hz); 0.018 dropped (10 pairs, SE ~0.035) | `2026-10-20-mechanism-analysis.md`; `stability-20261021/` (`validation.json`, `control_cost.jsonl`); `2026-10-21-realistic-noise.md`; fable-log Oct 19 21:40 |
| "every number traces to a logged run" | every result traces to a logged run | GPU-hour totals are rounded |

The evidence for the stability and realistic-noise claims was committed with this audit. The stability note
(`docs/research/2026-10-21-stability.md`) still has a results placeholder; the raw jsonl back the report's sentence
(133/133 designs unstable).

## Persona-review corrections (October 29, 2026)

From `persona-review-20261029.md` (findings A1–A13, additions C1–C3). Each row was re-checked by the lead thread.

| Was | Now | Source |
|---|---|---|
| band margin "typically 0.4, largest at 29–166 Hz, ≤0.1 on the four bands GraviTune optimised alone" | median ≈0.5; ≤0.1 on 4–8, 5–10 Hz, cosmology, supernova, post-merger (broadband, also optimised alone, is 0.31) | `figures.verified_bands()` vs `docs/research/data/2026-10-20-gravitune-bands-rescore.json` (median 0.488; 5–1379 Hz 1.64; 29–166 Hz 0.67) |
| GraviTune's optimizer shallower "by about 0.9: the advantage is the method's" | a reconstruction of it ends ≈0.9 shallower; our pipeline without donors beats it by only ≈0.1 on two bands | `overnight-20261022/gt/*/result.json` paired with t1A/t1B in `galvani-20261021.jsonl`: A −0.86/−0.92 (10/10), B −0.13 (7/10)/−0.08 (5/10); `2026-10-21-gravitune-optimizer-baseline.md` §1 |
| vacuum-noise finding without scope | challenge template has no open circulator ports, so challenge scores are unaffected | fable-log Oct 19 19:35; `2026-10-20-finesse-crosscheck.md`  organizer reply (J. Klimesch, received Oct 29): bug known in the published Differometor, fix planned, competition not affected |
| restarts at 50/80 % and re-seed at 52 % unconditional; "the two best lineages" | they run only before the commit, which came at the 33 % check in 10/10 final-round replays; up to two lineages get the whole GPU | `submission.py` l.636–643; `r4-dff-20261029/*.out` |
| Table 1 lacks the shipped fresh-state restart | added: fresh optimizer state at commit +0.006, 29 pairs | fable-log Oct 16 09:15 (S2f − S2 +0.0059, SE 0.027) |
| public-dataset donor recipe −1.08 | median −0.45 (mean −1.08; 6/6, two rescues dominate the mean) | `docs/research/2026-09-08-retrospective-and-day-plan.md` l.36 |
| L-BFGS vs Adam +0.10 (8, un-jitted engine test) | jitted L-BFGS vs small-step Adam +0.029 (12 locked states, 11 min) | fable-log Oct 14 06:00 (fork6, SE 0.012, 0/12) |
| caption: "single runs vary by 0.10–0.15, so 12–24 pairs…" | paired differences vary by 0.10–0.15, so 20–24 pairs give SE ≈0.02–0.03 | logged SEs: LC16 0.025 (22), S2 0.022 (20), W 0.030 (24) |
| 40 % of the fast-solver gain "comes from corrected numerics" | 40 % appears at equal evaluation count | `dff-20261026` capped arm; mechanism not isolated |
| final-round replay −0.549 without uncertainty | 95 % CI of the gain 0.01–0.24 | fable-log Oct 29 (bootstrap; runs 4 and 6 worse) |
| top teams "under 5,000 logged evaluations per run (ours 110,000)" | removed: logged counts do not measure compute | fable-log Oct 16 13:40 (R3 rank 1 ≈98 % unlogged `value_function` calls) |
| reference error 7.5e-6 at deep designs; fast solver agrees to ≈1e-10 | reference up to 1e-4 at deep designs; fast vs iteratively refined reference ≤1e-8 relative | `fused2/data/verify/*.jsonl`: plain vs refined max 6.4e-5 (r3_fac1), 9.1e-5 (t2_all); fast 1.3e-8 |
| "local feedback stabilises few deep designs and costs most of their depth" | position feedback stabilises 14 of 58 deep designs (broadband + band), only at 10–100 kHz, where every costed design loses all its depth | `stability-20261021/{deep,band}.*.jsonl` (`fc_min` 1e4: 10, 1e5: 4); `control_cost.jsonl` (all losses > 0 at fc ≥ 1 kHz, ≈0 at 10 Hz) |
| realistic loss: only the re-tuned result | designs as submitted are tuned to the exact 5 ppm (6 ppm costs ≈1 decade); most put a beam on a 10 g mirror too small to hold it | `2026-10-21-realistic-noise.md` headline and l.61 (25/29 fail the beam-size check) |
| 3 fm position-error tolerance sentence | removed for space; the loss knife edge carries the fragility point | `sens194.jsonl` unchanged |
| (new) shared layout: two km arms on one circulator + detuned 10 g mirror cavity | in abstract, (vi) and physics paragraph | `2026-10-20-mechanism-analysis.md` §4 (series pair 0.90–1.00, light cavity 0.73–1.00 of deep designs) |
| "donors help on problems whose instances share structure"; "Everywhere the gain came from the starts and the audition" | donors beat cold starts on four of five other problems; depth stages barely changed success in the market and esQueranto runs | `2026-10-23-depth-transfer-result.md` (F2, O4 only); O2/O3/O6 notes |
| library cost "an estimated 1,100 GPU-hours" | removed (author, Oct 29): no source found (first appeared in bb5930f7) | — |
| Sec. 4 bracketed CIs (eval-set gain 0.11–0.21; final-round gain 0.01–0.24; 40 % share 20–70 %) | removed for readability (author, Oct 29); uncertainty stated as "better on N of 10"; the intervals stand as recorded above and in `dff-20261026`, fable-log Oct 29 | — |
| "40 % of the gain appears at equal evaluation count" | "roughly 40 % of the gain needs no extra evaluations" | same capped-arm data |
| solution space: surrogates/generative model listed without purpose; "suggests methods that start deep anywhere" | top three ≤ −0.83 on every topology vs ours −0.64 to −0.08, so deep designs are reachable on any topology; an offline-trained proposal model is one allowed route; our two small surrogates missed held-out targets | `official-round4/leaderboard.csv`, `s_boehler/runs.csv`; surrogates EXP099–100 (`docs/research/2026-09-09-thread-retrospective.md` l.68) |
