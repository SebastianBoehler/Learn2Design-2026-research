# EXP-085R interim parallel profile

September 5, 12:24 CEST: exact Galvani job2847791 remains running under
gfh527/gehler. Two of eight required cells are complete and independently
validated. This is an incomplete diagnostic, with no promotion decision.

Source: `93441757c26defd4375226751c7c17be276f2f6a52aeca1b448c473514e9e41b`.
Local evidence: `run_data/exp085/exp085-profile-20260905-115302-93441757/`.
`first-two-rows-validation.json` reconstructs counts and feasible minima from
the complete raw traces using `lab.experiments.exp085.analysis.validate`.
Both raw files match the remote SHA256 values below. The runtime identity and
mandatory parent GPU-context absence gate pass for both rows.

| Topology | Chains | Evaluations | Steps per chain | Evaluations/s | Best feasible loss | Warmup seconds |
|---|---:|---:|---:|---:|---:|---:|
| 350 | 1 | 1320 | 1320 | 2.7497 | 0.9238479445 | 74.5987 |
| 350 | 2 | 2102 | 1051 | 4.3779 | 3.8955712975 | 103.1747 |

Each row has 480 scored seconds. Two chains provide about59% more total
evaluations but20% fewer steps per chain. The worse two-chain loss on this
single topology does not select a configuration or resolve the four-hour
question. The n1 arm uses the same portfolio implementation; it is not the
byte-identical submitted control. The future full comparison retains that
exact control and the existing20%/60% reset schedule.

Raw SHA256:

- `exp085-t350-n1.json`: `bbfe2a1924c10ec61c0dc7cc8130c4d1d266d5d66c753b954f788cecaf8bd598`
- `exp085-t350-n2.json`: `6111e0c982b355f4f6db5206806c8fdebe348e16e222c364ed8eba03736fe5ad`

At12:31, n4 also passed independent trace reconstruction, runtime/parent gates
and remote/local hash verification. It completed2964 evaluations,741 per chain,
6.17494 evaluations/s, best feasible loss4.3036249825; warmup103.2262 seconds
and total worker615.5473 seconds. Evidence: `third-row-validation.json`.
Raw `exp085-t350-n4.json` SHA256:
`4e49450519743be99384a3f5c8f3e91a52e38866fc15a30605225c42186caac5`.
This establishes that n4 can complete this cell after probe isolation, where
the original allocation ran out of memory. It does not establish n8 capacity
or a performance advantage. Relative to n1, throughput is2.25x while per-chain
depth is56%. The n8 worker is underway. Wait for the remaining five cells.
The allocation ends no later than13:53:32 CEST.
The cancelled original EXP085 remains a separate memory-confounded campaign.

## First topology complete

At12:44, n8 also passed independent reconstruction and remote/local hash
verification:2992 evaluations,374 per chain,6.22903 evaluations/s, best feasible
loss4.0817987295, warmup119.8222 seconds, worker632.2359 seconds.
Evidence: `fourth-row-validation.json`; raw SHA256
`28265c9b3246290e0896930ae5499d784c9b39ed1ab040963373bf620874fcd6`.

Doubling n4 to n8 adds only0.9% total evaluations while halving per-chain depth
(741 to374). This topology shows throughput saturation on this A10040GB runtime,
not a universal n8 limitation. Both n4 and n8 now complete without the original
memory failure. All parallel losses remain worse than n1 on this topology at
eight minutes. The second topology is running in reverse arm order, starting
with n8. Await it before freezing the future runtime comparison.

At12:50, topology351/n8 passed the same independent validation and remote/local
hash check:2968 evaluations,371 per chain,6.18236 evaluations/s, best feasible
loss4.0706258938, warmup121.5150 seconds, worker634.1611 seconds. Evidence:
`fifth-row-validation.json`; raw SHA256
`0a5c2fa19c2b9994841ec9061d9e3f5c16b5f21fbb97dffe8b4760c00bd6bd07`.
Five of eight cells are valid; topology351/n4 is running. The two n8 throughputs
are similar, but topology351 still lacks its scalar and n4 comparisons.

At13:03, topology351/n4 passed independent reconstruction and remote/local hash
verification:2956 evaluations,739 per chain,6.15691 evaluations/s, best feasible
loss4.1272845051, warmup102.5740 seconds, worker615.0080 seconds. Evidence:
`sixth-row-validation.json`; raw SHA256
`ed0c49aee1c665d8cbf90c8cf78787deb50e499ced9b2e700db2d4a959ac2c6e`.
The reverse-order second topology reproduces throughput saturation: n8 adds
only0.4% evaluations over n4, with371 versus739 steps per chain. Its n8 loss
is slightly lower at eight minutes, which does not resolve full-runtime quality.
Six of eight cells are valid; n2 is underway, followed by n1.
