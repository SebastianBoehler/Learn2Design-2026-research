# Third-party notices

## Learn2Design 2026 organizer repository

`learn2design/`, `tools/validate_submission.py`, `tests/test_validate_submission.py`,
`dataset/`, `competition_data/`, `docs/dfbench/`, `docs/dfbench_overview.md`, `docs/FAQ.md`,
`docs/scoring.md`, `docs/submission.md`, `docs/evaluation-environment.md`,
`docs/sensitivity_loss_explorer.html` and everything under `upstream/` come from
<https://github.com/artificial-scientist-lab/Learn2Design-2026> (some docs carry small edits
from us). They are distributed under the MIT License, Copyright (c) 2026 Artificial Scientist
Lab; the full text is in [`upstream/LICENSE`](upstream/LICENSE).

## Imbernoulli/Learn2Design-2026

Our pre-557 competition packages and the builders that produced them
(`lab/reset_age/submission_package.py`, `lab/round3_package/build.py`, and the packaged
`submission.py` files under `run_data/` and `research_artifact/evidence/`) contain modified
portions of `submission/parallel_adam_submission.py` from
<https://github.com/Imbernoulli/Learn2Design-2026>, commit
`8a9fa0f41bc922d88beeb007c6ac232a26eb4651`, a fork of the organizer repository distributed
under the MIT License, Copyright (c) 2026 Artificial Scientist Lab (text in
[`upstream/LICENSE`](upstream/LICENSE)). Submissions 557 onward (`submissions/final-629/`,
`submissions/checkpoints/`) are clean-room implementations written from
[`docs/log/cleanroom-spec.md`](docs/log/cleanroom-spec.md) and contain no copied code.
See `technical_report/sections/attribution.tex` for what we took and what we added.

## Dependencies

Differometor and dfbench (MIT) are installed as dependencies and not vendored.
