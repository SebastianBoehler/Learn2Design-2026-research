# EXP-065 Meta-Policy Core Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the fail-closed EXP-065 evidence view, freeze the zero-evaluation EXP-067 rule, and teach the topology-level learning loop in the concept lab.

**Architecture:** One pure loader validates all frozen campaign identities and emits five canonical topology rows. A pure policy/preregistration layer and the concept-lab builder consume that view, so sign, pairing, and tie semantics have one implementation.

**Tech Stack:** Python 3.12, pytest, JSON, browser-native ES modules, Node test runner, SVG, Markdown.

**Spec:** `docs/history/agent-plans/specs/2026-08-25-exp065-meta-policy-evidence-design.md`

## Global Constraints

- Source fingerprint is `32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405`.
- Generalization units are topology seeds 173--177; optimizer seed is 65101.
- Preserve raw `fork_gradient_update_cosine`; teaching `descent_alignment` is its negation.
- Geometry is the last evaluated gradient/update leading into the fork.
- EXP-067 uses zero Objective evaluations, no cloud, and no submission mutation.
- Archive is the fallback for zero, missing, non-finite, or unavailable rescue.
- A retrospective tie counts as archive conservatively; an online policy never observes future outcome.
- Do not fit or claim a trained/generalizing controller from five rows.
- Keep new source files below the rough 300-line soft limit.

---

### Task 1: Canonical EXP-065 evidence audit

**Files:**
- Create: `lab/experiments/exp067/__init__.py`
- Create: `lab/experiments/exp067/protocol.py`
- Create: `lab/experiments/exp067/evidence.py`
- Create: `lab/tests/test_exp067_evidence.py`

**Interfaces:**
- Produces: `EvidenceError(ValueError)`
- Produces: `required_source_paths(repo_root: Path) -> tuple[Path, ...]`
- Produces: `load_exp065_evidence(repo_root: Path) -> dict[str, object]`

- [ ] **Step 1: Write exact-row and identity-drift tests**

```python
def test_loads_five_independent_action_labels() -> None:
    evidence = load_exp065_evidence(ROOT)
    assert evidence["source_fingerprint"] == SOURCE_FINGERPRINT
    assert evidence["completed_stage_count"] == 15
    assert [r["topology_seed"] for r in evidence["rows"]] == [173, 174, 175, 176, 177]
    assert [r["development_label"] for r in evidence["rows"]] == [
        ARCHIVE_RESET, ROLE_PRIOR_RESCUE, ARCHIVE_RESET, ROLE_PRIOR_RESCUE, "tie"
    ]
    assert [r["raw_gradient_update_cosine"] for r in evidence["rows"]] == pytest.approx(
        [-0.3001337513397361, 0.171286299994539, -0.4269641835780172,
         0.06907730677154746, -0.09318390895225617]
    )
    assert all(r["descent_alignment"] == -r["raw_gradient_update_cosine"] for r in evidence["rows"])

def test_identity_drift_fails_closed(tmp_path: Path) -> None:
    for source in required_source_paths(ROOT):
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    prefix = tmp_path / "run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json"
    payload = json.loads(prefix.read_text())
    payload["campaign_source_fingerprint"] = "drifted"
    prefix.write_text(json.dumps(payload))
    with pytest.raises(EvidenceError, match="source fingerprint"):
        load_exp065_evidence(tmp_path)
```

- [ ] **Step 2: Run the test and confirm the absent-module failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp067_evidence.py`

- [ ] **Step 3: Implement strict campaign and paired-row validation**

```python
EXPERIMENT = "EXP-067-policy-hypothesis-freeze"
SOURCE_EXPERIMENT = "EXP-065-role-prior-action-labels"
TOPOLOGY_SEEDS = (173, 174, 175, 176, 177)
OPTIMIZER_SEED = 65101

def load_exp065_evidence(repo_root: Path) -> dict[str, object]:
    root = Path(repo_root).resolve()
    campaign, progress, summary = _read_campaign_files(root)
    _require_campaign_identity(campaign, progress, summary)
    rows = tuple(_load_pair(root, seed) for seed in TOPOLOGY_SEEDS)
    _require_summary_matches_rows(summary, rows)
    return _canonical_evidence(rows, summary, completed_stage_count=15)
```

`_load_pair` must require success/strict-clock identity, finite metrics, exact actions, and matching `campaign_source_fingerprint`, `base_hash`, `fork_state_fingerprint`, and seed fields. `_require_campaign_identity` must require 15 distinct synced stages. Preserve topology-177 feasible fractions `0.0010471204188481676` and `0.0`.

- [ ] **Step 4: Verify and commit**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp067_evidence.py lab/tests/test_exp065.py`

