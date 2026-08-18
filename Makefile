PYTHON ?= .venv/bin/python
PYTEST = PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 $(PYTHON) -m pytest -q -o addopts=''

.PHONY: audit test graph offline artifact report

test:
	$(PYTEST) lab/tests research_artifact/tests

graph:
	$(PYTHON) -m lab.analysis.graph research_artifact/catalog/experiments.json . research_artifact/graph

offline:
	$(PYTHON) -m lab.analysis.offline_report research_artifact/evidence/raw_snapshot.zip research_artifact/evidence/reports

artifact:
	$(PYTHON) research_artifact/tools/validate_artifact.py
	$(PYTHON) -m lab.doctor

report:
	$(MAKE) -C technical_report main.pdf

audit: graph offline test artifact report
	$(PYTHON) -m compileall -q lab research_artifact/tools technical_report/scripts
