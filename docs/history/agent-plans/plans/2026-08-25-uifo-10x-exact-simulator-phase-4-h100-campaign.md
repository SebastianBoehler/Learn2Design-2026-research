# UIFO 10x Exact Simulator — Phase 4: H100 orchestration and sealed transfer

**Parent plan:** [2026-08-25-uifo-10x-exact-simulator.md](2026-08-25-uifo-10x-exact-simulator.md)

### Task 10: Add exact one-pod orchestration and pass all local gates

**Files:**
- Create: `lab/simulator_fast/orchestrate.py`
- Create: `lab/tests/test_simulator_fast_orchestrate.py`

**Interfaces:**
- Produces: `preflight()`, `dry_run_manifest()`, `create_exact_pod()`, `stop_and_delete_exact()`, `sync_and_verify_tree()`.
- Consumes: existing `lab.campaigns.resources.stop_and_verify_exact`, exact `runpodctl` JSON, SSH/rsync seams, source fingerprint.

- [ ] **Step 1: Write failing exact-resource dry-run tests**

```python
from lab.simulator_fast.orchestrate import CampaignSpec, dry_run_manifest


def test_dry_run_freezes_exact_h100_campaign() -> None:
    spec = CampaignSpec.default()
    manifest = dry_run_manifest(spec)
    assert manifest["pod_name"] == "learn2design-uifo-fast-cudss-20260825"
    assert manifest["gpu_id"] == "NVIDIA H100 80GB HBM3"
    assert manifest["gpu_count"] == 1
    assert manifest["image"] == "nvidia/cuda:13.0.2-devel-ubuntu22.04"
    assert manifest["maximum_minutes"] == 90
    assert manifest["transfer_seeds"] == list(range(201, 211))
```

- [ ] **Step 2: Implement fail-closed preflight and dry-run manifest**

Require balance to preserve a $4 floor at the live secure-cloud H100 rate plus 15% margin, no running pods, exact GPU availability, the pinned image, source identity, clean result directory, and passing platform-independent commands. Dry run emits commands and hashes without creating resources.

- [ ] **Step 3: Implement custom-image SSH bootstrap**

Use `nvidia/cuda:13.0.2-devel-ubuntu22.04` with an explicit container command that installs `openssh-server`, writes the injected `PUBLIC_KEY` to `/root/.ssh/authorized_keys`, disables password login, and runs `/usr/sbin/sshd -D`. Provider auto-termination is 90 minutes; a local exact-ID delete watchdog is armed for 85 minutes immediately after creation.

- [ ] **Step 4: Implement remote environment setup and stage ordering**

Install `curl`, `git`, `rsync`, `cmake`, `ninja-build`, and `build-essential` with
APT; install `uv==0.9.5`; create `/workspace/l2d-venv` with managed CPython
3.12; and install `lab/simulator_fast/cuda13-requirements.txt` plus the project
in editable mode. Stages are: environment identity, native build, synthetic
forward/gradient tests, development fixture parity, development decision
parity, source freeze, sealed transfer benchmark, trace capture, manifest
creation. A failed stage prevents every later stage.

- [ ] **Step 5: Implement sync, hash verification, and exact deletion**

Rsync the complete remote result tree, compare a sorted SHA-256 manifest byte-for-byte, record provider metadata and settled balance, delete the exact pod ID, and confirm it is absent from `runpodctl pod list`. Cleanup runs in `finally` after any recorded pod ID.

- [ ] **Step 6: Run all platform-independent focused tests**

Run:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' \
  lab/tests/test_simulator_fast_protocol.py \
  lab/tests/test_simulator_fast_parity.py \
  lab/tests/test_simulator_fast_pattern.py \
  lab/tests/test_simulator_fast_fixture.py \
  lab/tests/test_simulator_fast_ffi.py \
  lab/tests/test_simulator_fast_problem.py \
  lab/tests/test_simulator_fast_benchmark.py \
  lab/tests/test_simulator_fast_orchestrate.py
```

Expected: all platform-independent tests PASS and CUDA-only tests SKIP with the explicit `CUDA test` reason.

- [ ] **Step 7: Run a deployment-faithful container smoke, then dry-run and source freeze**

Run:

```bash
docker run --rm --platform linux/amd64 \
  nvidia/cuda:13.0.2-devel-ubuntu22.04 \
  bash -lc 'grep -q "Ubuntu 22.04" /etc/os-release && test -x /usr/local/cuda/bin/nvcc'
