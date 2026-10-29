PYTHON ?= .venv/bin/python
PYTEST = PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 $(PYTHON) -m pytest -q -o addopts=''

.PHONY: audit test graph current-graph campaign-audit offline artifact report refresh context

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
