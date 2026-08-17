LATEXMK ?= latexmk
UV ?= uv

.PHONY: all figures clean

all: main.pdf

figures: figures/exp048_paper_summary.pdf figures/exp048_reset_timing.pdf figures/reset_gate_history.pdf figures/exp048_refreeze_sensitivity.pdf

figures/exp048_paper_summary.pdf figures/exp048_reset_timing.pdf figures/reset_gate_history.pdf figures/exp048_refreeze_sensitivity.pdf: scripts/plot_reset_results.py
	$(UV) run --with matplotlib --with numpy python scripts/plot_reset_results.py

main.pdf: main.tex references.bib sections/method.tex sections/evidence.tex sections/discussion.tex figures/exp048_paper_summary.pdf
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	$(LATEXMK) -C main.tex
