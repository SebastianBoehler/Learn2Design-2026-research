# Short deterministic replay diagnostic

Ferranti 528723 and Leonardo 65980394 completed with exit 0:0. Aggregate, child trace and checkpoint identities verified. Both GPUs replayed the same 16 audition rows from the Ferranti f4-c1 checkpoint. Within each one-GPU allocation, default and deterministic XLA processes each repeated 32 updates.

Default-mode gradients already differed at step 50, before any optimizer update. Logits first differed at step 51. The largest feasible loss differences were 0.017764 on Ferranti H100 and 0.043659 on Leonardo A100. Ferranti had one feasibility disagreement. Neither default mode passed the 0.001 limit. The deterministic traces were bitwise identical within each repeat pair for all logged gradients, with zero logit and feasible loss differences and zero feasibility mismatches on both GPUs.

Deterministic and default process timings include their own cold compilation and execution. They do not measure warm throughput. The matched short repeat isolates amplification of a first-gradient discrepancy and qualifies deterministic mode for a separate 250-update confirmation. It does not validate the original shortlist or establish a wall-clock policy gain.

[Both verified readouts](replay-trace-readout.json) · [Frozen replay protocol](replay-protocol.md)
