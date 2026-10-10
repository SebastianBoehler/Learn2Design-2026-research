# October10: five MAL5 comparisons reverse the partial mean

Observed **03:47 CEST (Berlin), October10,2026**. Five of16 planned matched
MAL5-versus-MAL4-v4 comparisons are complete. MAL5's equal-topology mean is now
**+0.0076939158 worse**, despite **3/5 better**. Eleven comparisons remain incomplete.
Keep the MAL4 recommendation and submission449. This completion-selected subset
does not establish the full policy effect, library benefit or leaderboard rank.

The [three-pair cutoff](2026-10-10-mal5-three-pairs.md) gained−0.0276721173.
Two new endpoints reverse that partial mean: one small win and one larger loss.
One-topology-omission means span−0.0302454233 to+0.0295193479. Even among these five
cases, the sign depends on which topology is omitted; win count alone is inadequate.

## Matched four-hour endpoints

All five contexts belong to fresh panel9, optimizer seed **20261015**. Both policies
receive14,400 scored seconds. Lower feasible endpoint loss is better. Each topology
has one seed and equal weight; no retry endpoint selection or loss imputation is used.

| Topology | MAL5 job | V4 job | MAL5 loss | V4 loss | MAL5−v4 | Extra batches |
|---|---:|---:|---:|---:|---:|---:|
| 1032896791 | 2951791 | 2951783 | +0.2278231434 | +0.1816103144 | +0.0462128291 | 4 |
| 1760850142 | 2951798 | 2951784 | −0.3831870250 | −0.3335656569 | −0.0496213681 | 0 |
| 1768802637 | 2951799 | 2951785 | −0.6271462732 | −0.5475384604 | −0.0796078128 | 0 |
| 1963535913 | 2951800 | 2951786 | −0.0136053491 | −0.1730566212 | +0.1594512721 | 5 |
| 22491953 | 2951801 | 2951787 | −0.0564170026 | −0.0184516612 | −0.0379653414 | 5 |

Eleven primary comparisons remain incomplete: six completed panel8 MAL5 endpoints
await their running v4 replacements, and five MAL5 workers still run across
panels8/9. MAL5 has11/16 completed scientific endpoints; only five have completed
matched v4 controls. Primary v4-versus-MAL4 remains2/8, mean+0.3876741466,0/2better,
with six failed original v4 arms awaiting registered replacements.

For the two new topologies, exact449 controls are available: MAL5−449 is
−0.2993494734 and−0.0205313724, mean−0.1599404229. That separate reference has
only2/8 completed panel9 MAL5-versus449 pairs; six are missing because three
MAL5 workers run and three failed449 originals await replacements. The existing
panel9 v4-versus449 reference remains5/8, mean−0.2014566193,3/5better. Different
cohorts and controls must not substitute for the primary MAL5-versus-v4 comparison.

## Search cost and endpoint benefit

T1963535913: MAL5 records five extra batches, corpus704, three completed rungs,
3603seconds spent and best audition merit0.467. V4 records corpus64, three rungs,
1698seconds and the same rounded best merit0.467. MAL5 spends1905seconds more
without improving that summary, then loses+0.1594512721 at the endpoint. The feasible
curves first record loss≤0.35 at5200.14seconds for MAL5 and2901.09seconds for v4.

T22491953: MAL5 also records five extra batches, corpus704 and three rungs.
It spends3605seconds versus v4's1695seconds, with best merits0.398 versus0.397.
Its endpoint nevertheless wins−0.0379653414. The curves first record loss≤0.35
at3842.55 versus1883.58seconds. Both new best endpoints appear late:14308.789904
and14361.318098seconds for MAL5, respectively.

Take a step back: the two zero-extra runs both win; the three expanded-search
runs contain one win and two losses. These are descriptive branches selected by
the policy and topology, not randomized treatments. Do not conclude that extra
search always hurts or caused the small new win. The evidence supports a real
budget cost, but no consistent endpoint benefit yet. Selected slots, subsequent
optimization and allocation differences prevent isolating search duration.

MAL5 retains aggregate extra-batch counts and80 phase-log entries, not full batch
merit histories. Feasible curves establish when losses were recorded; they do
not recover missing candidate histories. A finite-pool search miss does not
establish physical impossibility. Preserve all frozen jobs and these limitations.

## Source identities and validated receipts

Frozen campaign source SHA256:
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
MAL5 module SHA256:
`c9ed5fc8d0711efab589ecd9fe09bd16c0eb8c490119d6c8d4a48d2e2bb03129`.
V4 module SHA256:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
Shared v4 library SHA256:
`5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.

Full per-arm identities, source/script/result hashes, traces and snapshot transitions:
`.journal/claude-continuation-20261009/x15-mal5-five-pairs-20261010T014718568842Z.json`.
Raw tasks: `run_data/policies-20261007/raw/r3diag-x15-20261009/tasks/`, named
`x15-{mal5,mal4v4,clean}-{topology}-20261015`. Jobs2951800/2951801 completed0:0
at03:37:52/03:39:12 on cn206/cn211. Their known controller failures remain explicit;
separate observer accounting closures and full source/seed/budget/curve checks pass.
All69 completed original four-hour science endpoints validate, including12 such
closures. No raw terminal receipt or controller success was synthesized.

## Running jobs and estimated results

Original95: **72 completed,9 running,14 worker failures,none queued**. Five MAL5
and all four long workers run. All14 replacements run with unchanged successful
CUDA admission receipts; none has an endpoint yet. CPU-only manager2952629 runs.
Nine active protected originals exclude cn213. The controller timeout count remains
17, with five affected workers still running. No new worker or controller failure.

Estimated finishes, **October10 Berlin time**, based on actual starts plus startup
allowance: five MAL5 **04:50–05:00**, eleven v4 replacements **05:19–06:38**,
three449 replacements **06:36–06:43**, two eight-hour diagnostics around **09:05**,
and two twelve-hour harvests **13:14–13:19**. All registered science jobs have started.
Long runs remain separate from four-hour performance and official-budget
qualification. No scheduler mutation, upload or push occurred.
