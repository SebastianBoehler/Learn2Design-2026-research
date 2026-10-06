# October 6: access restored and two new full results retained

Exact original and GADE observations succeeded at **10:47 Berlin** after human
SSH reauthentication. Own source, target, nonce, scheduler ownership and accounting
checks pass. The earlier access failures remain preserved; they were not job failures.
Original W4 manager 2937161 and all four lanes 2944277/78/79/80 are RUNNING.
GADE manager 2944159 and GPU 2944161 are RUNNING. Both infrastructure jobs are
COMPLETED 0:0, with 10 GPU seconds each. Submission 366 and every frozen source remain unchanged.

## Complete W4L1 repeat pair

Separate optimizer seed 403301 on topology 1626729399 and public base
`8844ec79a6f8896f6489fa2e0f050121717d9e40f1bc4169b4146a8720186988`:

| Full 14400-second endpoint | N | SGR |
| --- | ---: | ---: |
| Repeat only | 0.16240131661957008 | 0.1671699578500521 |
| Initial plus repeat, averaged within this topology | 0.16113900159180006 | 0.2084474985363559 |

N wins the repeat by 0.0047686412304820125, and the two-seed comparison
by 0.047308496944555856. This is one of two planned W4 repeat pairs.
The two completed initial panels stay separate: N wins L1; SGR wins L2.
Their partial equal-topology means remain N 0.15863280715678807,
SGR 0.14548768748188368, NP 0.19150627949222956. NP has no repeat.
No population ranking or component causality follows from this partial wave.

The SGR repeat actually returned at 08:42:15.018502 Berlin. Its best loss appeared
162.907289028168 seconds before the horizon. It used five models, four physical
trials and 152.90463614463806 probe seconds; zero proposals were accepted.
All 21 completed original SGR science arms accepted zero proposals. This count
does not establish a causal explanation of endpoint differences.

The new 20 science/driver files total 34,742,559 bytes and hash-match.
Own unchanged frozen remote validation and isolated local replay agree EXACTLY.
W4 now has 8/16 full arms; original 56/64. No allocation or wave closure is claimed.
Fresh runtime retention contains 75 control/runtime files and 17 actual A100,
four-CPU, 32GiB-request environment/source-clock/zero-entry checks.

Actual scored starts: W4L3 SGR 08:29:21.518137, NP 08:31:06.908292,
N 08:35:58.642622; W4L2 SGR repeat 08:46:38.462719 Berlin.
Their 12:29–12:46 full-horizon projections are not completion evidence.
The L2 N repeat has not started in this observation.

## Third GADE full science case

Selected historical W1L3, topology 2050430004, optimizer 303003, base
`f9155f92f5aa66f68a8bbc024570bb5f96c144fc1759e971596e5b33cf5d3c50`:

| Method | Full 14400-second endpoint |
| --- | ---: |
| GADE-S3 | 1.4274570652033471 |
| Historical N | 0.41023873569534586 |
| Historical SGR | 0.31420930045215184 |
| Historical NP | 0.4175564261528431 |

GADE loses all three matching anchors. GADE-minus-N is
**+1.0172183295080013**. S1 and S2 also lost their respective anchors.
Three of nine selected full cases are complete. There is no nine-case mean,
imputation, population ranking, component attribution or promotion.
The selected outcomes were exposed during design; allocation dates and initializers differ.

S3 actually returned at 10:38:25.915709 Berlin. Its best loss appeared at
7.387900590896606 scored seconds, 14392.612099409104 before the horizon.
The full horizon completed. Raw contains 136132 admitted values, 126239 feasible,
zero excluded late values and zero derivative placeholders.
Remote replay verifies 2603 local transitions, 124 proposal/selection batches,
1984 child updates, 374 parent continuations, 34017 gradient calls and 28 merit
admissions. Feasible-first merit admissions are not 28 distinct feasible endpoint gains.

The unchanged own frozen validator passes ON CLUSTER. All 2905
transferred files (314131124 bytes) hash-match, including
2866 completed science/driver files.
Own frozen raw endpoint reconstructs EXACTLY. Strict isolated local method replay
again rejects initial measured merit; **local bitwise method closure remains unvalidated**.
No tolerance or diagnostic replaces the frozen gate. Runtime, infrastructure,
supervisor and Q/S1/S2/S3/S4 actual environment/source-clock/entry-zero checks pass.

GADE-S4 actually scored-started 10:42:23.042355 Berlin. Its projected full horizon
14:42:23.042355 remains before actual return and validation. S5–S9 remain unstarted.
All 76 observed completed original stages (56 science plus 20 qualifications)
and four GADE stages (three science plus qualification) are downloaded and hash-verified.
The preservation audit rehashes 601 original and 8593 GADE completed result files.
Running raw and final allocation records remain pending; not all campaign data exists yet.

## Evidence and remaining authority

- [Exact original observation](../../../run_data/october3-20261003/corrected-v3/observations/auth-restored-20261006T-user.json)
- [Exact GADE observation](../../../run_data/gade-20261005/observations/auth-restored-20261006T-user.json)
- [W4 science retention and EXACT replay](../../../run_data/october3-20261003/retention-20261006T0847/receipt.json)
- [W4 runtime retention](../../../run_data/october3-20261003/wave4-runtime-retention-20261006T0847/receipt.json)
- [Eight full W4 curves and separate panels](../../../run_data/october3-20261003/analysis-20261006T0851/analysis.json)
- [GADE S3 hash retention and replay status](../../../run_data/gade-20261005/science-retention-20261006T0850/receipt.json)
- [GADE S3 strict local rejection](../../../run_data/gade-20261005/science-retention-20261006T0850/strict-local-replay.json)
- [GADE S3 four exact matched curves](../../../run_data/gade-20261005/third-science-analysis-20261006T0852.json)
- [Updated Overview](../../../run_data/overview-20261006T1059/index.html)
- [Preservation and raw coverage audit](../../../run_data/october3-20261003/auth-restored-preservation-20261006T0858.json)

W1–W3 closed 716991 GPU seconds; W4 infrastructure 10 seconds and its running bill
remain separate. Original science cutoffOctober 7 23:14:59 and retention 23:59:59 Berlin.
GADE hard GPU endOctober 7 16:54:15, supervisor 18:08:23.457545,
absolute science 19:15 and retention 20:00. Budgets and full horizons are unchanged.
Heartbeat remains ACTIVE independently for both campaigns. No scheduler mutation,
new Objective call, source edit, retry, replacement, cancellation or extension occurred.
