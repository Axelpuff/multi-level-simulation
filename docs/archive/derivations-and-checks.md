# Derivations and checks

> **Superseded.** This is the 19 November 2026 version, kept for reference. The current write-up is [../model-and-results.md](../model-and-results.md). The checks script has since been reorganised: sections 1, 2 and 8 below are now in [../../code/archive/out_of_scope_checks.py](../../code/archive/out_of_scope_checks.py), and the rest are in [../../code/simulation_games_checks.py](../../code/simulation_games_checks.py) under new section numbers.

> Markdown copy of the "Derivations and checks" tab of [Generalized simulation equilibria — executive summary](https://claude.ai/artifact/4ttKtDfRe8KtAKr9dHuuhK#ab309785-a4a5), taken 19 Nov 2026. The script it refers to was the 19 November version of `code/simulation_games_checks.py`.

Proof sketches for the seven findings, plus answers to the open questions in the notes. Every number is reproduced by the script sent with this doc.

## Results by setting

| Setting | RPS: edge of the simulating or deeper agent | PD outcome |
| --- | --- | --- |
| One level vs none, pure-strategy simulation | 1 | Defect |
| One level vs none, mixed-strategy simulation | 0 | Defect |
| Equal depth, common knowledge | 0 | Defect |
| Opponent's depth hidden over K equally likely levels | 1/K, or 0 if 3 divides K | Defect (known ceiling) |
| Depth hidden, geometric hazard ε | max(0, ε − 1/3) for ε ≤ 1/2 | Cooperate iff ε ≤ 1 − 1/G |
| Two private types, simulator share s | 1, 2/3 or 0, switching at s = 1/3 and 2/3 | Defect (known ceiling) |
| Depth 0 with a similarity signal | 0 | Cooperate iff G ≥ 2 (uniform noise) |
| Depth chosen at cost c per level | 0 on average, each agent spends 1 − c to 1 | Defect |

Rows 4 to 6 and 8 assume pure-strategy simulation. Under mixed-strategy simulation every RPS entry is 0.

## Setup

- Base game G with payoffs u. For zero-sum G, v is the value and v̄ = min over b of max over a of u(a, b) is the simulated player's pure security level.
- An instance with budget k observes all lower-budget instances of both players: their actions under pure-strategy simulation, their mixed actions under mixed-strategy simulation. Its own computation is opaque to any instance of equal or lower budget.
- Real play is the instance at the cap. Each instance maximises expected real payoff given what it has seen.

## 1. Value of resolution

The simulator resolves the realised action with probability q and otherwise sees only the mixed strategy π:

$$
V(q) = \min_{\pi}\Big[q \sum_b \pi(b)\max_a u(a,b) + (1-q)\max_a u(a,\pi) \Big]
$$

V is a minimum of functions linear in q, so it is concave. V(0) = v by the minimax theorem and V(1) = v̄. In RPS the first term equals q for every π and the second is zero at uniform, so V(q) = q. In matching pennies with an outside option costing 0.5, V(q) = min(q, 0.5): past q = 1/2 the simulated player abandons the game for its safe action.

With an entropy budget, W(h) is the minimum over π with H(π) ≤ h of max over a of u(a, π). In RPS, W(0) = 1, W(0.918) = 1/3 at π = (1/3, 2/3, 0), and W(log2 3) = 0.

## 2. Context as a stock

One-shot, a policy can use hidden context as its randomising device, so only total unresolved bits matter. With a persistent context of H bits and temperature 0, the agent is a mixture over at most 2^H deterministic repeated-game strategies, all known to the weights-holder. Neyman and Okada show the maxmin payoff with entropy rate γ per round tends to the concavified stage value at γ. Here that makes the simulator's rate the convex envelope of W, which is piecewise linear through (0, 1), (0.918, 1/3) and (1.585, 0). With a fresh private seed each round and maximin play, nothing is learned.

## 3. Collapse under common-knowledge depth

**Equal caps.** The top instances are real, know it, and are observed by no one. Given the public history of lower rungs, their choices are independent and each must be a best response. So real play is a Nash equilibrium of G at every on-path history, and lower rungs only select among equilibria. RPS stays uniform and the PD stays at mutual defection.

**Unequal caps, L1 > L2.** P1's real instance sees P2's real action. P2's real instance sees only P1's rungs below L2, which are never real. P2 therefore moves first and observably: a pure commitment under pure-strategy simulation, a mixed commitment under mixed-strategy simulation. Depth beyond L2 + 1 adds nothing. Zero-sum games give v̄ and v respectively. In the trust game of Kovařík et al. the two cases give (Alice, Bobble) = (25, 25) and (0, 50), the latter with Bobble defecting 20% of the time.

**Your L1 vs L1 case.** The continuum "any mix of uniform and S1" is not an equilibrium once an agent can run its own level 0. It then knows what the opponent's S1 will play and beats it, so weight on S1 must be zero.

## 4. Decoy ladder

P1 is known to be deeper. P2's cap is drawn from p and hidden. P1 sees P2's whole ladder s = (s_0, ..., s_{K−1}) but not which rung is real, so it best-responds to the p-weighted mixture of the rungs. P2 chooses the ladder, so the value is

$$
\min_{s \in A^K} \max_a u\Big(a, \sum_{m} p(m) e_{s_m}\Big)
$$

This is a discrepancy problem: how close a p-weighted mixture of pure actions can get to the maximin set.

- **Uniform p, RPS.** Make the counts as equal as possible. The value is 1/K, or 0 when 3 divides K.
- **Geometric p with hazard ε, RPS.** Rung 0 alone weighs ε. For ε ≤ 1/3 a near-uniform split exists and the value tends to 0 (below 0.002 with 14 rungs). For 1/3 ≤ ε ≤ 1/2 put rung 0 on R and split the tail as (2/3 − ε, 1/3), giving ε − 1/3. For ε ≥ 2/3 the value is 2ε − 1.

Hidden depth is one more source of unresolved bits: three equally likely levels are log2 3 bits, exactly enough for RPS.

## 5. Two private types

Caps are 0 or 1, with P(cap = 1) = s and r = (1 − s)/s. Let y be my rung-0 action and x the opponent's. The rung-1 stage game is

$$
g(a_1,a_2) = s^2 u(a_1,a_2) + s(1-s) \big[u(a_1,x) - u(a_2,y)\big]
$$

| Regime | Rung-1 play | Edge over cap-0 agents |
| --- | --- | --- |
| s > 2/3 (r < 1/2) | Own rung-0 action y with probability (1 − 2r)/3, each other action with (1 + r)/3. Independent of x. | 0 |
| 1/3 < s < 2/3 | If x = y, best-respond to x. If x beats y, best-respond to x with probability α, else repeat x. If y beats x, the same with 1 − α. | (1 + α + 1 − α)/3 = 2/3 |
| s < 1/3 (r > 2) | Always best-respond to x. | 1 |

The first row follows from the opponent's indifference: the bonus for beating y must be cancelled, which fixes my play as a function of y alone. The edge in that regime is r when x beats y and −r when y beats x, so it is zero under any symmetric rung-0 play. Stage solutions are unique in every regime (LP range check in the script).

## 6. PD ladder and the common test

Take the program "cooperate at rung 0, at rung k copy the opponent's rung k − 1". Against it, defecting at rung k gains p(k), because I am real there with that probability. It costs G·p(k+1), because the opponent is real one rung up with that probability and copies me. Payoffs add across rungs, so all-cooperate is a best reply iff G·p(k+1) ≥ p(k) for every k.

With the harshest punishment, defecting at every higher rung after any defection, a first defection at rung k gains P(cap ≥ k) and costs G·P(cap > k). So full cooperation can be sustained iff the hazard P(cap = k given cap ≥ k) is at most 1 − 1/G at every k. The copy rule's condition implies this one, and both reduce to ε ≤ 1 − 1/G for a geometric prior.

If caps are bounded by K, rung K defects because it is unobserved. Rung K − 1 then faces no punishment and defects, and so on down. Every Nash equilibrium is all-defect on path.

Let ρ be the drop in the opponent's real cooperation probability per unit of my real defection probability. Cooperation is stable iff Gρ ≥ 1.

- Ladder: ρ = p(k+1)/p(k) for the copy rule and 1 − hazard for trigger strategies. Both equal 1 − ε for a geometric prior.
- Similarity-based example with uniform noise: lowering my threshold by Δ cuts my cooperation by 2Δ/ε and the opponent's by Δ/ε. So ρ = 1/2 and G ≥ 2, matching Proposition 1 of Oesterheld et al.
- Known depth: ρ = 0 for whoever is on top.

## 7. Depth race

Each agent picks a depth k at cost c per level. The deeper one sees the other's action and wins (+1, −1); equal depths tie. Against an opponent distribution p,

$$
U(k) = P(\text{opp} < k) - P(\text{opp} > k) - c k
$$

For c ≥ 1 depth 0 is an equilibrium, since deviating to depth 1 gains 1 − c ≤ 0. For c < 1, in any symmetric equilibrium:

- p(k) + p(k+1) ≤ c for every k in the support, or depth k + 1 would be a profitable deviation. So the lowest depth in the support earns at most −(1 − c).
- Depth 0 guarantees at least −1.
- The zero-sum part averages to zero by symmetry, so expected spend equals minus the payoff and lies between 1 − c and 1. The top depth lies between 2/c − 2 and 2/c.

One such equilibrium alternates p = a, c − a, a, ... on depths 0 to K, with K even and a = 1 − Kc/2. This is your first-mover-bonus model with the bonus read as a per-level delay cost.

## 8. Level-averaging

If level k best-responds only to level k − 1, the levels follow best-response dynamics, a 3-cycle in RPS. If level k best-responds to the mixture of all lower levels, the levels are fictitious play, whose empirical mixture converges to Nash in zero-sum games (Robinson 1951). By section 4, that level-mixture is exactly what a deeper opponent faces.

In biased RPS (rock beating scissors pays 2, Nash is 1/4, 1/2, 1/4) the level-k mixture stays uniform with exploitability 0.33. The fictitious-play mixture has exploitability 0.13, 0.04 and 0.01 at 30, 300 and 3,000 levels.

## Open questions in the notes

| Question in the notes | Answer |
| --- | --- |
| "> L should always mog?" | Only with pure-strategy simulation and known depths, and one extra level is enough. With mixed-strategy simulation the deeper agent gets 0 in zero-sum games. |
| "Forced best-response? Doesn't make sense when symmetrical" | Drop it. Let each real instance best-respond to what it has seen; lower levels then act as cheap talk (section 3). |
| "We never get substantial mixing over simulation levels. Do we need a prior?" | Yes. Mixing over levels appears only when depth is private (sections 4 and 5). |
| "Does arbitrary symmetrical simulation converge back to equilibrium with no simulation?" | Yes, when depths are common knowledge (section 3). |
| "Unknown context: same as temperature?" | One-shot, yes. Repeated, no: context is a stock that gets learned, a seed is a flow (section 2). |
| "Simulator gets some alpha, reduces as temp rises" | The edge falls with unresolved bits, not with temperature itself. At any positive temperature a policy can already be uniform (section 1). |
| "Random L0 init, build upwards, converge to Nash?" | In zero-sum games yes, if each level responds to all lower levels. Not if it responds only to the level below (section 8). |
| "What if models perturb their own weights?" | That adds unresolved bits. It helps in conflict and hurts wherever being predictable is the asset, as in trust games and similarity-based cooperation. |
| "First-takes-all probably collapses to L0" | Confirmed once a level costs at least the stake. Below that, the stake is dissipated instead (section 7). |
| "OpenAI may have more resources to simulate but the rogue escapee knows its internal config" | Compute buys depth, and config knowledge buys resolution. Resolution dominates: depth is worthless against an opponent with enough unresolved bits (sections 1 and 4). |

## Next steps

- Generalise sections 4 and 5 beyond RPS, as the distance from level-mixtures to the maximin set.
- Measure q and h for real LLM agents, with and without seed access.
- Add a per-level cost to private depth, which would join sections 5 and 7 with the cost model of Kovařík et al.
- Build the similarity signal from depth-0 rollouts, which would join the two papers directly.
