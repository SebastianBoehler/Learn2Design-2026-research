# Early Futility Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a deterministic offline replay that selects the earliest conservative short-run checkpoint capable of rejecting historical losers without rejecting any held-out final winner.

**Architecture:** Add a focused `early_futility` analysis package beside the existing campaign-atlas code. It will ingest canonical paired gate artifacts, truncate curves without future leakage, calibrate an optimistic leave-one-experiment-out catch-up bound, and emit machine-readable plus Markdown reports. EXP-047 remains sealed until final transfer evaluation, and no code path launches or changes a GPU experiment.

**Tech Stack:** Python 3.12, standard-library dataclasses/statistics/json/hashlib/pathlib, pytest 9.1.1, existing Learn2Design JSON artifacts.

## Global Constraints

- False rejection is the primary error; invalid, missing, weak, or ambiguous evidence always returns `continue`.
- Short evidence may reject for futility but may never promote a candidate.
- The independent sample is an experiment/topology pair, never an evaluation row.
- Final decisions use each supported experiment's raw-loss win and mean-margin requirements; scale-free effects are diagnostics only.
- EXP-047 is sealed and cannot select features, checkpoints, or thresholds.
- Fine replay may refine a checkpoint only after the same rule family qualifies on the coarse cross-experiment corpus.
- No neural predictor, surrogate, topology lookup, random row split, hyperparameter sweep, or black-box classifier.
- No modification to submission 42, Codabench, EXP-049 source, its running schedule, or any RunPod pod.
- Every new Python source file stays below the repository's 300-line soft limit.
- The canonical implementation uses no new third-party dependency.

---

## File Map

- `models.py`, `ingest.py`: immutable records; canonical discovery, pairing, hashing, frozen rules, and exclusions.
- `prefixes.py`, `futility.py`: prefix truncation; grouped calibration, optimistic bounds, attainability, and selection.
- `replay.py`: command-line orchestration and deterministic JSON/Markdown rendering.
- `.weco/overnight_a100/analysis/early_futility/test_*.py`: focused tests colocated with the analysis, matching campaign-atlas convention.
- `.weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.json`: authoritative replay output.
- `.weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.md`: concise interpretation and cost table.

### Task 1: Canonical Pair Ingestion

**Files:**
- Create: `.weco/overnight_a100/analysis/early_futility/models.py`
- Create: `.weco/overnight_a100/analysis/early_futility/ingest.py`
- Create: `.weco/overnight_a100/analysis/early_futility/test_ingest.py`

**Interfaces:**
- Produces: `GateRule(required_wins: int, mean_margin: float)`, `RunCurve`, `PairCurve`, `Campaign`, and `Exclusion(path: Path, experiment: str | None, reason: str, detail: str)` frozen dataclasses.
- Produces: `discover_campaigns(root: Path, sealed_experiment: str = "EXP-047") -> tuple[list[Campaign], list[Exclusion]]`.
- Produces: `load_result(path: Path) -> RunCurve` and `sha256_file(path: Path) -> str`.

- [ ] **Step 1: Write failing ingestion tests**

Create fixtures for a two-arm `losses` gate, a later `pairs` gate, a malformed row, and a three-arm unsupported gate. Assert exact pairing by experiment, seed, base hash, budget, arm orientation, curve values, final delta, source hash, and rule. Assert malformed/unsupported inputs create an `Exclusion` rather than disappearing.

```python
def test_discovers_two_arm_campaign_and_preserves_rule(tmp_path):
    write_pair_fixture(tmp_path, experiment="EXP-TEST", required_wins=2, margin=-0.05)
    campaigns, exclusions = discover_campaigns(tmp_path, sealed_experiment="EXP-SEALED")
    assert exclusions == []
    assert campaigns[0].rule == GateRule(required_wins=2, mean_margin=-0.05)
    assert campaigns[0].pairs[0].final_delta == -1.0


def test_unsupported_three_arm_gate_is_explicitly_excluded(tmp_path):
    write_three_arm_fixture(tmp_path)
    campaigns, exclusions = discover_campaigns(tmp_path)
    assert campaigns == []
    assert exclusions[0].reason == "unsupported-three-arm-gate"
```

