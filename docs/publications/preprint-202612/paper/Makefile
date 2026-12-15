# Build the December 2026 paper. Run `make data` from here to regenerate numbers and figures first.
REPO := ../../../..
PY := .venv/bin/python

# F1-F4 and figdata.tex: figures_story.py (needs design-data.json from `make physics`); F5-F6: figures.py.
FIGS := figs/F1-design.pdf figs/F2-resonance.pdf figs/F3-result.pdf figs/F4-ladder.pdf figs/F5-branching.pdf figs/F6-paired.pdf

all: main.pdf

main.pdf: main.tex experiments.tex appendix.tex table-solver.tex references.bib numbers.tex figdata.tex table-arms.tex $(FIGS)
	latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

data:
	cd $(REPO) && $(PY) docs/publications/preprint-202612/paper/analysis.py && $(PY) docs/publications/preprint-202612/paper/solver_comparison.py \
	  && $(PY) docs/publications/preprint-202612/paper/figures.py \
	  && $(PY) docs/publications/preprint-202612/paper/figures_story.py

# Reference-simulator physics of our best designs (CPU, about ten minutes); writes design-data.json.
physics:
	cd $(REPO) && JAX_PLATFORMS=cpu $(PY) docs/publications/preprint-202612/paper/design_data.py

bundle: main.pdf
	rm -rf arxiv && mkdir -p arxiv/figs
	cp main.tex experiments.tex appendix.tex table-solver.tex main.bbl numbers.tex figdata.tex table-arms.tex arxiv/ && cp $(FIGS) arxiv/figs/
	COPYFILE_DISABLE=1 tar -czf arxiv-upload.tar.gz -C arxiv .

clean:
	latexmk -C main.tex; rm -rf arxiv arxiv-upload.tar.gz

.PHONY: all data physics bundle clean
