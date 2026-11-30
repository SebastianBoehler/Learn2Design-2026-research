# arXiv build: pdflatex + bibtex, no shell-escape. `make` builds main.pdf; `make arxiv` packs the upload tarball
# (main.tex, main.bbl, figs/*.pdf) after `make check`. `make figures` re-renders the figures in the poster look
# (needs Chrome via Playwright, Ghostscript, pdftoppm and network for Google Fonts); the PDFs are committed.
FIGPY ?= python3
FIGS := $(addprefix figs/,F1-task.pdf F2-transfer.pdf F3-method.pdf F4-result.pdf F5-solver.pdf F6-coarse.pdf F7-physics.pdf F8-bands.pdf)

.PHONY: all figures stats check arxiv clean
all: main.pdf

figures:
	$(FIGPY) paperfigs.py

stats:
	$(FIGPY) figures.py

main.pdf: main.tex references.bib $(FIGS)
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	bibtex main
	pdflatex -interaction=nonstopmode -halt-on-error main.tex
	pdflatex -interaction=nonstopmode -halt-on-error main.tex

check:
	python3 ../../docs/publications/check_numbers.py main.tex

arxiv: main.pdf check
	tar czf arxiv-upload.tar.gz main.tex main.bbl $(FIGS)
	@echo "arxiv-upload.tar.gz: upload only after the release checklist in RELEASE.md is done"

clean:
	rm -f main.aux main.log main.out main.blg main.pdf arxiv-upload.tar.gz
