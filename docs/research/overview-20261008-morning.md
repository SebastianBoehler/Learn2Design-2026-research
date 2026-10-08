# Learn2Design: morning research overview

**Evidence snapshot: October 8, 2026, 07:18 Europe/Berlin.** Source checkout: `0d71d22`. This update includes **48 additional retained
four-hour endpoint records** since the 01:03 report. All differences are candidate minus control; negative values improve the loss.

## The decision-changing result

**Protected tournament PT now improves the complete eight-case, two-seed development mean by 0.074566 against exact submission 449.**
The control mean is +0.221960; PT reaches +0.147394. Five of eight case means improve. Every one-case omission retains an improvement.
PT has no prospective result, so this supports development performance rather than generalization. [S1-S3]

| Policy | Matched development scope | Mean delta | Evidence status |
|---|---|---:|---|
| PT | Eight cases, two seeds each | -0.074566 | Complete; prospective untested |
| PTC | Four cases, two seeds each | -0.113780 | Complete subset; case 5 influential |
| PTC2 | Eight cases, official seed | -0.093597 | Complete first seed |
| PTC2 | Four cases, second seed | -0.253119 | Partial repeat panel |
| MA | Eight cases, two seeds planned | - | No local final result |

These rows use different cohorts and cannot serve as a policy ranking. Cases 8 and 10 are outside the eight-case panel. All measured
policies here use four-hour A100 runs on exposed Round 3 cases. We average seeds within topology, then weight topologies equally.

Three corrections matter:

- **The broader PT gain is smaller.** The completed four-case p1 gain of 0.122470 becomes 0.074566 after adding cases 1/2/4/7.
- **PTC2's missing case 6 was a substantial loss.** Its seven-case gain of about 0.157 becomes 0.093597 on all eight cases.
- **The first prospective PTC2 pair loses by 0.173133.** Only one of eight prospective seed contexts has both endpoints. The four-topology
  confirmation remains incomplete; unmatched candidate endpoints do not establish a gain.

## Current recommendation

**Keep submission 449 current.** PT has the strongest completed replication scope among the protected policies. PTC2's development result
is promising, but its prospective evidence is incomplete and initially unfavorable. MA tests a specific admission change; its performance
is unresolved. Complete the retained comparisons before choosing a replacement. Scientific merit and upload approval remain separate.

The local inventory now contains **120 recent endpoint records**, including 75 donor-policy arms. The older October 6 export contains
245 selected complete histories across 54 bases. These inventories have different scopes and must not be added into a full-history census.
No cloud or portal state was inspected for this report. No new official score for 449 is present in the retained sources. [S1, S2, S7]

<!-- page -->

## PT: the complete protected-tournament panel

PT preserves eight starts from N's ordinary screen and auditions 96 nearby donors for the other eight slots. The audition targets 900
scored seconds. Protection retains starting positions; it does not retain each native chain's full four-hour trajectory. [S3, S4]

| Case | Exact 449 mean | PT mean | PT minus 449 | Better seed pairs |
|---|---:|---:|---:|---:|
| 1 | +0.194071 | +0.301416 | +0.107345 | 0/2 |
| 2 | +0.413426 | +0.173929 | -0.239497 | 1/2 |
| 3 | +0.335117 | +0.229590 | -0.105528 | 2/2 |
| 4 | +0.243781 | +0.144847 | -0.098934 | 2/2 |
| 5 | +0.301487 | -0.038327 | -0.339814 | 2/2 |
| 6 | -0.244432 | -0.050383 | +0.194050 | 0/2 |
| 7 | +0.196080 | +0.320519 | +0.124439 | 0/2 |
| 9 | +0.336148 | +0.097559 | -0.238589 | 2/2 |

![PT paired effects by case](../../run_data/overview-20261008-morning/pt-paired-panel.png)

**The mean gain survives every one-case omission:** deltas range from -0.112940 to -0.036673. This sensitivity check addresses a single
influential topology; it is not a confidence interval or a hidden-score guarantee.

Seed effects remain important. PT's official-seed mean delta is -0.119771; the second-seed delta is -0.029361. Case 2 improves by 0.574622
with the official seed but loses by 0.095629 with the second seed. Nine of sixteen matched seed pairs improve.

The losses on cases 1/6/7 concentrate where N can reach strong basins. Preserving eight initial positions does not prevent time allocation,
later schedule changes, or omitted native starts from reducing the final result. The whole-policy gain is measured; its component cause
is unresolved. PT meets the recorded 0.02 development bar, but PT itself has no prospective run. [S2-S4]

<!-- page -->

## PTC: a useful subset result, with case-5 dependence

PTC preserves eight native starts and adds 32 donors from a 2,048-design corpus screen to the nearby-donor audition. Its elapsed-time
target is 1,200 seconds. The completed p1 comparison covers cases 3/5/6/9 with two matched optimizer seeds each. [S3, S4]