- [ ] **Step 2: Run the tests and verify failure**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_ingest.py -q`

Expected: collection fails because `models` and `ingest` do not exist.

- [ ] **Step 3: Implement immutable records and fail-closed ingestion**

Define `GateRule` exactly as below. Define `RunCurve(path, sha256, experiment, seed, arm, base_hash, budget_seconds, final_loss, coarse_curve, trace)`, `PairCurve(experiment, seed, control, candidate, final_delta)`, and `Campaign(experiment, gate_path, gate_sha256, passed, sealed, rule, pairs)` as frozen dataclasses using the types named in the Interfaces block.

```python
@dataclass(frozen=True)
class GateRule:
    required_wins: int
    mean_margin: float
```

Ingestion accepts only finite positive losses, monotone checkpoint keys in `(0, 1]`, equal topology/base/budget identity within each pair, and two-arm gates. Extract control/candidate values through explicit aliases (`control_loss`/`candidate_loss`, `fixed_loss`/`dynamic_loss`) or the gate's ordered `losses` keys. Support frozen performance rules of `2/3 and mean < 0`, EXP-045/046/048 `2/3 and mean <= -0.05`, EXP-047 `7/10 and mean <= -0.05`, and EXP-049 `4/5 and mean <= -0.05`; additional validity or bootstrap conditions remain descriptive and cannot make the futility rule less conservative.

- [ ] **Step 4: Run focused tests and existing atlas ingestion tests**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_ingest.py .weco/overnight_a100/analysis/campaign_atlas/test_atlas_ingest.py -q`

- [ ] **Step 5: Commit Task 1**

Run: `git add .weco/overnight_a100/analysis/early_futility/{models.py,ingest.py,test_ingest.py} && git commit -m "feat(analysis): ingest paired futility evidence"`

### Task 2: Leakage-Safe Prefix Extraction

**Files:**
- Create: `.weco/overnight_a100/analysis/early_futility/prefixes.py`
- Create: `.weco/overnight_a100/analysis/early_futility/test_prefixes.py`

**Interfaces:**
- Consumes: `RunCurve` and `PairCurve` from `models.py`.
- Produces: `PrefixEffect(experiment, seed, fraction, control_loss, candidate_loss, raw_delta, log_ratio, normalized_delta)`.
- Produces: `coarse_effect(pair: PairCurve, fraction: float) -> PrefixEffect | None`.
- Produces: `fine_effect(pair: PairCurve, fraction: float) -> PrefixEffect | None`.

- [ ] **Step 1: Write failing truncation and leakage tests**

```python
def test_fine_effect_ignores_rows_after_cutoff():
    pair = pair_with_trace(before=(25.0, 4.0, 3.0), after=(26.0, 0.1, 0.1), budget=100.0)
    effect = fine_effect(pair, 0.25)
    assert effect.control_loss == 4.0
    assert effect.candidate_loss == 3.0


def test_missing_feasible_prefix_returns_none():
    assert coarse_effect(pair_with_candidate_curve({0.25: None}), 0.25) is None
```

Also test decreasing trace timestamps raise `ValueError`, nonpositive losses disable log ratio, and `normalized_delta = raw_delta / abs(control_loss)`.

- [ ] **Step 2: Run tests and verify failure**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_prefixes.py -q`

Expected: collection fails because `prefixes` does not exist.

- [ ] **Step 3: Implement coarse and fine extraction**

Coarse extraction accepts only exact stored checkpoints `0.25`, `0.50`, and `0.75`. Fine extraction selects the last trace row with `elapsed <= fraction * budget_seconds` and a finite `best_feasible_loss`. It sorts nothing silently: nonmonotone traces fail closed. Neither function reads `final_loss` while constructing prefix fields.

- [ ] **Step 4: Run prefix and ingestion tests**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_prefixes.py .weco/overnight_a100/analysis/early_futility/test_ingest.py -q`

- [ ] **Step 5: Commit Task 2**

Run: `git add .weco/overnight_a100/analysis/early_futility/{prefixes.py,test_prefixes.py} && git commit -m "feat(analysis): truncate optimizer evidence safely"`

