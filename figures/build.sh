#!/bin/sh
cd "$(dirname "$0")/src" || exit 1
for f in fig*.tex; do n=${f%.tex}
  pdflatex -interaction=batchmode -halt-on-error "$f" >/dev/null || { echo "FAIL $n"; grep -A3 '^!' $n.log; exit 1; }
  cp $n.pdf ../; pdftoppm -r 220 -png -singlefile $n.pdf ../$n; rm $n.aux $n.log $n.pdf
done
