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

The n4 worker is underway. Wait for n4/n8 and the second topology before
assessing runtime feasibility. The allocation ends no later than13:53:32 CEST.
The cancelled original EXP085 remains a separate memory-confounded campaign.
