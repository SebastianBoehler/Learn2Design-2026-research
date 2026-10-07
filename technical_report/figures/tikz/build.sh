#!/bin/sh
# Build every TikZ figure: PDF for the paper, SVG + PNG preview for the blog.
# SVG comes from pdftocairo (text becomes outlines; dvisvgm needs Ghostscript).
set -e
cd "$(dirname "$0")"
for f in fig-*.tex; do
  b="${f%.tex}"
  pdflatex -interaction=nonstopmode -halt-on-error "$f" >/dev/null
  pdftocairo -svg "$b.pdf" "$b.svg"
  pdftocairo -png -r 110 -singlefile "$b.pdf" "$b"
  rm -f "$b.aux" "$b.log"
done
