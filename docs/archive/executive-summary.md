# Generalized simulation equilibria — executive summary

> **Superseded.** This is the 19 November 2026 version, kept for reference. The current write-up is [../model-and-results.md](../model-and-results.md).

> Markdown copy of the "Summary" tab of [Generalized simulation equilibria — executive summary](https://claude.ai/artifact/4ttKtDfRe8KtAKr9dHuuhK), taken 19 Nov 2026. Proof sketches are in [derivations-and-checks.md](derivations-and-checks.md).

Nov 19, 2026 · Axel Soderquist

## Bottom line

The three knobs in your notes reduce to two quantities. In conflict (RPS), a simulator's edge shrinks with the bits of the opponent's play it cannot resolve, and a private seed, hidden context and hidden recursion depth all supply such bits. In cooperation (PD), what matters is whether each agent's real action can still be answered by the other, which fails as soon as one agent knows it sits at the top of the recursion.

"Edge" below is the expected RPS payoff, with a win worth +1 and a loss −1.

## Model family

An agent is public weights plus a context and a seed, and its action is a function of all three. An agent of depth L can run the opponent with budget L−1, which can run it back with budget L−2, and so on.

| Knob | Settings |
| --- | --- |
| Resolution | Pure-strategy simulation (exact action, needs the seed) or mixed-strategy simulation (rollout distribution). In between: seed resolved with probability q, or h unresolved bits. |
| Depth | Caps L1 and L2: common knowledge, or private with prior p(k) over levels. |
| Context | Known, hidden, or hidden but persistent across rounds. |

Kovařík et al. (2024) is depth (1, 0), pure-strategy, at a cost. Oesterheld et al. (2023) is depth 0 on both sides, with one noisy similarity number. Forced best response is replaced throughout by: every real instance best-responds to what it has seen.

## Findings

1. **Resolution prices simulation in conflict.** One-sided simulation of a zero-sum game pays the pure minimax value under pure-strategy simulation and only the Nash value under mixed-strategy simulation. If the seed is resolved with probability q, the edge is concave in q and equals q in RPS. With h unresolved bits it falls from 1 (0 bits) to 1/3 (0.92 bits) to 0 (1.58 bits).
2. **Hidden context is entropy, but a stock.** One-shot, a bit of hidden context is worth a bit of private seed. A persistent context at temperature 0 gets learned: 8 bits protect about 5 rounds of RPS, and over 20 rounds the simulator averages about 0.7 per round.
3. **Common-knowledge depth collapses.** At equal depth, lower-level simulations are cheap talk and real play is a Nash equilibrium: uniform in RPS, defect in the PD. At unequal depth the shallower agent is a Stackelberg leader, and one extra level is as good as ten. The deeper agent then wins RPS under pure-strategy simulation, but in trust and commitment games it is the shallower agent that gains.
4. **Hidden depth is a decoy ladder.** A deeper simulator that cannot tell which of your levels is real faces the prior-weighted mixture of your play across levels. Its RPS edge is 1/K over K equally likely levels (0 when 3 divides K), and max(0, ε − 1/3) for a geometric depth prior with hazard ε ≤ 1/2. The "boring" level-k cycle R, P, S is the optimal ladder.
5. **Simulation is self-limiting.** Let a private share s of agents simulate one level. In symmetric equilibrium their RPS edge over the rest is 1 for s < 1/3, 2/3 for 1/3 < s < 2/3, and 0 for s > 2/3. Above 2/3 they ignore the simulation and avoid their own fallback move: habryka's "blind yourself" and "be unpredictable" as equilibrium play.
6. **Cooperation needs an unknown top.** In the PD (cooperating gives G, defecting takes 1), full cooperation is an equilibrium iff every level's hazard, the chance that it is the real one, is at most 1 − 1/G. A known ceiling has hazard 1 and unravels. The same test, G × responsiveness ≥ 1, gives G ≥ 2 for the similarity-based example and fails whenever depth is known.
7. **Cheap recursion is an arms race.** If a level costs c < 1 and the deeper agent wins, agents mix over depths up to about 2/c and each spends between 1 − c and 1 in expectation. The stake is dissipated however cheap a level is. A private seed removes the race.

## What is new, and caveats

- **New, as far as I can tell.** Findings 4 and 5 and the hazard test in 6. Finding 3 generalises remarks in the Kovařík et al. papers. Findings 1, 2 and 7 restate known results (minimax, Neyman and Okada, all-pay auctions), and cooperation through a per-level stopping chance is Oesterheld (2019) and recursive joint simulation. My literature search was not exhaustive.
- **Caveats.** Numbers are for RPS and this PD. With three or more symmetric private levels the split across depth types is not pinned down: three equally likely levels have equilibria with a deeper-agent edge of 0.27 and of 0.67. Findings 3 to 6 assume agents know their budget, run their own lower levels for free, and can hide depth while weights are public.

Sources: [Kovařík, Oesterheld, Conitzer 2024](https://arxiv.org/abs/2305.11261) · Oesterheld et al. 2023, Similarity-based cooperative equilibrium (attached) · [Kovařík, Sauerberg, Hammond, Conitzer 2025](https://arxiv.org/abs/2410.14311) · [Recursive Joint Simulation in Games](https://arxiv.org/abs/2402.08128) · [Oesterheld 2019](https://doi.org/10.1007/s11238-018-9679-3) · [Neyman and Okada 2000](https://doi.org/10.1006/game.1999.0725) · [habryka, Paranoia](https://www.lesswrong.com/posts/yXSKGm4txgbC3gvNs/paranoia-a-beginner-s-guide) and [Diagonalization](https://www.lesswrong.com/posts/rmkbneSMQHZJ5Svbk/diagonalization-a-slightly-more-rigorous-model-of-paranoia)

Results by setting, proof sketches, next steps and answers to the questions in your notes: [Derivations and checks](derivations-and-checks.md)