```bash
git add lab/experiments/exp067 lab/tests/test_exp067_evidence.py
git commit -m "feat(meta): audit EXP-065 action labels"
```

---

### Task 2: Frozen policy and deterministic preregistration

**Files:**
- Create: `lab/experiments/exp067/policy.py`
- Create: `lab/experiments/exp067/preregister.py`
- Create: `lab/tests/test_exp067_policy.py`
- Generate: `run_data/exp067_policy_hypothesis/preregistration.json` (ignored raw output)

**Interfaces:**
- Consumes: `load_exp065_evidence(repo_root)`
- Produces: `choose_action(raw_cosine: object, *, rescue_available: bool = True) -> str`
- Produces: `build_preregistration(repo_root: Path) -> dict[str, object]`
- Produces: `write_preregistration(repo_root: Path, output: Path) -> None`

- [ ] **Step 1: Write policy boundaries and deterministic-output tests**

```python
@pytest.mark.parametrize(("value", "available", "expected"), [
    (0.1, True, ROLE_PRIOR_RESCUE), (0.0, True, ARCHIVE_RESET),
    (-0.1, True, ARCHIVE_RESET), (None, True, ARCHIVE_RESET),
    (float("nan"), True, ARCHIVE_RESET), (float("inf"), True, ARCHIVE_RESET),
    (0.1, False, ARCHIVE_RESET),
])
def test_policy_is_positive_only_and_fail_safe(value, available, expected):
    assert choose_action(value, rescue_available=available) == expected

def test_preregistration_is_deterministic_zero_eval(tmp_path: Path):
    left, right = tmp_path / "left.json", tmp_path / "right.json"
    write_preregistration(ROOT, left)
    write_preregistration(ROOT, right)
    assert left.read_bytes() == right.read_bytes()
    payload = json.loads(left.read_text())
    assert payload["objective_evaluations"] == 0
    assert payload["promotion_authorized"] is False
    assert payload["development_score"]["correct_or_conservative_tie"] == 5
```

- [ ] **Step 2: Run the test and confirm absent policy symbols**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp067_policy.py`

- [ ] **Step 3: Implement exact fallback and artifact semantics**

```python
def choose_action(raw_cosine: object, *, rescue_available: bool = True) -> str:
    if isinstance(raw_cosine, bool) or not isinstance(raw_cosine, Real):
        return ARCHIVE_RESET
    value = float(raw_cosine)
    return ROLE_PRIOR_RESCUE if math.isfinite(value) and value > 0 and rescue_available else ARCHIVE_RESET

