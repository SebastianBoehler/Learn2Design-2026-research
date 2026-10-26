# O2 photonics transfer result (2026-10-21)

Protocol: [2026-10-20-o2-photonics-protocol.md](2026-10-20-o2-photonics-protocol.md) (predeclared rule, equal budget
B = 4800 evaluations per run). Family: invrs-gym lightweight wavelength demultiplexer (ceviche FDFD, 80 × 80 pixels).
Grid: 8 test channel pairs × 4 arms × 5 seeds = 160 runs, Galvani CPU on V100 nodes (stage C, last job finished
2026-10-21 22:17). Raw: `lab/transfer/o2_photonics/runs/main/*/result.json`. Analysis:
`lab/transfer/o2_photonics/runs/main/analysis.json` (`python -m lab.transfer.o2_photonics.analyze --runs …`).

## Verdict: transfer supported (all four predeclared criteria hold)

| arm | lock rate (40 nm) | median evals to lock |
|---|---|---|
| cold | 0.825 | 3243 |
| restarts (12 cold starts + audition) | 0.850 | 3609 |
| library (donors + audition) | **1.000** | 2794 |
| shuffled donors | 0.050 | censored (4801) |

- **Library vs cold:** lock rate +0.175 (criterion ≥ 0.15). Paired sign test on censored evaluations-to-lock: 31/40,
  p = 6.8e-4.
- **Shuffled control:** worse than cold (0/40 wins, 33 losses), so the gain is not from fill fraction or generic WDM
  statistics. Library beats shuffled 40/40.
- **Library vs restarts:** 32/40, p = 7.0e-5, so the gain comes from the donors, not from the audition.

## Caveats

- **The locks do not survive grid refinement.**
  - None of the 109 locked designs, in any arm, still meets the spec when re-simulated at 10 nm: `survive_10nm` = 0.0
    for cold, restarts, library and shuffled (`fine_10nm_cache.json`; metrics −20…−46 against the lock threshold 0).
  - Spot check, library 1250x1310 s0: metric +0.056 at 40 nm, −10.2 at 20 nm, −10.9 at 10 nm. 20 nm and 10 nm agree,
    so the resimulation is sound and the 40 nm optimum exploits the under-resolved grid.
  - By the protocol these are grid locks. Survival does not differ between arms (all 0), so the paired comparison is
    not re-read. Transfer is supported on the invrs-gym lightweight benchmark as defined (40 nm), not for physical
    devices. A physical claim needs optimisation at 20 nm or finer.
- **Cold-start rate.** Cold starts already lock in 82.5 % of runs, close to O3's 84 %, yet transfer is supported here
  and not there. So "transfer tracks how rarely cold start finds the good basin" is not supported as stated. The
  better-supported reading is that transfer depends on whether donors carry structure the target can reuse.
- **Analysis fix.** `analyze.py` read `first_lock["evaluations"]`, but the runner writes `first_lock["evals"]`. Fixed
  to read the runner's key. No other change to the rule.

## Final 20 nm campaign (all 160 runs, October 26)

Raw: `lab/transfer/o2_photonics/runs/grid20/` (`analysis.json`, `fine_10nm_cache.json`). This is the same protocol
optimised on a 20 nm grid, 40 runs per arm, with every locked design re-simulated at 10 nm.

- **Lock at 20 nm:** every arm locks: cold, restarts and library 40/40, shuffled 33/40.
- **Speed:** donors reach the lock somewhat sooner. Library median 1,938 evaluations, cold 2,140, restarts 2,290.
  The library beats cold on 28/40 paired runs (sign test p 0.017) and restarts on 31/40. Shuffled donors are slower
  (median 3,572) and lose all 40 pairs to cold.
- **Survival at 10 nm:** library 0/40, cold 0/40, restarts 2/40, shuffled 6/33.
- **Reading:** optimising at 20 nm closes most of the fidelity gap seen at 40 nm, but designs that hold at 10 nm stay
  rare, and donors don't produce more of them. The donor gain is about 10 % fewer evaluations to a coarse-grid lock,
  with no physical-transfer advantage. Matched-fidelity optimisation (at 10 nm) is the open test.
