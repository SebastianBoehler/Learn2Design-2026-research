# Learn2Design 2026: research repository

Our entry to [Learn2Design 2026](https://github.com/artificial-scientist-lab/Learn2Design-2026),
a competition for optimizers that design gravitational-wave detector interferometers
(UIFO setups simulated with Differometor) within a four-hour GPU budget.
Final Codabench submission **629** scored −0.418 in the held-out final round (rank 13 of 110).

**Preprint draft** · [Reusing optimised designs across gravitational-wave interferometer topologies](docs/publications/preprint-202612/paper/main.pdf)
· [Reproduce the figures and tables](docs/publications/preprint-202612/paper/README.md)
· [Claim ledger](docs/publications/preprint-202612/claim-ledger.md#preprint-2026-12-15)

**Method in one sentence.** Library-initialized multi-start Adam with donor restarts,
committing at fixed checks to up to two of the best distinct lineages with fresh Adam moments, then
refining the leader alongside an exact clone with a faster-annealed learning rate (S2fT, clean-room
implementation).

The [technical report](technical_report/arxiv/main.tex) describes the entry, its corrections and the follow-up
experiments. The report we emailed to the organizers for judging (October 29) is not part of the current tree; it is
in git history at commit `3869c68e9` under `technical_report/submission-20261104/`.
This repository holds the code, decision records and retained evidence.

## What is here

| Path | Contents |
|---|---|
| [`submissions/`](submissions/) | Manifests for every uploaded package; [`final-629/`](submissions/final-629/) holds the exact submitted ZIP, source, endpoint library and receipts |
| [`lab/`](lab/INDEX.md) | Research code: experiment harness, campaign packages, analysis, tests (`lab/tests`); [`INDEX.md`](lab/INDEX.md) says what is maintained and what is frozen |
| [`research_artifact/`](research_artifact/catalog/README.md) | Experiment catalog, frozen evidence, validators, explainer film sources |
| [`technical_report/`](technical_report/README.md) | Technical report (`arxiv/`), data module for the competition figures (`competition_figures/`), claim audit, earlier drafts; attribution in `sections/attribution.tex` |
| [`docs/research/`](docs/research/) | Dated research notes, reviews and handoffs |
| [`docs/log/`](docs/log/README.md) | Research log with predeclared decision rules, launches and results (from Oct 11) |
| [`docs/explainer/`](docs/explainer/) | Concept lab, interactive paper, search explorer |
| [`docs/agents/`](docs/agents/research-approach.md) | How we interpret evidence; guidance for agents working in this repo |
| [`docs/history/`](docs/history/) | Context snapshots and agent plans (historical, not current advice) |
| [`STATUS.md`](STATUS.md) | Chronological operational status, newest first |
| [`output/pdf/`](output/pdf/) | Status reports at key decision points |
| [`.weco/`](.weco/) | Weco optimization campaign records |
| [`tools/`](tools/) | GraviTune re-scoring scripts (ours) and the organizers' submission validator |
| `learn2design/`, `dataset/`, `competition_data/`, `docs/dfbench*`, [`upstream/`](upstream/) | Organizer scaffold, docs and data (see below) |

Most raw campaign data lives in local `run_data/` and `.journal/` directories. The public clone includes the
submitted package and its receipts, along with selected research evidence.

## Quick start

```bash
uv venv --python 3.12
uv pip install -e ".[research]"            # or: uv pip install -r requirements-lock.txt -e .
make test                                   # about 7 minutes on a laptop CPU
```

Run a 30-second local optimization on one public case (real physics, CPU is fine):

```bash
.venv/bin/python -m lab.experiment \
  learn2design.example_algorithms.random_search:RandomSearch \
  --topology-seed 143798382 --optimizer-seed 29 --seconds 30 --output run_data/local-random-search
```

Rebuild the competition figures from the tracked results:

```bash
.venv/bin/python technical_report/competition_figures/figures.py
```

`make lint` checks the maintained code; campaign sources stay as they ran (see
[`lab/INDEX.md`](lab/INDEX.md)).

## Reproduce the submitted package

```bash
shasum -a 256 submissions/final-629/learn2design-submission-CRlean-S2fT-final.zip
# 9e811bf078dde078645a2d045609ad0c27f87e2208f9820f9385470128e812f3
.venv/bin/python tools/validate_submission.py submissions/final-629/learn2design-submission-CRlean-S2fT-final.zip
```

## Run experiments

See [`lab/README.md`](lab/README.md) for the local harness (`python -m lab.experiment`).
Campaigns ran on the Tübingen ML Cloud (Galvani A100, Ferranti H100); cluster notes are in
[`docs/operations/mlcloud.md`](docs/operations/mlcloud.md). Post-competition work uses a fast
frequency-domain simulator, [difo](https://github.com/SebastianBoehler/difo), installed from PyPI with
`pip install -e ".[fast]"` (pins `difo==0.2.0`; `import difo`). Campaign code from before December 2026
imports the same solver under its legacy name `differometor_fast` (0.1.x), which runs from the cluster
engine trees and is not on PyPI. See the [solver comparison](docs/publications/numbers.yaml) for measured
agreement and model differences.

`make audit` runs the tests and artifact checks; the artifact checks read raw results that are not all tracked.

## Reading the evidence

Start with [`docs/agents/research-approach.md`](docs/agents/research-approach.md) and the
[catalog README](research_artifact/catalog/README.md). Short screens do not establish
four-hour performance; each result is stated at its measured horizon.

## Upstream material

The organizers' repository is MIT-licensed (© 2026 Artificial Scientist Lab). Their
package (`learn2design/`), validator (`tools/validate_submission.py`), docs (`docs/dfbench*`, `docs/scoring.md`,
`docs/submission.md`, `docs/FAQ.md`), dataset (`dataset/`), round data (`competition_data/`)
and the competition README, details PDF and media (`upstream/`) are theirs.
The public copy of this repository leaves out `dataset/dataset.h5` (75 MB); download it from the
organizers' repository into `dataset/`. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Attribution, citation, licence

Our search architecture builds on a public competition entry by Imbernoulli (MIT); see
[`technical_report/sections/attribution.tex`](technical_report/sections/attribution.tex).
Cite via [`CITATION.cff`](CITATION.cff). Our code and documentation are under the
[MIT licence](LICENSE).
