# Multi-level simulation games

A game-theoretic model of agents that can simulate each other, each simulating the other simulating it, down to a limited depth. It extends the one-sided simulation games of Kovařík, Oesterheld and Conitzer (2024) to two-sided, nested simulation.

The current scope is narrow on purpose: a simulation reveals the action the simulated player will actually take, players are rational, and outcomes are equilibria.

## Contents

| Path | What it is |
| --- | --- |
| [docs/model-and-results.md](docs/model-and-results.md) | The model, six results, what is new, assumptions and open problems. Start here. |
| [docs/derivations-and-checks.md](docs/derivations-and-checks.md) | The argument behind each result and how it was checked. |
| [code/simulation_games_checks.py](code/simulation_games_checks.py) | Reproduces every number in the two docs. Its sections are numbered like the results. |
| [code/checks_output.txt](code/checks_output.txt) | Output of that script. |
| [code/exploration/](code/exploration/) | Exploratory runs for three or more private depth levels, with their output. These use an earlier vocabulary: "rung" for level, "cap" for depth, "ladder" for the sequence of levels. |
| [docs/archive/](docs/archive/) | The three docs of the 19 November 2026 version, superseded. |
| [code/archive/](code/archive/) | Checks for material now out of scope, with their output. |

## Running the code

```
pip install -r code/requirements.txt
python3 code/simulation_games_checks.py                   # about 5 seconds, about 400 MB of memory
python3 code/archive/out_of_scope_checks.py               # a few seconds
cd code/exploration && python3 private_depth_ladders.py   # about 6 minutes
```

## LLM experiment

The minimal experiment in [docs/minimal-experiment.md](docs/minimal-experiment.md) is implemented in [code/experiment/](code/experiment/). Run it from `code/`, with `OPENROUTER_API_KEY` set:

```
cd code
python3 -m unittest discover -s experiment/tests -t .                 # offline, under a second
python3 -m experiment.run --example-prompts                           # writes results/example_prompts/
python3 -m experiment.run --model anthropic/claude-haiku-5.5 --smoke  # 3 matches per condition, data/smoke/
python3 -m experiment.run --model anthropic/claude-haiku-5.5 --all    # Phase 0, all conditions, PD probes
python3 -m experiment.analyze                                         # results/{model}/ and results/summary_by_model.md
python3 -m experiment.transcripts                                     # results/interesting_transcripts.md
```

Results so far (Haiku 5.5, GPT-6 Luna and DeepSeek V4.1 Flash, 2 December 2026) are written up in [results/preliminary-findings.md](results/preliminary-findings.md), with curated replies in [results/transcript-highlights.md](results/transcript-highlights.md).

Add `--fake` to any run command to use a scripted offline stand-in for the API. Runs resume where they stopped, and each model has a spending cap in `code/experiment/config.py`.

## Vocabulary

| Term | Meaning |
| --- | --- |
| Level | One step of the nested simulation. A program has one rule per level, and the level-k rule sees both players' actions at every lower level. |
| Depth | The level whose action a player actually plays. |
| d | The chance that there is a level above the current one. |
| q | Reliability: the chance that a level's recorded action is the true one. |
| B | First-actor bonus, paid to the player with the smaller depth. |
| c | Price per level of depth. |
| G | In the Prisoner's Dilemma, what cooperating gives the other player. Defecting gives yourself 1. |
| Edge | The expected rock-paper-scissors payoff of the simulating or deeper player, with a win +1 and a loss −1. |

## History

**19 November 2026.** First version, written from four pages of handwritten notes and two papers (Kovařík et al. 2024; Oesterheld et al. 2023). It covered three limits on simulation: depth, whether the simulator sees an action or only a mixed strategy, and hidden private inputs.

**1 December 2026.** Revision. The folder is now the source of truth.

- Scope locked to simulation of the realised action, rational players and equilibria.
- Added: first-actor bonus and price per level, the trust-game extension, unreliable simulation in the Prisoner's Dilemma, and two verified equilibria that show why three or more private levels are not determined.
- Corrected: the solution concept is stated as programs fixed in advance; the claim that the R, P, S cycle is the best sequence against a deeper opponent is dropped, since it holds only for equally likely levels; the uniqueness claim for uncertain simulation access is narrowed; what is claimed as new is reduced.
- Moved out of scope: simulation that reveals only a mixed strategy, hidden private inputs, and anything based on bounded reasoning across levels.

Two Claude docs hold the 19 November version and have not been updated:

- [Games between agents that can simulate each other: model and main results](https://claude.ai/artifact/LALXA8DqPQrmV1bfGVvVrf)
- [Generalized simulation equilibria — executive summary](https://claude.ai/artifact/4ttKtDfRe8KtAKr9dHuuhK)

## Not included

The handwritten notes and the PDFs of the two source papers.