### Task 3: Conservative Catch-Up Calibration

**Files:**
- Create: `.weco/overnight_a100/analysis/early_futility/futility.py`
- Create: `.weco/overnight_a100/analysis/early_futility/test_futility.py`

**Interfaces:**
- Consumes: `Campaign`, `GateRule`, and `PrefixEffect`.
- Produces: `ReplayDecision(experiment, fraction, decision, optimistic_mean_delta, attainable_wins, final_passed, false_rejection, calibration_experiments: tuple[str, ...])`.
- Produces: `decide(rule: GateRule, optimistic_deltas: tuple[float, ...]) -> str`.
- Produces: `normalized_residual(pair: PairCurve, effect: PrefixEffect) -> float`.
- Produces: `replay_holdout(campaigns: list[Campaign], holdout: Campaign, fraction: float, fine: bool = False) -> ReplayDecision`.
- Produces: `select_checkpoint(campaigns: list[Campaign], fractions: tuple[float, ...], sealed_experiment: str = "EXP-047", fine: bool = False) -> dict[str, object]`.
- Produces: `zero_failure_upper_95(n: int) -> float | None`.

- [ ] **Step 1: Write failing calibration tests**

```python
def test_ambiguous_mean_or_wins_continues():
    decision = decide(rule=GateRule(2, -0.05), optimistic_deltas=(-0.10, 0.20, 0.20))
    assert decision == "continue"


def test_reject_requires_mean_and_win_gate_to_be_unreachable():
    decision = decide(rule=GateRule(2, -0.05), optimistic_deltas=(0.10, 0.20, 0.30))
    assert decision == "reject"


def test_sealed_campaign_never_enters_calibration_pool():
    decision = replay_holdout([training_campaign(), sealed_campaign()], sealed_campaign(), 0.25)
    assert decision.calibration_experiments == ("EXP-TRAIN",)
```

Also test no training residuals returns `continue`, most-negative residual is the optimistic bound, grouped topology sensitivity excludes every repeated held-out seed, a rejected final passer is counted as a false rejection, and `zero_failure_upper_95(10) == 1 - 0.05 ** 0.1`.

- [ ] **Step 2: Run tests and verify failure**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_futility.py -q`

Expected: collection fails because `futility` does not exist.

- [ ] **Step 3: Implement the conservative replay**

For each training pair compute:

```python
residual = (pair.final_delta - effect.raw_delta) / abs(effect.control_loss)
optimistic_residual = min(training_residuals)
optimistic_delta = effect.raw_delta + optimistic_residual * abs(effect.control_loss)
```

Reject only when `mean(optimistic_deltas) > rule.mean_margin` **and** fewer than `rule.required_wins` optimistic deltas are negative. Any absent prefix, empty calibration pool, non-finite value, or incomplete campaign returns `continue`. Select the earliest checkpoint with zero leave-one-experiment-out false rejections, zero sealed EXP-047 false rejection, and at least one rejected final loser.

- [ ] **Step 4: Run all focused tests**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_ingest.py .weco/overnight_a100/analysis/early_futility/test_prefixes.py .weco/overnight_a100/analysis/early_futility/test_futility.py -q`

- [ ] **Step 5: Commit Task 3**

Run: `git add .weco/overnight_a100/analysis/early_futility/{futility.py,test_futility.py} && git commit -m "feat(analysis): calibrate conservative futility bounds"`

### Task 4: Deterministic Replay and Reports

**Files:**
- Create: `.weco/overnight_a100/analysis/early_futility/replay.py`
- Create: `.weco/overnight_a100/analysis/early_futility/test_replay.py`

**Interfaces:**
- Consumes: `discover_campaigns`, `select_checkpoint`, and all replay records.
- Produces: `build_report(root: Path) -> dict[str, object]`.
- Produces: `render_markdown(report: dict[str, object]) -> str`.
- CLI: `python .weco/overnight_a100/analysis/early_futility/replay.py --root .weco/overnight_a100 --output-dir .weco/overnight_a100/analysis/early_futility/artifacts`.

- [ ] **Step 1: Write failing end-to-end report tests**

