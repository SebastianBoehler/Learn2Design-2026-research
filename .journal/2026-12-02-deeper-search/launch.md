# December 2 deeper-start campaign

[Protocol](protocol.md) · [Local positive-control fit](response-fit-protocol.md)

| Cluster | Case | Infrastructure smoke | Science job | State at 22:58 Berlin |
|---|---|---|---|---|
| Ferranti | f4-c1 | 528715, verified H100 | 528717 | Running since 22:55:41 |
| Galvani | f4-c2 | 3190747, verified A100 | 3190769 | Pending on priority, estimated 23:48:49 start |
| Leonardo | f4-c3 | Existing allocation and hash-checked deployment | 65979028 | Running since 22:56:33 |

The three science task ledgers and immutable identity receipts are in the cluster and case directories beside their staged specs. Each allocation is one GPU for up to one hour. All 104 focused controller tests passed. The local worker passed checks for protected slots, a deliberate ranking disagreement, feasibility accounting and exact checkpoint serialization. Pinned deployed refiner, donor-library and fast-evaluator hashes matched the prior Ferranti audition dependencies across the three clusters.

Leonardo’s existing DX1 and GM1 jobs were left in place. The scheduled panel readout is December 3 at 00:55 Berlin. If a timeout disconnects the observer, identify and recover the same Slurm job from its durable receipts. Measure the complete three-case panel before applying the gate.
