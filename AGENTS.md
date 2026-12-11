# Learn2Design research context

Read before changing this checkout:

1. `STATUS.md` — current submission, campaign state and evidence links.
2. `docs/submission.md` and `docs/scoring.md` — competition contracts; verify
   current official upstream when a decision depends on a rule.
3. `submissions/current/manifest.json` — exact submitted artifact identity.
4. `docs/agents/research-approach.md` — reasoning and evidence interpretation.
5. Relevant entries via `research_artifact/catalog/README.md`; follow the raw
   receipts for the specific question rather than loading the entire history.

The working arXiv draft is `technical_report/arxiv/main.tex`. `research_artifact/PAPER.md`,
dated plans and old persona prompts are historical evidence, not active advice.

## Scope and authority

- The target is mean feasible endpoint loss under the official budget. Method
  settings, novelty filters, diagnostics and campaign advancement gates are not
  universal competition restrictions. See the research guide before reusing them.
- Frozen raw and its source identity outrank derived reports and chat summaries.
  `STATUS.md` holds current operational state; old handoffs retain their dates.
- Preserve the submitted package (`submissions/`), raw, `.weco/` and completed source bundles.
  The report emailed to the organizers is retired from the tree (git history, `3869c68e9`);
  `technical_report/arxiv/main.tex` is the technical report.
  Active campaign manifests also protect working-tree files until retention
  closes. Coordinate changes to shared frozen modules; use safe surfaces first.
- `lab/` contains reusable research code and campaign implementations. Reuse a
  campaign wrapper only when its method and evidence assumptions fit the task.
  Upstream scaffold in `learn2design/` is reference code, not a required template.
- Keep topology and optimizer seeds separate. Retain topology/base and executed
  source identity; record fork lineage when comparing branched continuations.

## Repository, resource and submission authority

- `origin` is the public research repository. `upstream` is the organizers'
  repository and its push URL is disabled. Push only when authorized.

- Never launch, inspect, modify or stop cloud resources without a user request
  for the specific campaign action. Existing campaign authority stays scoped.
- Scope RunPod actions to registered exact pod IDs/names and ML Cloud actions
  to exact cluster, Slurm user/account and job IDs. Before any Galvani/Ferranti
  action, read and complete `docs/operations/mlcloud.md`.
- Never modify or replace a Codabench submission without explicit approval.
  Scientific recommendations and permission to upload are separate decisions.

## Development and learning

State the decision-changing check before substantial work or compute. Match
claims to the measured horizon: short screens do not reject four-hour families.
Run narrow meaningful tests and `make audit` for repository changes. If system
make is unavailable, run its Python commands directly with `.venv/bin/python`.
Keep new files focused and below roughly 300 lines; tests belong in `lab/tests/`.

After meaningful results, revise supported lessons in the research guide with
an evidence link and put campaign state in `STATUS.md`. Replace contradicted or
stale advice instead of appending chronology. Concise repo-local `.learnings/`
or `.journal/` notes are authorized; avoid duplicating the active guide.
