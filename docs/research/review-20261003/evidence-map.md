# Current source-bound evidence — October 3, 2026

The most recent completed science is the October2 nine-arm campaign, closed
October3. Dated October2 j2-progress/evidence-map/persona reports predate that
closure. Their pending operational text is historical; their captured hashes
remain preserved. STATUS and this review point to the final evidence.

The earlier four-persona review reconstructed30 complete arms. This pass adds
nine independent recent-arm reconstructions. That is39 reviewed complete arms
across those scopes, not39 independent topologies. This review does not claim
a new deep manual audit of the entire historical corpus.

| Case / topology /optimizer seed | N | SGR | NP |
|---|---:|---:|---:|
| J2 selected /263691908 /301003 | .34663788444018445 | .32622215178910635 | .41021168627043236 |
| K2 fresh /1475218783 /302002 | .1875068477960641 | .16056455161516803 | .3180064028157484 |
| K3 fresh /920637544 /302003 | −.07445802218162366 | −.08611598388928371 | −.08214457186134487 |
| Fresh equal-topology mean | .056524412807220224 | .03722428386294216 | .11793091547720175 |

Fresh paired means SGR−N/NP:−.019300128944278065/−.08070663161425959.
J2 remains outside the fresh mean. Every science arm has14400 scored seconds,
zero entry evaluations and a separate600s own qualification.

| Method | Executed campaign source SHA256 |
|---|---|
| N | 4ce73d8b8c8161b27876ecdf373e8fa6e1100a3a3bc391ffc3be7bd725694561 |
| SGR | b8756027857a5627f6cd64251c7d2ef67f9c0e9c86be97e1ef82aa1545f59bcb |
| NP | b67e00376d1571a612a3966502937d80197d443b31c2cb8a350f71a106330340 |

Campaign source is distinct from algorithm ZIP identity; the new
[schedule](schedule.md) lists exact reusable ZIPs and the changed candidate.

Canonical raw paths below run_data/october2-20261002:

- N: frozen-four-v4/results/{J2,K2,K3}-N/trace.json.
- SGR: device-relaunch-two/results/{J2,K2,K3}-SG/trace.json and method-state/.
- NP: late-np-relaunch/results/{J2,K2,K3}-NP/trace.json.
- Each arm: {J2,K2,K3}-{N,SG,NP}-retention/closure.json, own validator replay.
- [Master closure](../../../run_data/october2-20261002/final-retention/closure.json).
- [Terminal accounting](../../../run_data/october2-20261002/terminal-accounting.json).
- [Final comparisons](../../../run_data/october2-20261002/final-comparison.json).

The master closure SHA256 is
289854db8ffcde46f4f24cb4e88d22dae5ea2a9747479b2a83058e2c340b8a5f.
Coordinator [integrity check](../../../run_data/review-20261003/retained-integrity.json)
verified349 source/master-bound receipts before current mutable-document updates,
with zero mismatch. This is not a promise that living STATUS/guide retain their
October2 snapshot hashes after new work. Frozen raw/source remains unchanged.

Physics checked206 source/93 science files and replayed9 validators.
Optimization checked93 science files/9 closures and replayed9 validators.
Systems checked271 source/124 science+qualification/230 control files and replayed12.
Skeptic checked271 source/93 science/230 control files, raw minima and accounting;
its validator status is receipt-derived. None inspected cloud resources.

All15 historical jobs are terminal in retained observations. Actual use134952
GPU seconds=37.486667h includes54 failed/infrastructure seconds. No new campaign
job has been registered. Historical failures/unstarted cases have no imputed score.

![Complete fresh signed-loss curves](../review-20261002/october2-fresh-progress.png)

The existing complete curves remain current: their inputs/output hashes passed
the integrity check. [Curve provenance](../../../run_data/october2-20261002/fresh-plots-provenance.json).
The [selected J2 curves](../review-20261002/october2-j2-progress.png) remain separate.

Current official contracts were read October3:
[submission](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/submission.md),
[scoring](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/scoring.md),
[Objective API](https://raw.githubusercontent.com/artificial-scientist-lab/Learn2Design-2026/main/docs/dfbench/Objective-API-Reference.md).
Four-hour scoring,4h30 participant runtime, public Objective lifecycle and
H100/16-vCPU/128GiB deployment remain the relevant contracts. A100 results do not
establish official score or transfer. This review creates no upload authority.