| Case | Exact 449 mean | PTC mean | PTC minus 449 |
|---|---:|---:|---:|
| 3 | +0.335117 | +0.244258 | -0.090859 |
| 5 | +0.301487 | -0.171720 | -0.473207 |
| 6 | -0.244432 | -0.068715 | +0.175717 |
| 9 | +0.336148 | +0.269375 | -0.066773 |
| Four-case mean | +0.182080 | +0.068300 | -0.113780 |

Three case means improve. Removing case 5 changes the mean delta to **+0.006028**, a small loss. The full leave-one-case-out range is
-0.210280 to +0.006028. This prevents treating PTC's four-case result as broad confirmation.

On these same four cases and seeds, PT reaches +0.059610, a delta of -0.122470. PTC's mean is 0.008690 worse than PT's. Adding corpus
donors in this PTC implementation does not establish an advantage over PT. It also changes audition cost and selection, so this is not
a clean causal test of corpus coverage.

Case 6 illustrates the risk: PTC improves by 0.097750 on the second seed, but loses by 0.449185 on the official seed. An encouraging
single endpoint did not predict its two-seed case mean. Case 9 also changes sign between seeds. Keep both outcomes in the comparison.

## What the new data establishes about donor coverage

| Test | Measured result | Supported interpretation |
|---|---|---|
| Equal-burst start probes | Corpus and nearby donors expose useful starts | Coverage merits whole-policy testing; probe starts differ from N's actual screen |
| Unprotected SH2 | Eight-case loss +0.055054 | Strong development result, with a large case-6 basin loss and expensive initialization |
| Protected PT | Eight cases, two seeds; -0.074566 | A completed policy can gain while retaining some native starts |
| PTC / PTC2 | Different corpus sizes and costs | No isolated corpus component effect; keep matched cohorts explicit |

Recomparing the already completed SH2 endpoints with the new exact-449 official-seed controls gives **-0.146562**, with five better cases
and every one-case omission negative. The earlier -0.198538 used older N controls with a different repeat scheme. Both are dated
development comparisons; the updated control reduces the claimed gain. SH2 was not rerun alongside the new controls. [S2, S5]

<!-- page -->

## PTC2: complete first seed, incomplete replication

PTC2 keeps eight native starts and auditions 96 nearby donors plus 64 donors selected from 4,096 corpus designs. Its 160-to-48 audition
targets 1,800 scored seconds. This uses larger rungs than PTC. The official-seed eight-case comparison is now complete. [S3, S4]

| Case | Exact 449 | PTC2 | PTC2 minus 449 |
|---|---:|---:|---:|
| 1 | +0.089896 | +0.190254 | +0.100358 |
| 2 | +0.413772 | +0.397273 | -0.016499 |
| 3 | +0.353650 | +0.159670 | -0.193981 |
| 4 | +0.245674 | -0.193577 | -0.439251 |
| 5 | +0.265638 | -0.042536 | -0.308175 |
| 6 | -0.310605 | +0.039318 | +0.349924 |
| 7 | +0.293207 | -0.038531 | -0.331739 |
| 9 | +0.261695 | +0.352282 | +0.090588 |
| Eight-case mean | +0.201616 | +0.108019 | -0.093597 |

Five case endpoints improve. Every one-case omission retains a gain: -0.156957 to -0.044218. The newly retained case-6 loss explains
the decrease from the previously reported seven-case gain. On the same eight official-seed contexts, PT averages +0.081845;
**PTC2 is 0.026174 worse than PT.** PTC2's smaller endpoint mean than PT's two-seed average cannot establish superiority.

## Retained second-seed results: four of eight cases

| Case | Exact 449 | PTC2 | PTC2 minus 449 |
|---|---:|---:|---:|
| 1 | +0.298246 | +0.189859 | -0.108387 |
| 3 | +0.316585 | +0.160831 | -0.155754 |
| 5 | +0.337336 | -0.173001 | -0.510337 |
| 9 | +0.410602 | +0.172604 | -0.237997 |

This four-case repeat subset improves by 0.253119, with all four pairs better. Cases 2/4/6/7 lack a retained second-seed PTC2 endpoint.
Do not promote this subset into an eight-case repeat result or mix unequal replication into a ranking against complete PT.

The retained repeat phase logs show both audition rungs completed: 100 steps and 1,554-1,735 seconds spent, plus screening time. Earlier
p3 records omit the early selection lines from their truncated log tail. Their endpoints are retained, but those tails cannot reconstruct
the selection phase independently. [S2, S3]

<!-- page -->

## Prospective panel: one complete pair, initially unfavorable

