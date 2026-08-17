# Environment and execution specification

## Completed A100 campaign environment

- GPU: one secure NVIDIA A100-SXM4-80GB.
- Runtime family: RunPod PyTorch CUDA image recorded in execution journals.
- Core packages: JAX/JAXlib, Optax, `dfbench==0.3.2`, and
  `differometor==0.0.5`; the exact freeze is included at
  `.weco/overnight_a100/environment.freeze.txt` inside `source_snapshot.zip`.
- Persistent JAX compilation cache was disabled for paired fresh processes in the
  strict gates.
- Topology and optimizer seeds are separate fields in the later raw JSON. Arms in
  a topology pair share the same optimizer seed and base hash.
- Raw rows record clock, evaluation, feasibility, archive, reset, and source
  provenance required by their frozen validator.

## Reproduction levels

1. **Artifact validation:** requires only Python 3 standard library and the tracked
   `research_artifact/` directory.
2. **Analysis reproduction:** extract raw and source snapshots, install the pinned
   environment, and rebuild the campaign atlas.
3. **GPU rerun:** additionally requires the challenge dependencies, an A100-class
   GPU, and the original public topology generator. Exact numerical byte identity
   is not promised across GPU executions; frozen gates use declared numeric and
   mechanism tolerances.

