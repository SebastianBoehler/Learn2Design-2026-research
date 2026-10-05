LATEXMK ?= latexmk
UV ?= uv
PYTHON ?= ../.venv/bin/python

.PHONY: all figures current-figures clean

all: main.pdf

figures: figures/exp048_paper_summary.pdf figures/exp048_reset_timing.pdf figures/reset_gate_history.pdf figures/exp048_refreeze_sensitivity.pdf figures/submission_decision_dashboard.pdf figures/all_runs_normalized_anytime.pdf

figures/exp048_paper_summary.pdf figures/exp048_reset_timing.pdf figures/reset_gate_history.pdf figures/exp048_refreeze_sensitivity.pdf: scripts/plot_reset_results.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_reset_results.py

figures/submission_decision_dashboard.pdf: scripts/plot_submission_decision.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_submission_decision.py

figures/all_runs_normalized_anytime.pdf: scripts/plot_all_runs_anytime.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_all_runs_anytime.py

CURRENT_INPUTS = scripts/plot_current_results.py scripts/plot_search_reasoning.py ../lab/search_view/curves.py ../lab/search_view/paper.py ../lab/search_view/paper.html ../lab/search_view/publication_style.py requirements-figures.txt

current-figures:
	$(PYTHON) scripts/plot_current_results.py

figures/architecture_anytime.pdf figures/search_reasoning.pdf tables/architecture_endpoints.tex: $(CURRENT_INPUTS)
	$(PYTHON) scripts/plot_current_results.py

main.pdf: main.tex references.bib sections/problem_geometry.tex sections/night_evidence.tex sections/review_discussion.tex figures/search_reasoning.pdf ../docs/research/figures/night-profile/curves.pdf ../docs/research/figures/night-profile/mechanism-resources.pdf
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	$(LATEXMK) -C main.tex
