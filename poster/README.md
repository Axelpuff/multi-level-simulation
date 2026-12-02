# Poster

`poster.tex` is the 48 × 36 in poster. `poster.pdf` is the built copy.

## Build

```
poster/build.sh
```

This checks that the needed LaTeX packages are installed, builds with pdfLaTeX, and writes `poster/poster.pdf`. Intermediate files go to `poster/build/`, which is git-ignored.

| Command | What it does |
| --- | --- |
| `poster/build.sh` | Build with the local TeX installation |
| `poster/build.sh --check` | Only check for the needed LaTeX packages |
| `poster/build.sh --docker` | Build inside the `texlive/texlive` Docker image, with no local TeX |
| `poster/build.sh --clean` | Remove build files, keeping `poster.pdf` |

Running `latexmk` inside `poster/` does the same build, because `.latexmkrc` holds the same settings.

## Requirements

- **pdfLaTeX.** The fonts are set up for it, so XeLaTeX and LuaLaTeX will not build the poster.
- **Three font packages that a minimal TeX installation leaves out:** `bitter`, `sourcesanspro` and `fontawesome5`. A full MacTeX or TeX Live has them. Otherwise:
  - TeX Live or MacTeX: `sudo tlmgr install bitter sourcesanspro fontawesome5`
  - Debian or Ubuntu: `sudo apt-get install texlive-fonts-extra`

`build.sh --check` names anything else that is missing.

## Files

- `figures/model-towers.tex`: the two towers of levels (TikZ)
- `figures/rps-timeline.tex`, `figures/pd-timeline.tex`: the threshold timelines (TikZ)
- `figures/llm-results.tex`: the two LLM plots (pgfplots), with the numbers written in the file
- `figures/llm-die.tex`: how each model uses the die (TikZ), with the counts written in the file
- `figures/seas-shield.png`: the logo
