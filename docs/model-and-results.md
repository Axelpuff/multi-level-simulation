# Games between agents that can simulate each other: model and results

1 December 2026 · Axel Soderquist

AI agents whose weights are shared can run copies of each other before acting. This note studies what happens when both sides can do this, each simulating the other simulating it, down to a limited depth. It extends the one-sided simulation games of Kovařík, Oesterheld and Conitzer (2024).

The scope is deliberately narrow. A simulation reveals the action the simulated player will actually take, players are rational, and outcomes are equilibria. Simulation that reveals only a mixed strategy, and models of bounded reasoners, are out of scope (last section).

**Main points**

- With known depths, nesting adds nothing beyond one level. Equal depths give back the base game. Unequal depths give a leader-follower game with the shallower player leading.
- New equilibria appear only when something is uncertain or costly: the other player's depth, the reliability of a simulation, or the price and delay of simulating deeper.
- In RPS, private depth and a price or first-actor bonus each keep the shallower player from being dominated. In the trust game the shallower trustee is already in the best position, and a price, a bonus or an unreliable simulation erodes cooperation.

Every number below is reproduced by [`code/simulation_games_checks.py`](../code/simulation_games_checks.py), whose section numbers match the result numbers here. Derivations are in [derivations-and-checks.md](derivations-and-checks.md).

## Model

**Base game.** Two players play a finite game once. There are three running examples.

- **Rock-paper-scissors (RPS).** A win is +1 and a loss −1. The *edge* is the expected RPS payoff of the simulating or deeper player: 1 means it always wins, 0 means simulation bought nothing.
- **Prisoner's Dilemma (PD).** Cooperating gives the other player G > 1. Defecting gives yourself 1.
- **Trust game** (Kovařík et al.). Alice trusts or walks out, and Bobble cooperates or defects. Payoffs (Alice, Bobble) are (25, 25) for trust and cooperate, (−100, 150) for trust and defect, and (0, 0) if Alice walks out.

**Programs and levels.** Each player fixes a program in advance. A simulator can read the program and its random seed, so a simulation reproduces exactly what the program does. A program is a sequence of rules, one per level k = 0, 1, 2, …

- The level-0 rule is a distribution over actions.
- The level-k rule takes the realised actions of both players at every level below k and returns a distribution over actions.
- There is one draw per level, and it is the same whoever computes it.

**Depth.** Player i has a depth L_i and actually plays its level-L_i draw. To compute it, the player runs the opponent's program at depth L_i − 1, which runs the player's own program at depth L_i − 2, and so on down. A level never sees the opponent's draw at its own level or above. Two players of equal depth therefore never see each other's actual action.

**What players know about depth.** Depths are either known to both players or private. Private depths are drawn independently from a known distribution. Write d for the chance that there is a level above the current one, P(L > k | L ≥ k).

**Equilibrium.** A pair of programs such that neither player can raise its expected payoff by fixing a different program. Programs are chosen before depths are drawn. The level-k rule is both what a depth-k player actually plays and what a deeper opponent sees when it simulates that player, so a run cannot act differently when it is the actual player.

**Two extensions.**

- **Reliability q.** Each level's recorded action is the true one with probability q (result 5).
- **Price c and bonus B.** Players choose their depth. Each level costs c, and the shallower player acts first and receives a bonus B (result 6).

## Results

### 1. Known depths add nothing beyond one level

- **Equal depths.** The two actual runs never see each other, and both know it. Actual play is therefore an equilibrium of the base game, whatever the lower levels did. Lower levels can serve only as a shared coin for choosing among base-game equilibria.
- **Unequal depths.** The deeper player sees the shallower player's actual action. The shallower player in effect moves first and is seen. This is the leader-follower game of Kovařík et al., and depth beyond one extra level changes nothing.

| Game | Equal depths | One player deeper |
| --- | --- | --- |
| RPS | Uniform play, edge 0 | The deeper player always wins, edge 1 |
| PD | Both defect | Both defect |
| Trust game | Alice walks out, (0, 0) | Alice deeper: (25, 25). Bobble deeper: (0, 0) |

Being shallower is fatal in RPS and necessary in the trust game, where cooperation needs Bobble to be the one who is seen.

### 2. Private depth in rock-paper-scissors

**(a) Uncertain simulation access.** A share s of agents have depth 1 and the rest depth 0, privately.

| Share s that can simulate | Edge of depth 1 over depth 0 | What a depth-1 agent does |
| --- | --- | --- |
| Below 1/3 | 1 | Beats the opponent's level-0 move |
| 1/3 to 2/3 | 2/3 | Mixes between beating that move and repeating it |
| Above 2/3 | 0 | Ignores the simulation, and plays its own level-0 move with probability (3s − 2)/(3s) |

Above 2/3, a depth-1 opponent has seen my level-0 move and knows I may really be depth 0. Playing that move less often at level 1 makes my overall play uniform again. This works only when at most 1/3 of agents are depth 0, and when both sides do it, simulation is worthless.

