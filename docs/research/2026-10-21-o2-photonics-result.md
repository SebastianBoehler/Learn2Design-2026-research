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

- **Grid resolution.** Locks are on the 40 nm optimisation grid. The 10 nm survival check (`--fine`) was running at
  the time of writing.
- **Cold-start rate.** Cold starts already lock in 82.5 % of runs, close to O3's 84 %, yet transfer is supported here
  and not there. So "transfer tracks how rarely cold start finds the good basin" is not supported as stated. The
  better-supported reading is that transfer depends on whether donors carry structure the target can reuse.
- **Analysis fix.** `analyze.py` read `first_lock["evaluations"]`, but the runner writes `first_lock["evals"]`. Fixed
  to read the runner's key. No other change to the rule.
