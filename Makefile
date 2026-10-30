PYTHON ?= .venv/bin/python
PYTEST = PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 $(PYTHON) -m pytest -q -o addopts=''

.PHONY: audit lint format release-export test graph current-graph campaign-audit offline artifact report refresh context

# Code not frozen by recorded source hashes; campaign and experiment sources stay byte-identical.
RUFF ?= ruff
LINT_PATHS = conftest.py tools/gravitune_*.py $(wildcard tools/release lab/tests/test_release_export.py) research_artifact/tools concept_lab technical_report/citation_audit \
	technical_report/submission-20261104 lab/realistic_noise lab/stability lab/mechanism lab/finesse_check

lint:
	$(RUFF) check $(LINT_PATHS)
	$(RUFF) format --check $(LINT_PATHS)

format:
	$(RUFF) format $(LINT_PATHS)
	$(RUFF) check --fix $(LINT_PATHS)

# Public fresh-history copy (see docs/release/); OUT must be a new directory outside this repo.
release-export:
	$(PYTHON) tools/release/export.py $(OUT)

test:
	$(PYTEST) lab/tests research_artifact/tests tests concept_lab/tests

graph:
	$(PYTHON) -m lab.analysis.graph research_artifact/catalog/experiments.json . research_artifact/graph

current-graph:
	$(PYTHON) -m lab.analysis.current_graph build

campaign-audit:
	$(PYTHON) -m lab.analysis.current_graph audit

offline:
	$(PYTHON) -m lab.analysis.offline_report research_artifact/evidence/raw_snapshot.zip research_artifact/evidence/reports

artifact:
	$(PYTHON) research_artifact/tools/validate_artifact.py
	$(PYTHON) -m lab.doctor
	$(MAKE) campaign-audit

report:
	$(MAKE) -C technical_report main.pdf

refresh: graph offline report

context:
	$(PYTHON) -m lab.research_context

audit: test artifact
	$(PYTHON) -m compileall -q lab research_artifact/tools technical_report/scripts
