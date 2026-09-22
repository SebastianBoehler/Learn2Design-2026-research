# Competition constraints and the available design space

Audited September 22, 2026 against official upstream commit
`53c672eca12dc36ef8e3ada91fed802ab4325bab`, plus this checkout's contracts.
This is a navigation/interpretation note, not a new competition rule or launch
authorization. Resolve future changes against the current official contract.

## Sources and precedence

- [Official submission rules at the audited commit](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/submission.md).
- [Official scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/scoring.md).
- [Official Objective reference](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/dfbench/Objective-API-Reference.md).

The local scoring and Objective-reference files match those upstream bytes.
Local submission rules omit newer local-validator and representative H100 batch
benchmark sections; use the pinned upstream sections for those details. No
optimizer or public-interface restriction was inferred from their omission.
API documentation describes a general benchmarking framework: capabilities such
as constructing a problem or resetting a run do not override the competition's
requirement to optimize the supplied Objective inside its original budget.

## Freedoms that our current implementation must not obscure

| Area | Documented freedom | Boundary / implication |
|---|---|---|
| Before logging | Read public bounds, dimension, problem specification and parameter/component roles; initialize candidates/models from that context; use supplied warmups and public pre-run setters | Context-conditioned initialization is allowed. Scoring, raw callable getters and custom evaluation compilation are timed, not prelogging work |
| Offline learning | Public dataset use for surrogates, warm starts and other learning is encouraged; weights/modules can accompany the ZIP | No encoded private test topology knowledge; shipped assets must work offline and fit deployment resources |
| Algorithm | Surrogate-heavy search, exact gradients, Hessians, populations, portfolios and other policies fit the interface | Adam, sixteen chains, our proposal count and four/eight-point batches are not competition requirements |
| Coordinates | Public `set_space_mode` supports bounded/unbounded search and a custom mapping/inverse pair before logging | Respect the mapping contract and log parameters/results in the active space; numerical behavior must be verified |
| Penalty | Public `set_penalty_fn` permits a different penalty, including zero, before logging on supported problems | Physical power thresholds and feasible scoring remain unchanged. Disabling penalty does not make a violating design valid |
| Compiled loops | Public raw value/aux callables support custom JAX loops after logging, with public manual result logging | Custom compilation consumes scored time. Only real, admitted feasible results can contribute; private simulator paths remain forbidden |
| Derived diagnostics | Floating-point outputs of the public aux callable can be candidates for timed autodiff | This is a construction from the documented differentiable surface, not a separately benchmarked Jacobian API. Validate derivatives and cost; no access to unexposed fields is implied |
| Batch shape and throughput | Choose batch size to fit the actual topology, requested outputs and hardware | Upstream H100 example maxima are measurements, explicitly not fixed API limits. Our A100 choices are engineering decisions |
| Packages and hardware use | Pip-installable dependencies are allowed except direct `differometor` imports; CPU/GPU compute is available within the assigned container | Official allocation is one H100, 16 vCPUs, 128 GiB RAM and 40 GiB SSD; no network during evaluation |

These permissions do not prove that any listed method will outperform the native
reference. They make the search space available for properly costed experiments.
In particular, a public problem specification is input context; it is not
permission to rebuild another simulator or evaluate the hidden instance off-clock.

## What is fixed, and what is our research choice?

**Competition contract:** supplied Objective, documented lifecycle, real feasible
logged outcomes, four scored hours, overall 4h30 container limit, deployment
resources, no simulator bypass, no encoded private topology knowledge, attribution.
The target is the mean of per-topology feasible minima, not curve area or raw
evaluation throughput. Runtime/call-count tie-breakers do not replace that target.

**Scientific validity choices:** matched controls, topology-disjoint validation,
source retention, repeated runs when needed, and separating whole-policy effects
from component attribution. These help us know what works; they do not require
every exploratory architecture to change only one knob.

**Frozen campaign choices:** batch/population sizes, learning-rate schedule, seed
panel, endpoint/harm gates, chain lifetimes, telemetry and retention settings.
Keep them unchanged for an already dispatched campaign. A future approved design
may choose differently and must state why. An old gate is not an eternal rule.

**User/operations authority:** approval for a particular schedule, exact resource
identities, no automatic relaunch or submission replacement, and no heartbeat.
These control our actions; they do not narrow which algorithms the competition
allows. No new run was launched by this audit.

## Wording repairs and future checks

The old AGENTS instruction that prelogging work must be instance-independent
was stricter than the contract. It now permits public-context initialization.
Current guidance also explicitly treats short negative screens as short-horizon
evidence, rather than rejecting four-hour algorithm families.

When writing a new constraint, label its source: official rule, API requirement,
user authority, frozen experimental control, evidence limitation, or tentative
engineering advice. Use “required” only at that scope. If official sources are
ambiguous or conflict, record the ambiguity and resolve it before relying on it;
do not turn either silence or an implementation accident into permission.

Public raw loops intentionally expose unlogged intermediate computations. The
reference describes logging completed optimizer steps; it does not say that
every internal line-search trial must be a separate history entry. Preserve
honest admission/timing and explicitly log any feasible candidate we want scored.
Our richer internal trial retention is a research evidence choice.

The API documents clock exclusion for Objective-managed checkpoint writes;
submission-side custom recording is charged. Follow the supplied clock without
manually excluding our own work. Likewise, generic
API examples reconstructing a problem or resetting its state are not competition
entry-point recipes. Use the supplied object and original evaluation budget.

Two boundaries remain narrower than an expansive reading might suggest: the
penalty setter does not establish permission for arbitrary score offsets, and
context-based initialization does not establish unlimited preclock surrogate
optimization. The API and submission prose also differ on postbudget execution
behavior; only timely admitted feasible results count in either reading. Do not
build an algorithm around assumed extra scoring after the deadline.