x1 tests exact 449 against PTC2 on four prospective topologies and two optimizer seeds. Seven of sixteen arm endpoints are retained.
Only **one of eight seed contexts** has both endpoints. A dash means no local final result at the cutoff; it does not mean failure. [S2, S3]

| Topology | Optimizer seed | Exact 449 | PTC2 | Matched delta |
|---|---:|---:|---:|---:|
| 796244237 | 20261007 | - | +0.158652 | - |
| 796244237 | 21261010 | - | - | - |
| 1251622676 | 20261007 | +0.107571 | +0.280704 | +0.173133 |
| 1251622676 | 21261010 | - | +0.328962 | - |
| 1431800903 | 20261007 | - | - | - |
| 1431800903 | 21261010 | - | +0.181070 | - |
| 2029672185 | 20261007 | - | +0.319152 | - |
| 2029672185 | 21261010 | +0.359930 | - | - |

The one completed pair loses. It is too little evidence to estimate the four-topology mean. Candidate-only values cannot be compared
with controls from another topology or optimizer seed. These topology seeds add breadth; optimizer repeats add replication.

The prospective panel was selected for confirmation beyond exposed development outcomes. It does not reproduce the organizers' private
topology distribution. PT has no arm in x1, so PTC2's prospective result cannot confirm or reject PT's generalization.

## The remaining decision checks

1. Retain all prospective endpoints and pair exact topology and optimizer seeds. Average repeats within each topology before calculating
   the four-topology mean. Account for missing or failed contexts explicitly.
2. Complete PTC2's eight-case repeat panel and MA's matched panels. Compare policies on common contexts; keep unequal subsets separate.
3. Use the recorded development bar of at least 0.02 mean improvement over exact 449, plus a negative prospective mean. This is the
   campaign's research gate, not a competition rule or a guarantee against overfitting. [S5]
4. Inspect audition cost, case-6 losses and influential cases alongside mean performance. Validate the exact chosen package and its
   resource behavior before recommending an upload. Existing A100 results do not establish H100 transfer.

Official rules rechecked October 8: best feasible loss within four scored hours, averaged across ten hidden topologies, on H100.
See [scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md) and
[submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md).
Neither win-count nor our campaign's 0.02 advancement bar is an additional competition restriction.

**No replacement recommendation is justified by this snapshot.** Complete development evidence has improved. Prospective confirmation
remains the decision-changing missing result. MA is a testable response to native-start losses, not a validated fix.

<!-- page -->

## MA: test admission by measured merit

The new MA policy gives N's **16 actual screened starts** an audition alongside 96 nearby donors and 64 target-screened corpus donors.
Its first rung refines 176 starts for 40 steps; the second retains all 16 native starts plus 48 others for another 40 steps. [S3, S4]

MA then admits the best 16 by reached merit, guaranteeing at least four native starts. The remaining twelve slots compete by merit.
Admitted positions use each start's best visited point; the main loop resets Adam moments. The elapsed-time target is 1,800 scored
seconds, checked between batches. It is not a preemptive hard limit on a batch.

This tests whether native admission by measured merit improves over protecting eight fixed native slots. It still changes allocation and
trajectory state. No MA final endpoint is locally retained, so neither preservation nor overall performance has been established.

## Exact-449 repeats revise the noise assumption

![Exact 449 seed repeat endpoints](../../run_data/overview-20261008-morning/exact449-repeats.png)

The largest absolute two-seed endpoint differences are case 1: **0.208350**, case 7: **0.194255**, case 9: **0.148907**, and case 6:
**0.132346**. Cases 2 and 4 differ by less than 0.004. The mean control loss is +0.201616 on official seeds and +0.242304 on second seeds.

The earlier claim that N repeats differ by at most 0.02 described the original replay sample. It does not hold for this new exact-449
panel. These observed differences combine optimizer seed and actual timing or allocation effects; they do not isolate a pure variance
parameter. Larger spread makes seed matching and complete replication more important. [S2, S6]

The same lesson applies to native protection. A retained start is not a retained full trajectory. The audition spends scored time and can
alter subsequent schedules. Native-start counts and screening merit are implementation facts; full matched endpoints determine the
policy effect. The goal remains mean feasible endpoint loss, with losses and spread reported as risk diagnostics.

<!-- page -->

## Retention and campaign accounting

These counts describe local final endpoint records at 07:18 Berlin. Recorded launch plans do not establish current scheduler state. [S2, S3]

