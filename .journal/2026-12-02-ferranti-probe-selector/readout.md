# Ferranti full-grid probe selector readout

All three jobs completed on December 2, 2026 between 17:33 and 17:50 Berlin. The recovered Slurm records match the original submission IDs and frozen script and source checksums. The result SHA-256 values match the terminal records and recovery outcomes. Each case used one H100 and matched its frozen topology and optimizer seeds. Each policy retained 16 of the same 128 starts, with 12 protected choices shared across policies.

Best feasible loss through step 300. Lower is better.

| Case | Slurm job | Audition | Diverse | Learned |
|---|---:|---:|---:|---:|
| f4-c1 | 527811 | +0.211421 | +0.160633 | +0.176359 |
| f4-c2 | 527812 | +0.436486 | +0.439669 | +0.439265 |
| f4-c3 | 527813 | −0.396712 | −0.375835 | −0.391254 |

The learned selector beat audition on one of three cases. Its mean paired difference was −0.008942 versus audition and −0.000032 versus diverse. The prespecified gate required at least two wins against audition and lower means versus both baselines. The pilot did not advance. This screen measured best feasible loss through step 300. Endpoint power routing and four-hour performance remain unmeasured.

See [protocol](protocol.md) for the frozen decision rule. Each case folder contains the submission ledger, recovery outcome, terminal record, result, runtime metadata, Slurm logs, and original observer timeout outcome.
