# Paths moved on 2026-10-18

Frozen records (catalog JSON, submission manifests, `research_artifact/src` source snapshot,
`research_artifact/evidence`, `run_data`, `.weco`, `docs/history/archive` snapshots) keep the
paths they were written with. Map them with this table.

| Old path | New path |
|---|---|
| `README.md` (organizers' competition README) | `upstream/README.md` |
| `LICENSE` (MIT, Artificial Scientist Lab) | `upstream/LICENSE` |
| `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` | `upstream/` |
| `Learn2Design_details.pdf`, `learn2design2026_with_neurips.jpg` | `upstream/` |
| `media/` | `upstream/media/` |
| `archive/` | `docs/history/archive/` |
| `docs/superpowers/` | `docs/history/agent-plans/` |
| `docs/handoffs/` | `docs/research/handoffs/` |
| `docs/concept-lab/` | `docs/explainer/concept-lab/` |
| `docs/interactive-paper/` | `docs/explainer/interactive-paper/` |
| `docs/search-explorer/` | `docs/explainer/search-explorer/` |

Added copies (originals stay in `run_data/`): `submissions/final-629/`,
`submissions/checkpoints/598-S2f/`, `submissions/checkpoints/557-CRlean-LC16/`;
snapshots of `.journal/day-review-20261011/fable-log.md` and `cleanroom/SPEC.md` in `docs/log/`.

`fix_moved_links.py FILE...` rewrites old paths and relative links in living documents.
`STATUS.md` and `research_artifact/catalog/README.md` were left untouched because another
session was editing them; run the script on them once that work is committed.