def _scored_row(row: dict[str, object]) -> dict[str, object]:
    encoded = json.dumps(row, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()
    label = ARCHIVE_RESET if row["development_label"] == "tie" else row["development_label"]
    action = choose_action(row["raw_gradient_update_cosine"])
    return {**row, "input_row_sha256": hashlib.sha256(encoded).hexdigest(),
            "policy_action": action, "conservative_label": label,
            "policy_correct_or_conservative_tie": action == label}
```

`build_preregistration` must record exact file hashes, allowed inputs, raw and teaching sign conventions, exact rule/actions, five topology rows, development score, tie/feasibility caveat, `deterministic-no-wall-clock-field`, fresh-topology falsification contract, posthoc status, and no promotion. Preserve the gates exactly: below 20 labels or five wins/action means no fit; eligible data permits a one-feature threshold/shrinkage model; approximately 100 topology groups permits a shallow XGBoost challenger.

- [ ] **Step 4: Verify, generate twice, and commit**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp067_evidence.py lab/tests/test_exp067_policy.py`

Run twice: `.venv/bin/python -m lab.experiments.exp067.preregister --repo-root . --output run_data/exp067_policy_hypothesis/preregistration.json`

```bash
git add lab/experiments/exp067 lab/tests/test_exp067_policy.py
git commit -m "feat(meta): freeze EXP-067 action policy"
```

---

### Task 3: Concept-lab evidence contract

**Files:**
- Modify: `concept_lab/build_data.py`, `concept_lab/tests/test_build_data.py`
- Modify: `docs/explainer/concept-lab/state.js`, `concept_lab/tests/state.test.mjs`
- Generate: `docs/explainer/concept-lab/data/evidence.json`

**Interfaces:**
- Produces schema-version-2 `bundle.datasets.exp065` using Task 1.

- [ ] **Step 1: Add failing dataset and schema tests**

```python
def test_builds_exp065_meta_policy_rows() -> None:
    data = build_bundle(ROOT)["datasets"]["exp065"]
    assert data["generalization_unit"] == "topology"
    assert data["posthoc_policy_hypothesis"] is True
    assert data["trained_controller"] is False
    assert data["rows"][-1]["rescue_feasible_fraction"] == 0.0
```

In `state.test.mjs`, require schema version 2 and `exp065`; prove version 1 and a missing EXP-065 dataset throw.

- [ ] **Step 2: Run both focused suites and confirm failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' concept_lab/tests/test_build_data.py`

Run: `node --test concept_lab/tests/state.test.mjs`

- [ ] **Step 3: Add the measured dataset and regenerate**

```python
EXP065_SUMMARY = Path("run_data/exp065_role_prior_action_labels/wave_a_summary.json")

def _build_exp065(root: Path) -> dict[str, Any]:
    return {**load_exp065_evidence(root), "generalization_unit": "topology",
            "posthoc_policy_hypothesis": True, "trained_controller": False,
            "evidence": EvidenceLabel("measured", EXP065_SUMMARY.as_posix(),
                "Five development topologies; rule is posthoc and unvalidated.").as_dict()}
```

Set schema version to 2, add `exp065`, update the browser validator, and run `.venv/bin/python -m concept_lab.build_data --repo-root . --output docs/explainer/concept-lab/data/evidence.json` twice to confirm byte stability.

- [ ] **Step 4: Verify and commit**

Run both focused suites again; expect PASS.

```bash
git add concept_lab/build_data.py concept_lab/tests/test_build_data.py docs/explainer/concept-lab/state.js concept_lab/tests/state.test.mjs docs/explainer/concept-lab/data/evidence.json
git commit -m "feat(concept-lab): add EXP-065 evidence"
```

---

### Task 4: Teach the outer learning loop

**Files:**
- Modify: `docs/explainer/concept-lab/chapters/evidence.js`, `docs/explainer/concept-lab/evidence-plots.js`, `docs/explainer/concept-lab/evidence.css`
- Modify: `concept_lab/tests/evidence-plots.test.mjs`
- Create: `docs/explainer/concept-lab/meta-policy.md`
- Modify: `docs/explainer/concept-lab/README.md`

**Interfaces:**
- Produces: `buildMetaPolicySeries(rows) -> Array<{seed, descentAlignment, delta, label}>`
- Produces: `metaPolicyPlot(rows) -> SVGElement`

- [ ] **Step 1: Add the failing sign/pairing test**

```javascript
test("EXP-065 plot preserves sign and topology labels", () => {
  const source = bundle.datasets.exp065.rows;
  const series = buildMetaPolicySeries(source);
  assert.deepEqual(series.map(({ seed }) => seed), [173, 174, 175, 176, 177]);
  assert.ok(series.every((row, i) => row.descentAlignment === -source[i].raw_gradient_update_cosine));
  assert.deepEqual(series.filter(({ delta }) => delta < 0).map(({ seed }) => seed), [174, 176]);
});
```

- [ ] **Step 2: Run Node test and confirm missing export**

Run: `node --test concept_lab/tests/evidence-plots.test.mjs`

- [ ] **Step 3: Implement measured series/plot and teaching copy**

```javascript
export function buildMetaPolicySeries(rows) {
  return rows.map((row) => ({seed: row.topology_seed,
    descentAlignment: -row.raw_gradient_update_cosine,
    delta: row.delta, label: row.development_label}));
}
```

`metaPolicyPlot` must put descent alignment on x, rescue-minus-archive delta on y, label the zero axes, and distinguish rescue/archive/tie points. The EXP-065 panel must explain inner optimization, paired labeling, and outer policy learning; mark the separator posthoc; say lower delta favors rescue; surface the topology-177 zero-feasible-rescue caveat; and state `No trained controller`.

`meta-policy.md` must explain the landscape analogy, cosine as angle/direction, shared policy idea, sign convention, five observed rows, limitations, and next fresh-topology falsifier. Link it from README without expanding README materially beyond its current size.

- [ ] **Step 4: Verify and commit**

Run: `node --test concept_lab/tests/*.test.mjs`

Run: `find docs/explainer/concept-lab -name '*.js' -print0 | xargs -0 -n1 node --check`

```bash
git add docs/explainer/concept-lab concept_lab/tests/evidence-plots.test.mjs
git commit -m "docs(concept-lab): teach topology-level meta-learning"
```