The level-1 rules are unique given uniform play at level 0. Uniform level-0 play is an equilibrium, but it is not shown to be the only one.

**(b) One informed side.** One player is known to be deeper. It sees the other player's move at every level but not which level is actual, so it faces the average of those moves, weighted by the depth distribution. The hidden player chooses its sequence of moves to make that average hard to beat.

- With K equally likely levels the edge is 1/K, and 0 when 3 divides K.
- When the hidden depth is k with probability ε(1 − ε)^k, the edge is about 0 for ε ≤ 1/3, ε − 1/3 for 1/3 ≤ ε ≤ 1/2, and 2ε − 1 for ε ≥ 2/3.

| ε (chance of depth 0) | Edge | A best sequence for the hidden player |
| --- | --- | --- |
| 0.4 | 0.07 | R, S, P, S, P, P, … |
| 0.5 | 0.17 | R, S, P, S, P, S, … |
| 0.6 | 0.27 | R, S, S, P, P, P, … |
| 0.8 | 0.60 | R, S, S, S, … |

**(c) Three or more private levels on both sides.** The outcome is not determined. Equilibrium fixes each player's expected payoff before it learns its depth, which is zero, but not how that splits by depth. With three equally likely levels there is an equilibrium where deeper players have an edge of 0.19 to 0.32, and another where depth-0 players always lose and depths 1 and 2 tie.

### 3. Private depth in the trust game

**(a) Bobble unsure whether Alice can simulate.** A share s of Alices can simulate, privately.

- At s ≥ 5/6, Bobble always cooperates. An Alice who cannot simulate trusts blindly and gets the same 25 as one who can.
- Below 5/6, Bobble cooperates 80% of the time. Simulating Alices get 20, blind Alices get 0, and Bobble gets 30s.

**(b) Alice unsure whether Bobble is deeper than her simulation.** A deeper Bobble shows her a cooperative shallow copy and defects for real. If a share a of Bobbles are deeper, trust survives only while a ≤ 20%. Above that Alice walks out and both get 0.

Hidden depth helps the shallow truster in (a) and the deep trustee in (b). The second is the failure mode: it is a trustee that knows it is being simulated.

### 4. Cooperation in the Prisoner's Dilemma needs private depth

Take the *trigger rule*: cooperate at level 0, and at every higher level cooperate unless some lower level of either player shows a defection.

- With private depth, both players using the trigger rule is an equilibrium exactly when d ≥ 1/G at every level. With G = 3, every level needs at least a 1/3 chance of a level above it.
- Levels work like rounds of a repeated game. What I do at level k is seen by the opponent's higher levels, and d plays the role of the chance that the game continues.
- A known maximum depth is a known last round. The top level defects because nobody sees it, then the level below, and so on down. Known depths give the same result.
- The result needs programs fixed in advance. If each depth could choose for itself, knowing it is the actual player, cooperation would unravel from the deepest levels down.

### 5. Unreliable simulation

Keep the setting of result 4 with the same d at every level, and let each level's recorded action be correct only with probability q. Both players see the same record.

| What a failed simulation shows | Condition for cooperation | With G = 3 | Cooperation in equilibrium |
| --- | --- | --- | --- |
| Nothing incriminating (blank, or a copy that realises it is simulated and behaves) | d ≥ 1 / (1 + q(G − 1)) | q = 0.5 needs d ≥ 0.50. q = 0.1 needs d ≥ 0.83 | Still full |
| A random action, so false "defect" readings occur | d × (1 + q)/2 × (Gq + (1 − q)/2) ≥ 1 | q = 0.9 needs d ≥ 0.38. q = 0.5 needs d ≥ 0.76. Impossible below q = 0.38 | Erodes with depth |

- **Failures that only hide defections** weaken the punishment but never trigger it wrongly. Any q above zero supports cooperation if d is high enough.
- **Random failures** add false alarms, and one false alarm ends cooperation at every level above it. A player whose depth is k cooperates with probability ((1 + q)/2)^(2k).
- **Random failures create a tension.** Incentives need d high, but high d means more levels where something can go wrong. At q = 0.9, 91% of players actually cooperate when d = 0.5, and 53% when d = 0.9.
- **Random failures put a floor on q**, which is 0.38 for G = 3 and 0.54 for G = 2.

Result 3(b) is the trust-game version of the first row: there, trust needs q ≥ 80%.

### 6. Price per level and first-actor bonus

**RPS.** Each player privately picks a depth. The deeper one wins the base game, the shallower one acted first and gets the bonus B, and each pays c per level. Equal depths tie and split the bonus.

- **Bonus alone is all-or-nothing.** Below B = 2 everyone goes to the maximum depth available. Above it everyone stays at depth 0. The threshold is twice the stake.
- **With a price,** everyone stays at depth 0 once c + B/2 ≥ 1.
- **Below that,** players randomise over depths up to about (2 − B)/c. Every depth earns the same as a depth-0 player, so what deep players win is spent on depth.
- **If the deeper player's edge is e, not 1,** the depth-0 condition becomes c + B/2 ≥ e. Result 2 gives reasons for e to be below 1.

