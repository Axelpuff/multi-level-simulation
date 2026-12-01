# Games between agents that can simulate each other: model and main results

> **Superseded.** This is the 19 November 2026 version, kept for reference. The current write-up is [../model-and-results.md](../model-and-results.md).

> Markdown copy of [Games between agents that can simulate each other: model and main results](https://claude.ai/artifact/LALXA8DqPQrmV1bfGVvVrf), taken 19 Nov 2026.

Nov 19, 2026 · Axel Soderquist

AI agents whose code or weights are shared can run copies of each other before acting. This note extends the one-sided simulation games of Kovařík, Oesterheld and Conitzer (2024) to two-sided, recursive simulation. It asks how outcomes depend on three limits: the depth of recursion, whether the simulator sees the opponent's realized action or only its mixed strategy, and whether the opponent's private input is known.

In zero-sum games, the benefit of simulating is determined by how much of the opponent's randomness remains unobserved. In social dilemmas, cooperation requires that no player be certain its own action is unobserved. When depths are common knowledge, recursion beyond one level has no strategic effect.

## Model

- **Base game.** Two players play a finite normal-form game once. Examples are rock-paper-scissors (+1 for a win, −1 for a loss) and a Prisoner's Dilemma in which cooperating gives the opponent b > 1 and defecting gives oneself 1.
- **Programs.** Each player submits a program with public code, whose action depends on the code, a private input and a random seed.
- **Simulation.** Player i has a depth L_i ≥ 0. A program run at depth k ≥ 1 can run the opponent's program at depth k − 1, which can run the first program at depth k − 2, down to depth 0. A run observes all runs at lower depths. Payoffs are determined by the runs at depths L_1 and L_2, called the actual players.
- **Observation.** Under pure-strategy simulation the simulator observes realized actions; under mixed-strategy simulation, only the distribution over actions.
- **Information about depth.** Depths are common knowledge, or drawn independently from a prior p and private. In the latter case a run at depth k cannot tell whether it is the actual player or a copy simulated by a deeper opponent.
- **Equilibrium.** Nash equilibrium in programs, with every run maximizing its player's expected payoff given what it has observed.

## Results

1. **Zero-sum games.** Let it be common knowledge that player 1 has depth 1 and player 2 depth 0. Under mixed-strategy simulation player 1 obtains only the value of the game. Under pure-strategy simulation it obtains min_b max_a u_1(a, b). If the realized action is observed with probability q, player 1's payoff is concave in q, and equals q in rock-paper-scissors. A private input acts as a private seed in a one-shot game, but is gradually learned in a repeated game (Neyman and Okada 2000).
2. **Common-knowledge depths.** If L_1 = L_2, the actual players know they are unobserved, so actual play is a Nash equilibrium of the base game. Lower-depth runs serve only as pre-play communication. If L_1 > L_2, player 1 observes player 2's actual play and player 2 acts as a Stackelberg leader (pure commitment under pure-strategy simulation, mixed otherwise). Only the sign of L_1 − L_2 matters.
3. **Private depth, one informed side.** Let player 1 be known to be deeper and observe player 2's realized action at every depth, but not which depth is actual. Player 1 then best-responds to the p-weighted mixture of player 2's actions across depths, and player 2 chooses these actions to bring the mixture close to a maximin strategy. In rock-paper-scissors player 1's payoff is 1 when depth is known, 1/K when p is uniform over K depths (0 if 3 divides K), and max(0, ε − 1/3) when p is geometric with parameter ε ≤ 1/2.
4. **Private depth, two types.** Let a fraction s of agents have depth 1 and the rest depth 0, with pure-strategy simulation. In the symmetric equilibrium of rock-paper-scissors, a depth-1 agent's expected payoff against a depth-0 agent is 1 for s < 1/3, 2/3 for 1/3 < s < 2/3, and 0 for s > 2/3. In the last case its action does not depend on what it observed.
5. **Cooperation.** In the Prisoner's Dilemma with depths drawn from p, mutual cooperation at every depth is an equilibrium outcome if and only if P(L = k | L ≥ k) ≤ 1 − 1/b for every k. For a geometric prior with parameter ε this is ε ≤ 1 − 1/b, the condition for cooperation in a repeated game with continuation probability 1 − ε. If p has bounded support, or depths are common knowledge, every equilibrium has mutual defection.
6. **Costly depth.** Let each player choose its depth at cost c per level in rock-paper-scissors, with the deeper player observing the other's action. For c ≥ 1 no player simulates. For c < 1, in any symmetric equilibrium each player's expected simulation cost lies between 1 − c and 1. This is its net loss relative to the game without simulation, as in an all-pay auction.

## Prior work and limitations

Results 1 and 2 build on the minimax theorem and Kovařík et al. (2024, 2025). Result 5 is a bounded-depth counterpart of the repeated-game equivalences in Oesterheld (2019) and Kovařík et al. (2024b). Similarity-based cooperation (Oesterheld et al. 2023) corresponds to depth 0 with a symmetric signal and satisfies the same condition: a unit of own defection must lower the opponent's cooperation probability by at least 1/b. Results 3 and 4 are, to our knowledge, new.

Results 3, 4 and 6 are derived for rock-paper-scissors, and result 5 for an additively separable Prisoner's Dilemma. With three or more private depth types, equilibrium payoffs by type are not unique. The private-depth results assume that depth can be hidden while code is public.

References: [Kovařík, Oesterheld and Conitzer (2024)](https://arxiv.org/abs/2305.11261) · [Kovařík, Sauerberg, Hammond and Conitzer (2025)](https://arxiv.org/abs/2410.14311) · [Kovařík, Oesterheld and Conitzer (2024b)](https://arxiv.org/abs/2402.08128) · [Oesterheld (2019)](https://doi.org/10.1007/s11238-018-9679-3) · Oesterheld et al. (2023), Similarity-based cooperative equilibrium · [Neyman and Okada (2000)](https://doi.org/10.1006/game.1999.0725)
