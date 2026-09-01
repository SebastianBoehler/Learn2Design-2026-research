# EXP-076 terminal setup failure

Date: 2026-09-01
Decision: `stop_without_scientific_gate`

## Outcome

EXP-076 passed its local zero-evaluation source/evaluator authority audit and its
live resource/cost gate. Exact secure H100 pod `rxlvjubymkvjsy`, named
`learn2design-exp076-naadam-h100sxm-20260901`, was then created. The first
detached task failed while installing the frozen Python packages, before the
remote runtime probe or any Objective evaluation.

The resilient task wrapper fetched and exact-hashed the durable failure row
before cleanup. The campaign ledger has an empty scientific `result_manifest`,
so EXP-076 provides no loss, throughput, reset, repeat, or population-size
evidence. Stage A and conditional Stage B are unevaluated.

## Proven identity and lifecycle facts

- campaign source fingerprint:
  `5930d8c63519a44190a04c6dcff25fca13985ceb451681784bce04f7d4c92a23`
- local evaluator fingerprint:
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`
- official NAAdam source SHA-256:
  `4e999e7a27cec91ff8df0fd18b3ad61dbe17ca4a95ed7dcdadae5013ce032599`
- public recipe SHA-256:
  `9a2f876e14ffff21b7e6a69bceb1abca43a5bd6f300a4b3445c198605d7307de`
- submission-48 source SHA-256:
  `97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`
- pod creation: `2026-09-01T19:03:20.072534+00:00`
- provider termination deadline: `2026-09-01T20:38:20.072534+00:00`
- exact cleanup confirmation: `2026-09-01T19:06:21.952255+00:00`
- durable setup failure: 1,088 bytes, SHA-256
  `cbae88122b6b8af0135067f729c74fdc858c7c470dd12752b7cb7394aba9de1c`
- terminal campaign ledger SHA-256:
  `5dafa92381b2b5152b4ff50d9588151084f0a790dcb8575702ded10c2e8f2e64`

The terminal ledger records exact pod cleanup as confirmed. Its launch-gate
balance was `$16.7379524996`, above the frozen `$4` floor. No post-cleanup
provider snapshot or isolated campaign invoice was archived, so the frozen
artifact makes no current-resource or exact billed-cost claim.

## Setup failure diagnosis

The exact failed command requested:

```text
jax[cuda13]==0.9.0.1 dfbench[cuda13]==0.3.3 optax==0.2.8
differometor==0.0.5 h5py==3.16.0 numpy==2.4.6
```

The traceback shows the setup runner executing from Python 3.10. The runner
creates `/opt/l2d-exp076` with `sys.executable` when that environment does not
already exist. Official [PyPI metadata for JAX
0.9.0.1](https://pypi.org/project/jax/0.9.0.1/) requires Python 3.11 or newer.

This makes Python-version incompatibility the leading explanation for the
resolver failure. It is not uniquely proven from the frozen row: the row does
not record whether the target environment was newly created, its interpreter
version, pip stdout/stderr, resolver report, pip/index configuration, network
state, disk state, or wheel-selection diagnostics. Another install-resolution
failure therefore cannot be excluded.

## What was not observed

The install failed before EXP-076 could bind remote GPU UUID/model, driver,
CUDA, JAX/XLA backend, OS/CPU/RAM, installed package hashes, or remote evaluator
fingerprint. No RNG path, compilation curve, evaluation curve, strict clock,
reset event, noisy trajectory, or nondeterministic kernel was exercised.
Consequently:

- the public NAAdam recipe was not reproduced;
- reset-NAAdam was not compared with plain NAAdam;
- p2, p4, and p8 were not run;
- EXP-075's parallel-8 decision is unchanged;
- no Codabench or submission action is supported.

## Retry prerequisite

The frozen preregistration forbids automatic relaunch. A separately authorized,
source-frozen retry must use Python 3.11 or newer and persist, before package
installation, the base and target interpreter versions, pip version, supported
wheel tags, index configuration, and free disk. The installer must preserve pip
stdout/stderr and a resolver report on failure. Only after installation may the
existing zero-evaluation runtime/evaluator probe clear scientific execution.

No Codabench, submission, W&B, latenttrace, or frozen historical campaign bytes
were modified.
