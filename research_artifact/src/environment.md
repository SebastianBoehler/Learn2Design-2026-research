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

## EXP-075 bound runtime

EXP-075 prospectively recorded one exact secure A100-SXM4-80GB runtime rather
than inferring it from package pins. Its runtime fingerprint is
`6cd4654201384559bad6f5d22366cd0dcb8cb4ca6d540b94a0bf97d5bb95fa95` and
evaluator fingerprint is
`96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.
The zero-evaluation probe records CPython 3.11.10, driver 580.126.16, GPU UUID,
JAX/CUDA platform, resolved distributions and normalized RECORD/METADATA hashes,
evaluator sources, determinism-sensitive environment, and all task base/fork
identities. The same-state repeat still varied materially; the fingerprints bind
the observed scope but do not promise bitwise GPU determinism.

## EXP-076 unbound remote runtime

EXP-076's local evaluator fingerprint was
`96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`,
but dependency installation failed before the remote probe. The setup traceback
shows Python 3.10 while the pinned JAX 0.9.0.1 requires Python 3.11 or newer.
Because target-venv identity and pip resolver output are missing, this is the
leading setup explanation rather than a uniquely proven cause. No remote GPU,
driver, CUDA, JAX/XLA, package, or evaluator identity may be inferred.
