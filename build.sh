#!/bin/sh
cd "$(dirname "$0")" || exit 1
sh figures/build.sh || exit 1
sed -E 's#\(\.\./(figures/fig[^)]*)\.png\)#(\1.pdf)#' paper/paper.md |
pandoc -f markdown -o paper/paper.pdf --number-sections --pdf-engine=pdflatex -H paper/header.tex \
  -V fontsize=11pt -V geometry:margin=0.9in -V colorlinks=true