| Wave | Fixed comparison | Planned arms | Local finals |
|---|---|---:|---:|
| s1 | Unprotected SH, eight cases, official seed | 8 | 8 |
| s2 | Unprotected SH2, eight cases, official seed | 8 | 8 |
| p1 | Exact 449 / PT / PTC, cases 3/5/6/9, two seeds | 24 | 24 |
| p2 | Exact 449 / PT, cases 1/2/4/7, two seeds | 16 | 16 |
| p3 | PTC2, eight cases, official seed | 8 | 8 |
| x1 | PTC2 repeats (8); prospective 449 / PTC2 (16) | 24 | 11 |
| p4 | MA, eight cases, official seed | 8 | 0 |
| x2 | MA repeats (8); prospective MA (8) | 16 | 0 |

The 75 policy endpoints comprise 16 SH/SH2, 40 p1/p2, eight p3 and eleven x1 arms. The other 45 recent endpoints comprise 32 N/loose/
sqzloose replays, eight layout arms, four restart portfolios and one NLS confirmation. The increase since 01:03 is 48 retained records.

STATUS's last launch note records x2 at approximately 05:15 Berlin. Its plan uses freeing lanes and reuses the matching prospective 449
controls from x1. The recorded remaining-work end time is approximately **11:15 Berlin on October 8**, conditional on starts, runtime
and successful retention. This is a dated estimate, not a live completion claim.

## What this report verified

- The normalized recent inventory has unique result hashes. All 75 policy result hashes match terminal receipts marked `COMPLETED`,
  exit `0:0`. Curves improve monotonically, match feasible endpoint summaries and stay within the stated budget, allowing timestamp
  rounding. These checks validate retained summaries and receipts; they do not reconstruct missing full Objective arrays.
- Current 449 ZIP, source and requirements hashes match `submissions/current/manifest.json`. PT/PTC/PTC2/MA ZIP hashes match their
  local build manifests. Campaign plans retain source fingerprints. Package identity does not establish a new official score.
- Exact topology and optimizer seeds bind each paired comparison. Report scripts make zero Objective calls. No cloud resource,
  portal action or submission change was performed.

The frozen normalized data, raw input hashes, figures and reproduction scripts are in `run_data/overview-20261008-morning/`. This report
preserves the previous 01:03 PDF and its sources. The living paper and dated campaign notes retain their own cutoffs; STATUS is the
operational entry point. [S1-S3, S7]

<!-- page -->

## Official position and the work with Claude

| Public round | Our mean loss | Our rank | Participants |
|---|---:|---:|---:|
| Round 1 | +0.885837374 | 31 | 43 |
| Round 2 | +0.178575800 | 10 | 60 |
| Round 3 | +0.179214134 | 17 | 67 |

The latest retained official result remains Round 3. Our mean trails rank 10 by 0.243293 and the winner by 0.719515 on common cases;
every one-case omission preserves both deficits. The new A100 development means cannot predict an official rank. [S8]

Claude's October 6-7 work focused on the competitive gap, physical diagnostics and saved best vectors. The new results strengthen
the basin-selection direction while correcting optimistic early readings. [S6, S9]

| Explanation tested | Current evidence |
|---|---|
| Throughput explains the gap | Winner: far fewer value calls; rank 2: roughly our count. Throughput alone is insufficient. |
| Unfreeze coordinates | Loose/sqzloose lose by 0.064/0.052 on eight cases. Four-case gains did not persist. |
| Recover squeezing | Detector-angle diagnostics contradict the case-5/9 squeezing explanation. |
| Polish endpoints | Tested curvature moves gain at most 0.005; coordinate/routing scans at most 0.0096. |
| Improve basin access | PT gains 0.075 on the full paired panel. Prospective confirmation is unresolved. |

G2's 60-minute screens used compressed N schedules, reset moments and differing states; native four-hour geometry remains unresolved.
Donor probes used different starts from N's actual screen, so they do not prove N discarded their winners. Preserve both limitations.

## Source map and exact submission identity

| Source | Local evidence or current primary reference |
|---|---|
| S1 | `submissions/current/manifest.json`; clean build and upload receipt; `STATUS.md` |
| S2 | Frozen summary, pair paths, CSV and hashes: `run_data/overview-20261008-morning/` |
| S3 | Policy raw receipts; `run_data/protected-20261007/stage{,-p2,-p3,-p4,-x1,-x2}/` |
| S4 | `lab/submission_clean/variants.py`; frozen policy build manifests and ZIPs |
| S5 | `docs/research/2026-10-07-basin-starts.md`; previous report's frozen controls |
| S6-S9 | Strategic review, geometry findings, Round 3 review; `research_artifact/catalog/README.md` |

449 ZIP SHA-256: `083b0acb5011209230e423fff29a2a1da8c2b0cf0b2d415f9942bebab872b6b6`. The user uploaded it October 7 at 18:24 Berlin;
the last retained portal status was `Submitting`. Its first 1,040 screen evaluations match original N366; later timing-driven divergence
prevents a whole-run bitwise-equivalence claim. Official Round 3 used an organizer-repaired N whose exact executed module is unavailable.
