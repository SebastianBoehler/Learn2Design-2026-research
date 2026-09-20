# Learn2Design research context

Read these files in order before changing this checkout:

1. `STATUS.md` — current submission, experiment, infrastructure, and evidence state.
2. `docs/submission.md` and `docs/scoring.md` — competition contracts.
3. `submissions/current/manifest.json` — exact submitted artifact identity.
4. `research_artifact/PAPER.md` — current evidence narrative.
5. `research_artifact/catalog/experiments.json` — normalized experiment decisions.

## Research reasoning

Before proposing or evaluating experiments, read
[Research approach](docs/agents/research-approach.md). Reproduce the strongest
complete baseline early; distinguish mechanism checks from endpoint gains;
evaluate changes against both that reference and our submitted method. Record
what would change the next decision before spending compute.

Keep that guide current after meaningful results, failures or retrospectives.
Update supported lessons and revise contradicted advice with evidence links;
label tentative findings and keep campaign status in `STATUS.md`. Routine
repo-local learning updates are authorized; keep this entry point short.

## Authority

- Frozen raw JSON and its source fingerprints override derived tables, reports,
  W&B, handoffs, and chat summaries.
- `STATUS.md` supersedes dated handoffs for current operational state; handoffs
  remain immutable historical records.
- `.weco/` contains historical campaign bytes. Do not refactor or rewrite a
  completed campaign in place.
- `learn2design/`, `dataset/`, and most of `docs/dfbench/` are upstream challenge
  scaffold/reference code, not automatically approved templates for future runs.
- `lab/` is the future-only reusable research harness.

## Safety boundaries

- Never launch, inspect, modify, or stop cloud resources unless the user asks for
  a specific campaign action in the current task.
- Scope RunPod actions to preregistered exact pod IDs/names and ML Cloud actions
  to exact cluster, Slurm user/account, and job IDs.
- Before any Galvani/Ferranti setup, submission, monitoring, cancellation, or
  storage cleanup, read and complete `docs/operations/mlcloud.md`.
- Never modify or replace a Codabench submission without explicit approval.
- W&B is optional post-score telemetry; it never controls persistence or gates.
- Keep topology and optimizer seeds separate and persist `base_hash` plus source
  and fork fingerprints.
- Treat work before `objective.start_logging()` as instance-independent only.

## Development commands

```bash
make audit
```

Keep new files focused and below roughly 300 lines. Add behavior through tests in
`lab/tests/`; do not use historical experiment directories as a shared library.

## Agent skills

### Issue tracker

Issues and specs live as local Markdown under `.scratch/`. See
`docs/agents/issue-tracker.md`.

### Triage labels

Use the default five canonical triage roles. See
`docs/agents/triage-labels.md`.

### Domain docs

This is a single-context repository. See `docs/agents/domain.md`.
