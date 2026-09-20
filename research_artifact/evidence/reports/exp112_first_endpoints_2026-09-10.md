# EXP112 first endpoints and counterpart startup

September 10, 21:33 CEST. First-arm results were reconstructed from retained raw
histories inside each original source archive using its frozen validation code.

| Topology | Completed method | Four-hour feasible loss | Evaluations |
| --- | --- | ---: | ---: |
| 393 | Fixed mixed correction clocks | 0.17871455779643028 | 139808 |
| 394 | Exact submission 48 | 0.5767104896890766 | 70492 |

These results are from different problems. Their difference is not an effect
estimate. Both counterparts must finish before the prospective qualification
rule can be evaluated. No native-reference or leaderboard comparison follows.

The candidate's full run passes screen/source checks, mixed correction-age
observations and verification of all 15 files in its executed portable archive.
The old method passes its exact source and full-budget scoring checks. Scores
include only feasible evaluations logged within the four-hour budget. This is
one full candidate A100 execution, not complete package qualification or H100
transfer evidence.

Both exact science jobs 2866901/2866903 remain running. Counterpart startup
validation passes: old393 began at 21:25:46.196293 CEST and candidate394 at
21:28:03.999905 CEST. Their expected full endpoints are Friday 01:25:46 and
01:28:04, followed by terminal retention and validation. Candidate394's archive
matches the same draft SHA b2b3baf3e7acf3d6f87e3bcfd4138cd0b0526bfdfb47dc63d581039f202ff35c.

Evidence under `run_data/exp112/`:

- `scoring-start-capture-20260910-193038.json`, SHA
  e5b9ddbe2e84db2eb3e55ee8683b2bce0f3f7d2893031613bc6a64bd101df4b7.
- `first-endpoints-validation-20260910-2135.json`, including both raw hashes.
- `second-arm-validation-20260910-2133.json`, explicit arm index 1.
- `validate_first_endpoints.py`, a local-only wrapper of frozen validators;
  complete lifecycle qualification remains the separate terminal procedure.

Scientific source87cacf80 remains unchanged. Submission48 remains unchanged;
no new launch, qualification, accounting charge or cleanup occurred.
