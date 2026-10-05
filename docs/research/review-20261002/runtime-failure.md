# October 2 allocated CUDA visibility failures

The original campaign released four exact one-GPU jobs after its infrastructure
passed on cn221. Three lanes on cn213 failed CUDA identity capture with status100
and `CUDA_ERROR_NO_DEVICE`, before context preparation or Objective evaluation.
N on cn213 passed its own qualification and began scored J2 at 10:50:15 Berlin.
This is infrastructure evidence, not SGR/NP/R2 performance evidence.

The separately frozen and explicitly approved amendment replaced `single:1`
with `none` at both srun boundaries, preserving one GPU, exact packages, seeds,
full horizons, runtime policy and own qualification gates. Slurm documents that
`none` also disables implicit per-task binding. Its fresh infrastructure job
2934135 failed with the same CUDA capture error after two allocated seconds;
manager 2934134 terminated, and neither science lane was submitted.
[Slurm srun documentation](https://slurm.schedmd.com/srun.html).

The binding-only hypothesis did not resolve this observed failure. Missing step
GPU masks prevent identifying a precise mapping, cgroup, physical-device or
CUDA-order cause. The new early visibility receipt was added to participant
workers, but infrastructure failed before a participant ran; that boundary still
lacks a pre-import visibility receipt. Do not describe the amended diagnostics
as having captured the failed infrastructure device mapping.

A further decision-changing check would capture whitelisted job/step visibility,
CPU affinity and cgroup membership *before every CUDA initialization boundary*,
then compare the allocated CUDA PCI/UUID with the exact Slurm allocation. It must
remain inside a specifically approved one-GPU diagnostic allocation, avoid other
users' processes, and make no Objective calls. At10:52 no further attempt was authorized. The user later requested both lanes;
new sources exclude cn213 and pass CUDA capture on other nodes. N continues
unchanged. [Current source-bound relaunch](relaunch.md) supersedes that operational
limit. The exact root cause remains unproven; no global ordinal override was used.

## Retained evidence

- [Independent original diagnosis](../../../run_data/review-20261002/systems/cuda-failure-diagnosis.json).
- [Independent amendment review](../../../run_data/review-20261002/systems/binding-amendment-two-review.json).
- [Original failure inventory: 69 files](../../../run_data/october2-20261002/failure-retention/hashes.json).
- [Amendment inventory: 22 files](../../../run_data/october2-20261002/replacement-retention/hashes.json).
- [Exact amendment terminal accounting](../../../run_data/october2-20261002/observations/replacement-initial.json).
- [Actual start and current original accounting](../../../run_data/october2-20261002/observations/current.json).

Original failures used 22 GPU-seconds; original infrastructure used10; amendment
infrastructure used2. Failed managers were CPU only. No released job was cancelled,
no frozen source was overwritten, no horizon shortened, and no further resource
was automatically submitted.