.venv/bin/python -m lab.simulator_fast.orchestrate --dry-run
```

Expected: the exact evaluator-compatible base image passes without GPU access;
then the accepted manifest records no provider mutation, the exact
image/GPU/deadline, source SHA-256, fixture SHA-256, commands, estimated maximum
cost, and preserved $4 floor.

- [ ] **Step 8: Commit the orchestrator only after dry-run acceptance**

```bash
git add lab/simulator_fast/orchestrate.py lab/tests/test_simulator_fast_orchestrate.py
git commit -m "feat(simulator-fast): seal exact H100 benchmark"
```

### Task 11: Execute the authorized H100 correctness and transfer benchmark

**Files:**
- Generate ignored raw data: `run_data/simulator_fast_10x/preregistration.json`
- Generate ignored raw data: `run_data/simulator_fast_10x/raw/`
- Generate ignored report: `run_data/simulator_fast_10x/gate_report.json`
- Create after closure: `research_artifact/evidence/reports/uifo_10x_exact_accelerator_2026-08-25.md`

**Interfaces:**
- Produces: hash-verified raw bundle, parity report, transfer speed gate, lifecycle/cost record, technical report.
- Consumes: the frozen source commit and Task 10 dry-run manifest.

- [ ] **Step 1: Recheck the live paid gate immediately before launch**

Run: `runpodctl user -o json`, `runpodctl pod list -o json`, and `runpodctl gpu list --include-unavailable -o json`.

Expected: no running pods; exact H100 offer available; balance covers the 90-minute ceiling plus 15% margin while preserving $4.

- [ ] **Step 2: Launch only through the sealed orchestrator**

Run: `.venv/bin/python -m lab.simulator_fast.orchestrate --run`

Expected first accepted evidence: exact pod ID/name/image/GPU/rate and both automatic cleanup mechanisms armed.

- [ ] **Step 3: Require synthetic native correctness before UIFO execution**

Run remotely through the orchestrator: the complete `test_simulator_fast_ffi.py` file.

Expected: forward vector, multi-RHS, implicit gradient, complex128 dtype, and shape rejection tests PASS. Any failure stops the transfer stage.

- [ ] **Step 4: Require all development parity and decisions on the frozen source**

Run development seeds 42, 180, and 181 over every frozen point and the 32-step
decision gate. The deployed tree must match the preregistered source hash. Any
failure closes this campaign as rejected; code or threshold changes require a
new local checkpoint and separate approval before another paid launch.

- [ ] **Step 5: Run sealed transfer seeds exactly once**

Run topology seeds 201-210 without code or threshold changes. Execute parity first, then reference/candidate timings and batch-1 traces. A transfer failure is final evidence for this design; do not tune and rerun the same transfer seed.

- [ ] **Step 6: Synchronize and verify before deletion**

Require all raw JSON, logs, native binary hash, source manifest, fixture manifest, reference/candidate traces, environment identity, and transfer report locally. Verify the complete remote manifest.

- [ ] **Step 7: Delete and verify the exact pod**

The orchestrator deletes the exact ID in `finally`. Independently run `runpodctl pod list -o json` and confirm the benchmark pod is absent. Record settled balance delta; do not touch unrelated stopped storage or volumes.

- [ ] **Step 8: Write the evidence report without overstating the result**

The report leads with one of three outcomes: accepted 10x exact transfer, parity rejection, or performance rejection. It includes per-topology raw speedups, geometric mean/minimum, all parity maxima, trace attribution, environment caveats, hashes, cost, and the next authorized decision. Kernel-only speed is never presented as end-to-end acceptance.

- [ ] **Step 9: Run repository verification**

Run focused simulator-fast tests, `make test`, the standalone artifact validator, and `git diff --check`. If unrelated existing work prevents `make audit`, report the exact failing stage rather than changing unrelated files.

- [ ] **Step 10: Commit the closed evidence checkpoint**

```bash
git add research_artifact/evidence/reports/uifo_10x_exact_accelerator_2026-08-25.md
git commit -m "docs(research): report exact simulator accelerator gate"
```

Do not add ignored raw data to Git; cite its SHA-256 manifest from the tracked report.
