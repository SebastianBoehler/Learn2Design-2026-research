# EXP-065 Evidence and Frozen Meta-Policy Hypothesis Design

**Date:** 2026-08-25  
**Status:** Proposed for implementation after written-spec approval

## 1. Goal

Turn EXP-065 from an isolated five-topology action-label run into:

1. an auditable, correctly taught evidence update across the repository and
   concept lab; and
2. a zero-evaluation, frozen hypothesis for a future topology-general action
   policy.

The work must preserve the distinction between observed evidence and a policy
hypothesis. EXP-065 suggests that one pre-fork optimizer-state feature may
separate the winning actions in five development topologies. It does not yet
establish a trained or generalizing meta-controller.

## 2. Current Evidence

The authoritative EXP-065 source is the frozen raw campaign output, including
`run_data/exp065_role_prior_action_labels/wave_a_summary.json` and its source
fingerprint. The completed run contains five paired topologies, IDs 173-177,
with the same fork state evaluated under two actions:

- `archive-reset`
- `role-prior-rescue`

Observed labels are two rescue wins, two archive wins, and one best-feasible
loss tie. The mean rescue-minus-archive delta is negative, but the worst rescue
regression is positive. Therefore neither action is safe as a uniform policy.
The frozen source fingerprint is
`32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405`.

| Topology | Raw cosine | Rescue - archive loss | Development label |
| --- | ---: | ---: | --- |
| 173 | -0.300134 | +0.000268 | archive |
| 174 | +0.171286 | -3.286966 | rescue |
| 175 | -0.426964 | +2.166648 | archive |
| 176 | +0.069077 | -0.258454 | rescue |
| 177 | -0.093184 | 0.000000 | tie |

The measured raw feature is:

```text
c_raw = cos(last_evaluated_gradient, last_optimizer_update)
```

Its historical name is `fork_gradient_update_cosine`. Positive values mean the
last optimizer update was locally ascent-like relative to the gradient;
negative values mean it was descent-aligned. The teaching layer may additionally
define:

```text
a_descent = -c_raw
```

so that positive `a_descent` means descent alignment. Raw fields must never be
silently renamed or sign-flipped.

The geometry describes the last evaluated gradient/update leading into the
saved fork. It is not a claim that a gradient was evaluated at the saved fork
parameters after the update.

## 3. Scope

### Phase 1: evidence crystallization and teaching

- Validate the EXP-065 raw identity, topology set, stage completeness, source
  fingerprint, and paired-action rows before generating derived material.
- Extend the current repository evidence narrative through EXP-065.
- Add EXP-065 to the concept-lab evidence bundle and teaching flow.
- Explain the outer learning problem explicitly: each topology is an
  independent task/landscape; paired action outcomes provide labels for
  learning a policy that maps pre-action state to a continuation action.
- Show the measured relationship between descent alignment and paired action
  outcome, while labeling it posthoc developmental evidence.
- Record the feasibility caveat for the topology-177 tie.

### Phase 2: frozen zero-evaluation policy hypothesis

- Add a pure, deterministic EXP-067 policy module and audit path.
- Freeze the simplest rule suggested by the EXP-065 development rows.
- Produce a preregistration artifact containing the rule, evidence identity,
  sign convention, safety fallback, and future falsification contract.
- Use zero Objective evaluations and no cloud resources.

### Non-goals

- Do not claim a trained, validated, or generalizing meta-controller.
- Do not modify historical raw JSON or completed `.weco/` campaign bytes.
- Do not alter the current submitted artifact or Codabench submission.
- Do not launch, inspect, modify, or stop cloud resources.
- Do not assign or consume fresh topology seeds in this change.
- Do not fit XGBoost or another learned selector from five rows.
- Do not infer four-hour or optimizer-seed generalization from the ten-minute,
  single-optimizer-seed EXP-065 run.

## 4. Conceptual Model

The repository and concept lab will distinguish three levels:

1. **Inner optimization:** optimize design parameters within one topology.
2. **Action labeling:** at a matched fork in a topology, compare candidate
   continuation actions and label which one produces the better feasible loss.
3. **Outer policy learning:** use labels from multiple topologies to learn or
   test a shared rule that selects an action for a previously unseen topology.

EXP-065 implements level 2. EXP-067 freezes a hypothesis for level 3 but does
not validate it. A future campaign on fresh, held-out topologies is required to
test topology-level generalization.

## 5. Phase 1 Design

### 5.1 Source validation

The evidence loader must reject EXP-065 input unless all of the following hold:

- topology IDs are exactly 173-177;
- both action rows exist for every topology;
- the expected 15 campaign stages are present and complete;
- topology seed and optimizer seed remain separate fields;
- source and fork fingerprints are present and internally consistent;
- `base_hash` is present for each paired fork;
- loss, feasibility, action, and geometry values are JSON-safe;
- no unexpected topology-identity feature is introduced into the policy view.

The raw campaign remains the authority. Derived tables, prose, plots, and
snapshots must fail closed on identity drift rather than partially updating.

### 5.2 Evidence narrative

Update `STATUS.md`, the research artifact, and the technical report so they say:

