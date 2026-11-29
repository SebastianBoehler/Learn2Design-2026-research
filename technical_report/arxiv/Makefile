# arXiv build: pdflatex + bibtex, no shell-escape. `make` builds main.pdf; `make arxiv` packs the upload tarball
# (main.tex, main.bbl, figures) after `make figures` and `make check`.
PY ?= ../../.venv/bin/python

.PHONY: all figures check arxiv clean
all: main.pdf

figures: fig_result.pdf fig_coarse.pdf
fig_result.pdf fig_coarse.pdf: figures.py ../../docs/publications/pubstyle.py
	$(PY) figures.py

main.pdf: main.tex references.bib fig_result.pdf fig_coarse.pdf
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	bibtex main
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	pdflatex -interaction=nonstopmode -halt-on-error main.tex

check:
	python3 ../../docs/publications/check_numbers.py main.tex

arxiv: main.pdf check
	tar czf arxiv-upload.tar.gz main.tex main.bbl fig_result.pdf fig_coarse.pdf
	@echo "arxiv-upload.tar.gz: upload only after the release checklist in RELEASE.md is done"

clean:
	rm -f main.aux main.log main.out main.blg main.pdf arxiv-upload.tar.gz
