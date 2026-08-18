LATEXMK ?= latexmk
UV ?= uv

.PHONY: all figures clean

all: main.pdf

figures: figures/exp048_paper_summary.pdf figures/exp048_reset_timing.pdf figures/reset_gate_history.pdf figures/exp048_refreeze_sensitivity.pdf figures/submission_decision_dashboard.pdf figures/all_runs_normalized_anytime.pdf

figures/exp048_paper_summary.pdf figures/exp048_reset_timing.pdf figures/reset_gate_history.pdf figures/exp048_refreeze_sensitivity.pdf: scripts/plot_reset_results.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_reset_results.py

figures/submission_decision_dashboard.pdf: scripts/plot_submission_decision.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_submission_decision.py

figures/all_runs_normalized_anytime.pdf: scripts/plot_all_runs_anytime.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_all_runs_anytime.py

main.pdf: main.tex references.bib sections/method.tex sections/evidence.tex sections/discussion.tex figures/submission_decision_dashboard.pdf figures/all_runs_normalized_anytime.pdf
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	$(LATEXMK) -C main.tex