| Bonus B | Price c | Depths used | Payoff at every depth |
| --- | --- | --- | --- |
| 0 | 0.1 | 0 to 18 | −0.90 |
| 1 | 0.1 | 0 to 8 | +0.10 |
| 1.5 | 0.1 | 0 to 4 | +0.55 |
| 1.9 | 0.1 | 0 only | +0.95 |

**Trust game.** Depth is not a contest here, because only Alice gains from it, so a price or bonus only erodes cooperation.

- With a price c on Alice's simulation, Bobble defects with probability c/100 and Alice simulates 5/6 of the time. This is the model of Kovařík et al.: at c = 7 Alice nets 16.25 and Bobble 25.
- Alice's gain reaches zero at c = 20, and above that trust collapses.
- A bonus B acts like a price of B/2 on Alice, who gives up her half by waiting to simulate.

## What is new and what is known

- **Known.** The leader-follower outcome of one-sided simulation and the price of simulation in the trust game are from Kovařík et al. (2024). Result 3(a) restates their mixed equilibrium with the share of simulators fixed from outside. Cooperation through nested simulation with a chance of stopping is from Oesterheld (2019) and Kovařík et al. (2024b), who show the equivalence to a repeated game. That noisy observation undermines a first mover's advantage is from Bagwell (1995). Paying for information about an opponent's action is studied by Solan and Yariv (2004) and Young and Belmonte (2020). The equilibrium in result 6 has the form of an all-pay auction.
- **Short extensions of known results.** Result 1 for equal depths and for depth beyond one level. Result 4 for a general depth distribution.
- **New, as far as the search found.** Results 2 and 3(b). The conditions in result 5. The thresholds in result 6 that combine a first-actor bonus with a price and with a reduced edge.
- **Not found.** A model that combines nested mutual simulation with a reliability parameter and a timing bonus.
- **The search was limited** to about a dozen queries. Only the two papers marked ‡ below were read in full; the note after each of the others says how much of it was read.

Simulation awareness can be measured in current models (Needham et al. 2025; Heidari et al. 2026), which suggests q could be estimated in an experiment.

## Assumptions and open problems

**Assumptions the results rest on**

- Programs are fixed in advance. Results 2(b), 2(c) and 4 depend on this. Result 2(a) does not.
- A player can hide its depth while its program is public.
- In result 5 both players see the same record of each level. With real nested tool calls each player's errors would be private.
- In result 6 the deeper player wins outright, which ignores the protection in result 2. The mixed equilibrium is constructed, not shown to be unique.
- Numbers are for RPS, an additive PD and one trust game.

**Open problems**

- First-actor bonus and private depth solved together, so that the depth distribution and the edge determine each other.
- The nested trust game with both depths hidden, where Alice can go deeper to catch deeper Bobbles.
- Private simulation errors in result 5, and rules more forgiving than the trigger rule.
- Results 2(a) and 2(b) beyond RPS.
- Two-sided uncertain access in games where the leader gains, such as chicken.

## Out of scope

- **Simulation that reveals only a mixed strategy.** In a zero-sum game the simulator then earns only the ordinary value of the game. Kovařík et al. (2025) study this case. The 19 November version of this note also covered partial knowledge of the seed and hidden private inputs.
- **Bounded reasoners.** Level-k and cognitive hierarchy models also stack levels, but their players hold beliefs that need not be correct. With rational players the levels collapse, which is result 1.

Both are kept in [archive/](archive/) and [`code/archive/`](../code/archive/).

## References

- ‡ [Kovařík, Oesterheld and Conitzer (2024), Game theory with simulation of other players](https://arxiv.org/abs/2305.11261)
- ‡ Oesterheld, Treutlein, Grosse, Conitzer and Foerster (2023), Similarity-based cooperative equilibrium, NeurIPS
- [Kovařík, Oesterheld and Conitzer (2024b), Recursive joint simulation in games](https://arxiv.org/abs/2402.08128) (abstract)
- [Kovařík, Sauerberg, Hammond and Conitzer (2025), Game theory with simulation in the presence of unpredictable randomisation](https://arxiv.org/abs/2410.14311) (first half)
- [Oesterheld (2019), Robust program equilibrium](https://doi.org/10.1007/s11238-018-9679-3) (from memory)
- [Bagwell (1995), Commitment and observability in games](https://econpapers.repec.org/RePEc:eee:gamebe:v:8:y:1995:i:2:p:271-280) (abstract)
- [Solan and Yariv (2004), Games with espionage](https://econpapers.repec.org/RePEc:eee:gamebe:v:47:y:2004:i:1:p:172-199) (citation only)
- [Young and Belmonte (2020), Oracle games](https://arxiv.org/abs/2002.08309) (abstract)
- [Needham et al. (2025), Large language models often know when they are being evaluated](https://arxiv.org/abs/2505.23836) (abstract)
- [Heidari, Memarian and Rabusseau (2026), Evaluation awareness in language models](https://arxiv.org/abs/2608.21766) (abstract)
