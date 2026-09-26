# Q development batch: complete four-hour outcomes

September 24, 2026, 16:03 Berlin observation. `QUOTA-DEV-001` ran Q at the
complete 14,400-second Objective horizon on already measured topologies 423,
425 and 426. Exact Galvani/gfh527 jobs 2912375, 2912377 and 2912379 all
completed `0:0`. Source hash:
`3013e342b961d82401eaa710dec3c66dbd9521f6b03a0e26e215f127223915ee`.
The three remote result hashes matched their validated receipts. All 475 raw
files (165,526,200 bytes) were copied to ignored local
`run_data/quota-dev/retained-20260924/arms/` and passed
`lab.quota_dev.validate.validated` locally, including source, base, clock,
feasible endpoint, acquisition, selection and retained-array checks.

| Topology | Native N | Fixed proposals U | Submission 213 S | Q | Q versus best available control |
|---|---:|---:|---:|---:|---:|
| 423 | 0.356683 | **-0.206510** | unavailable | 0.011132 | +0.217642 |
| 425 | 0.185342 | **-0.032796** | 0.000662 | 0.128569 | +0.161365 |
| 426 | **0.159484** | 0.404380 | 0.282620 | 0.388637 | +0.229153 |

Lower is better. Q's equal-case development mean is 0.176113 over these three;
fixed U's is 0.055025 and native N's is 0.233836. Q improves on N at
423/425, but loses to the strongest known full-budget control on all three.
On the two cases with an S control, Q is also worse than S by 0.116963 on
average. These are complete, matched-case comparisons, not independent
replications or an estimate of the official ten-topology mean.

The full [feasible-loss curves](../../run_data/quota-dev/retained-20260924/q_vs_controls.png)
show Q's meaningful native improvement on 423 and its limited late recovery
on 425/426. The intended origin-stratified proposal quota activated and was
validated, but did not produce a frontier endpoint in this panel. That is
evidence against promoting Q as the next submission, not against every
proposal or refinement mechanism. The queued REFINE, PORTFOLIO and DRIVE
policies test different mechanisms on 426; their mechanics pilots were still
running at this observation. Seeds 427/428 remain untouched.

## Mechanism review: September 24, after raw comparison

For each case, Q and U's retained 1,024 native screen coordinates/merits and
8,192 proposal coordinates/merits are **array-identical**. Both recorded the
same native screen warmup fallback. The proposal generator and its scored
samples did not explain their endpoint differences. Q changed admission:
four native starts plus three from each of four proposal islands, instead of
U's top-merit pool and native diverse selection. All 16 U starts remained in
Q's 1,024-point pool, but only **3, 2 and 3** of U's selected 16 starts were
actually admitted by Q on 423, 425 and 426. Q's four native starts are exactly
the first four of N's 16 native starts on each case; retaining four is not
equivalent to preserving the full native search.

| Case | U's 16 selected origins | Q/U median selected scored merit | Best feasible Q/U after 2h | Best feasible Q/U after 4h |
|---|---|---:|---:|---:|
| 423 | 16 island-0 | 3.225 / 1.926 | 0.434 / 0.120 | 0.011 / -0.207 |
| 425 | 6 island-0, 1 island-2, 9 island-3 | 4.508 / 4.258 | 0.234 / 0.243 | 0.129 / -0.033 |
| 426 | 16 island-0 | 4.949 / 2.466 | 0.408 / 0.407 | 0.389 / 0.404 |

All Q-selected starts were feasible. The median merit is their actual scored
admission value, not a prediction of four-hour value. On 423/425 Q displaced
many of U's low-loss starts and lost U's late gains. On 426 this broadened the
U-only basin slightly, but did not recover the much better native 16-chain
outcome (0.159). The 425 ordering even reverses between two and four hours:
Q is marginally ahead at two hours, then falls behind. Thus neither a low
starting merit nor a two-hour score alone explains the final ranking.

This supports a policy-level conclusion: a **fixed origin quota at admission**
is not a reliable hedge against proposal concentration in this development
panel. The source changes the admission hook, and acquisition was identical;
Q's 423 main search began 68 seconds later than U while Q425/426 began about
10 seconds earlier. Runtime differences and one optimizer seed per case leave
the exact chain-level cause uncertain. The retained sparse trajectories do not
prove which omitted start would have yielded each final optimum, or whether
native/proposal interactions after selection mattered. No code defect or unique
warmup failure was found in this review.

Update the next decision: compare a method to the **best available control on
each case**, and test whether added source diversity earns its time/chain cost.
REFINE probes actual continuation value but 32 updates may still miss late
escapes; PORTFOLIO protects source slots longer but spends only eight on native
search; DRIVE keeps all 16 native starts and isolates physical profiling. Their
already-queued full arms are the appropriate next evidence, not a reason to
promote Q or spend untouched cases on it now.