Create a miniature corpus containing one final winner, one loser, and sealed transfer campaign. Assert stable experiment ordering, every exclusion reason, every holdout decision, source SHA-256 values, selected coarse/fine checkpoint or explicit `null`, zero-error confidence bound, and cost rows for 25/50/75% screens.

```python
def test_report_is_byte_deterministic(tmp_path):
    root = write_replay_corpus(tmp_path)
    first = json.dumps(build_report(root), sort_keys=True, indent=2) + "\n"
    second = json.dumps(build_report(root), sort_keys=True, indent=2) + "\n"
    assert first == second
```

- [ ] **Step 2: Run tests and verify failure**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility/test_replay.py -q`

Expected: collection fails because `replay` does not exist.

- [ ] **Step 3: Implement orchestration and rendering**

Evaluate coarse fractions `(0.25, 0.50, 0.75)` first. Only if a coarse checkpoint qualifies, evaluate fine fractions `(0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80)` on detailed reset campaigns with the identical residual and decision rule. Fine selection still uses experiment-grouped holdouts and sealed EXP-047 evaluation. Report `selected_checkpoint: null` and `recommendation: "retain-full-gates"` when nothing qualifies.

Render the 600-second ten-pair cost table at `$1.59/hour`: full `$5.30`, 25% `$1.325`, 50% `$2.65`, and 75% `$3.975`, while labeling startup overhead excluded.

- [ ] **Step 4: Run end-to-end and full analysis tests**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility .weco/overnight_a100/analysis/campaign_atlas/test_atlas_ingest.py .weco/overnight_a100/analysis/campaign_atlas/test_negative_controls.py -q`

- [ ] **Step 5: Commit Task 4**

Run: `git add .weco/overnight_a100/analysis/early_futility/{replay.py,test_replay.py} && git commit -m "feat(analysis): report early futility replay"`

### Task 5: Canonical Archive Replay and Scientific Interpretation

**Files:**
- Create: `.weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.json`
- Create: `.weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.md`

**Interfaces:**
- Consumes: completed canonical EXP-049 artifacts when available; incomplete EXP-049 pairs are excluded with reasons before completion.
- Produces: immutable evidence for deciding whether future short screens are justified.

- [ ] **Step 1: Verify EXP-049 input state without changing the campaign**

Run: `test -f .weco/overnight_a100/exp049_fixed_archive_timing/results/gate_report.json && echo complete || echo incomplete`

Expected: `complete` before the final canonical report. If incomplete, run the replay once for diagnostic review but do not commit artifacts until the frozen gate report exists.

- [ ] **Step 2: Generate canonical reports twice and compare hashes**

```bash
python .weco/overnight_a100/analysis/early_futility/replay.py --root .weco/overnight_a100 --output-dir .weco/overnight_a100/analysis/early_futility/artifacts
shasum -a 256 .weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.json .weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.md
python .weco/overnight_a100/analysis/early_futility/replay.py --root .weco/overnight_a100 --output-dir .weco/overnight_a100/analysis/early_futility/artifacts
shasum -a 256 .weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.json .weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.md
```

Expected: both hash pairs match exactly.

- [ ] **Step 3: Perform the scientific acceptance review**

Confirm the report states one of exactly two outcomes:

```text
qualified: earliest checkpoint, historical losers rejected, winners continued,
           sealed EXP-047 result, false-rejection upper bound, estimated savings
negative:  no checkpoint qualifies; retain full gates and fit no richer predictor
```

Verify short-run evidence is never described as promotion evidence and that heterogeneous budgets/scopes are disclosed.

- [ ] **Step 4: Run final verification**

Run: `python -m pytest .weco/overnight_a100/analysis/early_futility .weco/overnight_a100/analysis/campaign_atlas/test_atlas_ingest.py .weco/overnight_a100/analysis/campaign_atlas/test_negative_controls.py -q && git diff --check`

- [ ] **Step 5: Commit canonical evidence**

Run: `git add .weco/overnight_a100/analysis/early_futility/artifacts/early_futility_report.{json,md} && git commit -m "docs(analysis): record early futility replay"`