- EXP-065 is the latest measured action-label evidence;
- a uniform rescue action is rejected;
- the five labels are compatible with a simple shared rule;
- the rule is posthoc and unvalidated;
- the effective generalization sample size is five topologies, not ten action
  rows or fifteen stages.

The final artifact cutoff may include EXP-067 as a completed zero-evaluation
hypothesis freeze, but all measured scientific claims must identify EXP-065 as
their evidence source.

### 5.3 Concept-lab teaching object

Extend the deterministic concept-lab evidence bundle with an EXP-065 object
that includes:

- topology ID;
- raw cosine `c_raw`;
- derived descent alignment `a_descent = -c_raw`;
- archive and rescue best-feasible losses;
- rescue-minus-archive loss delta;
- winning development label;
- feasibility counts and the tie caveat.

Add a paired plot or compact table with descent alignment on the x-axis and
rescue-minus-archive loss delta on the y-axis. Lower delta favors rescue;
higher delta favors archive. Styling and copy must make clear that the points
are measured, while the separating rule is a posthoc hypothesis.

The explanation should use the novice-friendly landscape analogy, then state
its limit: different topologies induce different objectives, but their state
descriptors and useful continuation actions may share structure. Meta-learning
tries to learn that shared action rule, not one universal parameter vector.

## 6. Phase 2 Design

### 6.1 Experiment identity

Use `EXP-067-policy-hypothesis-freeze` for the zero-evaluation artifact. EXP-066
already has repository meaning and must not be repurposed.

Place new reusable logic under focused modules in `lab/experiments/exp067/`,
with tests under `lab/tests/`. New files should remain below the repository's
rough 300-line soft limit.

### 6.2 Frozen policy

The preregistered candidate policy consumes the historical raw sign convention:

```text
if c_raw is finite and c_raw > 0 and role-prior-rescue is available:
    choose role-prior-rescue
else:
    choose archive-reset
```

The archive action is the fail-safe for zero, missing, or non-finite geometry,
or an unavailable/invalid rescue action. The online policy cannot observe a
future outcome tie. When scoring EXP-065 development labels only, a tie is
attributed to archive for conservative accounting.

The policy may use only instance-independent information and measurements
available before the continuation action. It must not use topology ID, future
loss, future feasibility, or any post-action value.

### 6.3 Preregistration artifact

Generate a deterministic JSON artifact under
`run_data/exp067_policy_hypothesis/preregistration.json`, then include it in the
research-artifact evidence snapshot. It must record:

- experiment ID and timestamp policy;
- zero Objective evaluations;
- exact EXP-065 source fingerprint and input-row hashes;
- exact raw and teaching sign conventions;
- allowed input features;
- exact action names and fallback behavior;
- the frozen decision rule;
- development-set labels and apparent development performance;
- topology as the generalization unit;
- explicit posthoc and non-promotion status;
- a future fresh-topology falsification contract.

The future contract states that the rule must be evaluated without revision on
new topology pairs, with paired action counterfactuals retained for scientific
scoring. Resource choice, fresh seeds, wall time, and launch authorization are
separate future decisions.

### 6.4 Promotion gates

The existing data-volume gates remain unchanged:

- fewer than 20 primary topology labels or fewer than five wins for either
  action: do not fit a selector;
- at least 20 labels and five wins per action: permit a one-feature threshold or
  shrinkage model under nested leave-one-topology-out validation;
- approximately 100 independent topology groups: permit a shallow XGBoost
  challenger, still evaluated by topology-level splits.

EXP-067 does not satisfy a promotion gate. It freezes a falsifiable candidate
so future results cannot silently move the threshold.

## 7. File and Artifact Boundaries

- Historical campaign code and bytes remain untouched.
- `lab/experiments/exp067/` owns pure audit, policy, and artifact-building code.
- Concept-lab code consumes a deterministic derived evidence bundle; it does not
  parse arbitrary run directories in the browser.
- Research-artifact snapshot tooling owns immutable inclusion and fingerprints.
- Existing dirty worktree changes are preserved and extended surgically. No
  unrelated formatting or cleanup is part of this work.

## 8. Verification

### Phase 1 checks

- Validate exact EXP-065 topology IDs, 15 stages, paired actions, and source
  identity.
- Regression-test all five observed action labels and feasibility caveats.
- Test `a_descent == -c_raw` and plot-axis/delta direction.
- Test that generated prose/data call the rule posthoc and do not call it a
  trained controller.
- Run the concept-lab JavaScript tests and deterministic evidence build.

### Phase 2 checks

- Unit-test positive, zero, negative, missing, non-finite, and unavailable-action
  policy inputs.
- Reject malformed rows, identity drift, missing action pairs, leakage fields,
  and changed action names.
- Verify deterministic JSON output and zero Objective evaluations.
- Verify the preregistration stores hashes, fallback semantics, and
  non-promotion status.

### Repository checks

- Run focused Python tests first, then `make audit`.
- Run the concept-lab JavaScript suite.
- Run `git diff --check`.
- Report separately what was tested locally and what was not tested live.

## 9. Completion Boundary

The two phases are complete when EXP-065 is auditable and accurately taught,
the EXP-067 policy hypothesis is deterministically frozen with zero evaluations,
and all relevant local checks pass. Completion does not authorize a cloud run,
a new competition submission, or promotion of the rule. Those require a new,
explicit campaign action.
