# latexmk settings for the poster, so that a plain `latexmk` in this folder
# (or an editor that calls latexmk) builds it the same way as build.sh.

# The fonts are set up for pdfLaTeX. XeLaTeX and LuaLaTeX will not build it.
$pdf_mode = 1;
$pdflatex = 'pdflatex -interaction=nonstopmode -halt-on-error -file-line-error %O %S';

@default_files = ('poster.tex');

# Keep intermediate files out of the way. The PDF is built as build/poster.pdf
# and copied next to poster.tex after a successful run.
$out_dir = 'build';
$success_cmd = 'cp build/poster.pdf poster.pdf';
