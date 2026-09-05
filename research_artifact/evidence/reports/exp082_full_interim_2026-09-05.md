# EXP-082 first four-hour pair

Validated September 5, 2026 at 18:29 CEST. Galvani job2847257,
user gfh527/account gehler, remains running. Two full pairs remain.

Topology327, optimizer82103; each arm received14400 scored seconds.

| Arm | Best feasible loss | Evaluations | Time to best (s) |
|---|---:|---:|---:|
| Archive Adam control | 0.674741062118294 | 40016 | 6867.699947118759 |
| Guarded BFGS relay | 1.532333053887068 | 39410 | 13985.366049051285 |

Relay minus control: **+0.8575919917687741**. Lower is better. The relay
made a new feasible best within its own trajectory but substantially lost
the matched comparison. This is one topology, not a campaign conclusion or
an estimate of the hidden leaderboard. Continue the frozen remaining pairs;
no promotion, cancellation, cleanup, or additional launch follows this row.

`lab.analysis.exp082.validate_pair` independently reconstructed every incumbent,
evaluation count, full clock, source/base/initial identity and paired delta
against the frozen zero-evaluation runtime probe. All three downloaded hashes
match the remote files:

- control: `f11259f9aa0819518bcc7820e4e131267a162c3c195ea6e43134f3ace10030d0`
- relay: `fab06f90030e2604372ff39d6912cd3ce2fad67de465a8ada4074235405fae3b`
- pair: `0e679e417e033889d68be42116c6cc16be5926a6c5f9cf1d1327b0a4d84f9f0d`

Source: `66be56aec36fc147cc37e58849a2bab13d21888adc9c654da0fabc8def7dfc1b`.
Local raw directory:
`run_data/exp082/mlcloud/exp082-e1-20260904-183437-66be56ae/science-evidence/raw/full/exp082-full-t327-o82103/`.
