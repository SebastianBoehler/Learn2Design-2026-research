# October10: MAL5 completes panel8, with a small lead over MAL4

Observed **04:47 CEST (Berlin), October10,2026**. All eight panel8 MAL5 endpoints
now have completed matching MAL4 and exact449 controls. MAL5 improves the
equal-topology mean over MAL4 by **−0.0206646717**, with **6/8 better**. The
gain reverses when one influential topology is omitted. Keep MAL4 as the
recommendation until the remaining primary comparisons resolve; submission449
remains current. This is promising complete-policy evidence, not a stable ranking.

Two new matched MAL5-versus-v4 wins also bring that primary comparison to
**7/16**, mean **−0.0944902276**, **5/7 better**, with nine pairs incomplete.
The [five-pair cutoff](2026-10-10-mal5-five-pairs.md) had mean+0.0076939158.
The two added v4 controls are the same two cases where v4 previously lost badly
to MAL4. A strong gain over those controls is distinct from a gain over MAL4.

## Complete panel8 policy comparison

All eight contexts are fresh panel8, optimizer seed **20261014**, with14,400
scored seconds per arm. Lower feasible endpoint loss is better. Each topology
has one seed and equal weight. All24 endpoints validate; zero missing or failed
arms in this direct three-policy comparison. These are original worker endpoints,
with no retry selection or loss imputation.

| Topology | MAL5 job | MAL4 job | Exact449 job | MAL5−MAL4 | MAL5−449 |
|---|---:|---:|---:|---:|---:|
| 1034181845 | 2951792 | 2951691 | 2951683 | −0.2038825088 | −0.1709158650 |
| 1171731913 | 2951793 | 2951692 | 2951684 | +0.3555178439 | +0.0991212641 |
| 1454940269 | 2951794 | 2951693 | 2951685 | −0.0404633613 | −0.0232693639 |
| 1562310386 | 2951795 | 2951694 | 2951686 | −0.0683139205 | −0.1586875184 |
| 1649665822 | 2951796 | 2951695 | 2951687 | −0.0088455612 | −0.1900828122 |
| 1733771593 | 2951797 | 2951696 | 2951688 | −0.2747769870 | −0.5280691564 |
| 321114008 | 2951802 | 2951697 | 2951689 | +0.1032386636 | −0.5285845356 |
| 375474331 | 2951803 | 2951699 | 2951690 | −0.0277915424 | −0.0495338481 |

MAL5−MAL4 one-topology-omission means span **−0.0744050311 to+0.0156370876**.
Removing T1733771593 reverses the mean. T1171731913 contributes a large loss,
so six wins do not imply a large aggregate advantage or reliable repeatability.

Against exact449, MAL5 gains **−0.1937527294**, **7/8 better**; all omission
means remain negative (−0.2355918714 to−0.1459196143). Matching MAL4−449 gains
−0.1730880577,6/8better, as already reported. This direct MAL5−MAL4 contrast is
secondary to the planned MAL5−v4 comparison and changes both the library and
search policy. It does not isolate either component or predict hidden/H100 rank.

## New primary pairs and search summaries

T321114008: MAL5−v4 **−0.2789196766** (−0.3787229615 versus−0.0998032849).
MAL5 records five extra batches, corpus704, three completed rungs and3612seconds
spent. V4 records corpus64, three rungs and1699seconds. Their rounded best audition
merits are0.475 and0.480. The feasible curves first record loss≤0.35 at3794.34
and1906.17seconds. MAL5 recovers much of v4's loss, but still loses+0.1032386636
to MAL4 on this same topology/seed. Its final best arrives14392.326208seconds.

T375474331: MAL5−v4 **−0.4209814954** (−0.3979728700 versus+0.0230086255).
MAL5 records one extra batch, corpus192, three rungs and2238seconds spent,
versus v4's1768seconds. Best audition merit improves from0.426 to−0.011;
the curves first record loss≤0.35 at2237.66 versus4220.65seconds. This is consistent
with finding a better start at modest extra cost, but lacks full candidate-batch
history and an isolated intervention. MAL5 also beats MAL4 here by−0.0277915424.
Its final best arrives14312.062448seconds. Do not infer that expanded search is
universally beneficial, or that a finite-pool miss establishes physical impossibility.

All seven completed primary pairs have negative one-topology-omission means
(−0.1368138109 to−0.0400750163), but remain availability-selected: **six completed
panel8 MAL5 endpoints await v4 replacements**, and **three panel9 MAL5 workers
still run**. The primary v4-versus-MAL4 library contrast remains2/8, with six failed
original v4 arms awaiting replacements. Keep that missingness explicit.

## Source identities and receipts

Frozen campaign source SHA256:
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
MAL5 module:
`c9ed5fc8d0711efab589ecd9fe09bd16c0eb8c490119d6c8d4a48d2e2bb03129`.
MAL4/v4 module:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
MAL4 v3 library:
`23dc809717e1d1e475b4818de46ca09104e6eaddefeee7ebcf2094e5085c24f7`.
V4 library:
`5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.
Exact449 module:
`f9838fc7b3eaa50823b6dffdb8c25a7c7c19f757b87991cf9559dbb5d8dc22fa`.

Full per-arm topology/optimizer/source/script/result identities, endpoints, traces,
accounting closures and all42 source hashes are retained in
`.journal/claude-continuation-20261009/x15-mal5-panel8-complete-20261010T024728582403Z.json`.
MAL5 raw tasks: `run_data/policies-20261007/raw/r3diag-x15-20261009/tasks/`;
matching MAL4/449/v4 tasks: the adjacent `r3diag-x14-20261009/tasks/` directory.
New jobs2951802/2951803 completed0:0 at04:44:42/04:46:19 on cn221/cn208.
Their known controller failures remain explicit; separate observer accounting
closures and full seed/source/budget/feasible-curve checks pass. All71 completed
original four-hour scientific endpoints validate, including14 observer closures.
No ordinary terminal receipt or controller success was synthesized.

## Remaining jobs

Original95: **74 complete,7 running,14 worker failures,none queued**. Three MAL5,
two eight-hour diagnostics and two twelve-hour harvests run. All14 replacements
and the CPU-only manager run. Seven active protected originals exclude cn213;
all replacement admission receipts and previous durable receipts are unchanged.
Known controller timeouts remain19; five affected workers still run, including
both diagnostics. No new worker/controller failure or replacement endpoint.

Estimated results, **October10 Berlin time**, from actual starts plus startup
allowance: three MAL5 **04:56–05:00**, eleven v4 replacements **05:19–06:38**,
three449 replacements **06:36–06:43**, diagnostics around **09:05**, harvests
**13:14–13:19**. Long scientific results remain separate from four-hour aggregates
and official-budget qualification. No scheduler mutation, upload or push occurred.
