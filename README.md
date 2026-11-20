# Multi-level simulation games

Working files for a game-theoretic model of agents that can simulate each other. The model extends the one-sided simulation games of Kovařík, Oesterheld and Conitzer (2024) to two-sided, recursive simulation, and relates it to the similarity-based cooperation of Oesterheld et al. (2023).

Everything here was produced on 19 November 2026, starting from four pages of handwritten notes and those two papers.

## Contents

| Path | What it is |
| --- | --- |
| [docs/outside-audience-summary.md](docs/outside-audience-summary.md) | Two-page statement of the model and six results, for readers new to the idea. Start here. |
| [docs/executive-summary.md](docs/executive-summary.md) | Two-page working summary written against the notes: seven findings, what is new, caveats. |
| [docs/derivations-and-checks.md](docs/derivations-and-checks.md) | Results by setting, proof sketches for each finding, answers to the open questions in the notes, next steps. |
| [code/simulation_games_checks.py](code/simulation_games_checks.py) | Reproduces every number in the three docs. |
| [code/checks_output.txt](code/checks_output.txt) | Output of that script. |
| [code/exploration/](code/exploration/) | Ladder-game solver and exploratory runs for three or more private depth levels, with their output. |

The two summaries number their results differently. The outside-audience summary merges findings 1 and 2 of the executive summary into its result 1, so its results 2 to 6 are findings 3 to 7.

## Running the code

```
pip install -r code/requirements.txt
python3 code/simulation_games_checks.py                   # about 5 seconds
cd code/exploration && python3 private_depth_ladders.py   # about 6 minutes
```

The exploratory runs are not clean results. With three or more symmetric private depth levels, equilibrium does not pin down how payoffs split across depth types, and the script shows two selection rules giving different answers.

## Live versions

The files in `docs/` are Markdown copies of two Claude docs, taken on 19 November 2026:

- [Games between agents that can simulate each other: model and main results](https://claude.ai/artifact/LALXA8DqPQrmV1bfGVvVrf)
- [Generalized simulation equilibria — executive summary](https://claude.ai/artifact/4ttKtDfRe8KtAKr9dHuuhK), with tabs "Summary" and "Derivations and checks"

The four display formulas have their LaTeX spacing commands removed so that they render in Markdown. The text is otherwise unchanged.

## Not included

The handwritten notes and the PDFs of the two source papers.
