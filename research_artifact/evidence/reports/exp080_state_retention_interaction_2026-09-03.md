# EXP-080 terminal result: optimizer-state/action interaction

Date: 2026-09-03

## Decision

The exact eight-task replay completed on one secure A100-SXM4-80GB. Rescue beat
archive under both reset and retained fork Adam state on both selected EXP-065
development topologies. Retaining optimizer state changed effect magnitude but
did not flip an action winner.

| topology | reset archive | reset rescue | reset regret | retained archive | retained rescue | retained regret | interaction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 174 | 4.359238 | 1.986351 | -2.372886 | 4.450776 | 2.271726 | -2.179050 | +0.193837 |
| 176 | 3.238387 | 3.083187 | -0.155200 | 3.328056 | 1.855575 | -1.472481 | -1.317281 |

Regret is rescue minus archive; interaction is retained regret minus reset
regret. Mean interaction was `-0.561722`.

The preregistered reset-ordering gate passed and the state-dependent winner-flip
gate did not. Therefore, on these reused topologies, the 240-second horizon is
sufficient to recover the EXP-065 rescue ordering; retained Adam state is not
required. The nonzero, topology-dependent interactions show that optimizer
history still changes trajectories and should not be treated as inert.

## Evidence contract

- Campaign source: `a639893fcdbd3863fadb746c13ff4d52b98aa6b92a4392846adc0a654aec7f94`
- Runtime: `ec160314b8fec9f0c4d3b6dbc7e33da765445c636825716e8ab2218913c4cf30`
- Evaluator: `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`
- Eight successful rows, 5,589 evaluations, and 1,920.957 scored seconds.
- Every row passed exact matrix, source, runtime, evaluator, action/fork,
  state-mode, trace-count, and at-least-240-second validation.
- Frozen raw authority:
  `run_data/exp080_state_retention_interaction/results/` and
  `run_data/exp080_state_retention_interaction/summary.json`.

The absolute reset-tail losses did not reproduce byte-identically, so the
result relies on the preregistered within-run ordering rather than historical
point equality. This is selected two-topology, one-optimizer-seed development
evidence. It does not support topology generalization, selector training,
submission mutation, or W&B action.

## Infrastructure closure

RunPod pod `r8dbdxvaidb7zg` was deleted. Direct lookup returned 404, the pod list
was empty, and account spend settled to the ambient `$0.03/hour`. The observed
balance delta was `$1.294807`; ending balance was `$5.419572`, above the frozen
`$4` floor.
