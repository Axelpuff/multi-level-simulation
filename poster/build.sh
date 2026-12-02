#!/usr/bin/env bash
# Build poster.pdf from poster.tex. Can be run from any directory.
#
#   poster/build.sh            build with the local TeX installation
#   poster/build.sh --check    only check that the needed LaTeX packages are installed
#   poster/build.sh --docker   build inside the texlive/texlive Docker image (no local TeX needed)
#   poster/build.sh --clean    remove build files (keeps poster.pdf)
#
# The poster needs pdfLaTeX. Intermediate files go to poster/build/, which is
# git-ignored, and the finished PDF is copied to poster/poster.pdf.
set -euo pipefail
cd "$(dirname "$0")"
self=$(basename "$0")

# file that must be findable : TeX Live package that provides it
NEEDS="
scrartcl.cls:koma-script
geometry.sty:geometry
eso-pic.sty:eso-pic
lmodern.sty:lm
bitter.sty:bitter
sourcesanspro.sty:sourcesanspro
amsmath.sty:amsmath
amssymb.sty:amsfonts
fontawesome5.sty:fontawesome5
mathastext.sty:mathastext
microtype.sty:microtype
graphicx.sty:graphics
xcolor.sty:xcolor
tikz.sty:pgf
pgfplots.sty:pgfplots
tcolorbox.sty:tcolorbox
booktabs.sty:booktabs
tabularx.sty:tools
enumitem.sty:enumitem
hyperref.sty:hyperref
"

check() {
  if ! command -v pdflatex >/dev/null 2>&1 || ! command -v kpsewhich >/dev/null 2>&1; then
    echo "pdflatex was not found. Install TeX Live or MacTeX, or run: poster/build.sh --docker" >&2
    return 1
  fi
  missing=""
  for pair in $NEEDS; do
    file=${pair%%:*}
    pkg=${pair##*:}
    if ! kpsewhich "$file" >/dev/null 2>&1; then
      missing="$missing $pkg"
    fi
  done
  if [ -n "$missing" ]; then
    {
      echo "Missing LaTeX packages:$missing"
      echo
      echo "  TeX Live / MacTeX:  sudo tlmgr install$missing"
      echo "  Debian / Ubuntu:    sudo apt-get install texlive-latex-extra texlive-fonts-extra texlive-pictures latexmk"
      echo "  No TeX at all:      poster/build.sh --docker"
    } >&2
    return 1
  fi
  echo "All LaTeX packages found."
}

build() {
  check
  mkdir -p build
  ok=1
  if command -v latexmk >/dev/null 2>&1; then
    # engine and output directory come from .latexmkrc
    latexmk poster.tex >build/build.out 2>&1 || ok=0
  else
    # two passes, so that the hyperref outline file settles
    for pass in 1 2; do
      pdflatex -interaction=nonstopmode -halt-on-error -file-line-error \
        -output-directory=build poster.tex >build/build.out 2>&1 || { ok=0; break; }
    done
  fi
  if [ "$ok" != 1 ] || [ ! -s build/poster.pdf ]; then
    {
      echo "Build failed. First errors from build/poster.log:"
      grep -n -A3 -E '^(!|.*:[0-9]+: )' build/poster.log 2>/dev/null | head -20 || tail -20 build/build.out
    } >&2
    return 1
  fi
  cp build/poster.pdf poster.pdf
  # a box that is too wide usually means something sticks out of its column
  if grep -q '^Overfull \\hbox' build/poster.log; then
    echo "Warning: overfull boxes (see build/poster.log):"
    grep '^Overfull \\hbox' build/poster.log | head -5
  fi
  echo "Wrote $(pwd)/poster.pdf"
}

case "${1:-}" in
  "")       build ;;
  --check)  check ;;
  --docker)
    docker run --rm -e HOME=/tmp --user "$(id -u):$(id -g)" \
      -v "$(pwd)":/work -w /work texlive/texlive:latest bash build.sh ;;
  --clean)
    rm -rf build
    rm -f poster.aux poster.log poster.out poster.fls poster.fdb_latexmk poster.xdv poster.synctex.gz
    echo "Removed build files." ;;
  *)
    sed -n '2,7p' "$self" | sed 's/^# \{0,1\}//' >&2
    exit 2 ;;
esac
