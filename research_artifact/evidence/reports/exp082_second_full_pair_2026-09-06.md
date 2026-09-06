# EXP-082 second four-hour pair

Independently validated September 6 at 02:45 CEST; pair completed 02:30.
Exact Galvani job2847257, user gfh527/account gehler, remains running.
Topology328, optimizer82103, 14400 scored seconds per arm.

| Arm | Best feasible loss | Evaluations | Time to best (s) |
|---|---:|---:|---:|
| Archive Adam control | 0.5020355060303556 | 43025 | 3471.02 |
| Guarded BFGS relay | 0.7469039430061901 | 42922 | 10089.73 |

Relay minus control: +0.2448684369758345 (lower is better).
The relay loses both completed four-hour comparisons: topology327 delta
+0.8575919917687741 and topology328 delta+0.2448684369758345.
Their mean paired delta is +0.5512302143723043. This supports retaining the
control; one full pair remains, with no promotion or additional launch.

`lab.analysis.exp082.validate_pair` reconstructed counts, feasible incumbents,
clocks, source/base/initial identities and paired delta against the frozen
zero-evaluation probe. All three downloaded files matched remote SHA256.
Raw evidence and download-hashes.json plus independent-validation.json:
`run_data/exp082/mlcloud/exp082-e1-20260904-183437-66be56ae/science-evidence/raw/full/exp082-full-t328-o82103/`.
Scientific source: 66be56aec36fc147cc37e58849a2bab13d21888adc9c654da0fabc8def7dfc1b.
No campaign completion or cleanup is implied. EXP088 remains running separately.
