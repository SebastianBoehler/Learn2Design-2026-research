# Claim audit of the technical report (October 28, 2026)

Every number and claim in `submission-20261104/report.tex` was traced to raw data, the submitted code, the official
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
