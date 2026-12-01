# Derivations and checks

1 December 2026 · Companion to [model-and-results.md](model-and-results.md)

Each section gives the argument behind one result and says how it was checked. Section numbers match the result numbers and the sections of [`code/simulation_games_checks.py`](../code/simulation_games_checks.py). Its output is in [`code/checks_output.txt`](../code/checks_output.txt).

## How each result was established

| Result | Established by | Not established |
| --- | --- | --- |
| 1. Known depths | Argument. Script confirms the RPS values and the two-action games. | |
| 2(a). Uncertain access, RPS | Exact solver, plus the argument below. Level-1 rules shown unique by linear programming. | That level-0 play must be uniform. |
| 2(b). One informed side | Exhaustive search over sequences of 14 levels. Formula proved for 1/3 ≤ ε ≤ 1/2 and ε ≥ 2/3. | A formula for 1/2 < ε < 2/3. |
| 2(c). Three private levels | Two equilibria computed, each verified by an exact best-reply calculation. | The full set of equilibria. |
| 3. Trust game, private depth | Arithmetic on the payoff table, with equilibrium conditions checked by script. | The nested version with both depths hidden. |
| 4. Cooperation in the PD | Argument. Script confirms the threshold by brute force. | |
| 5. Unreliable simulation | Closed forms from a two-state recursion, matched by direct computation. | Private errors. Rules other than the trigger rule. |
| 6. Price and bonus | A constructed equilibrium, with deviations checked by script. Bounds by argument. | Uniqueness. |

## Notation

- u is the base-game payoff. In RPS, "x beats y" means the player of x wins.
- a_i(k) is player i's draw at level k. L_i is player i's depth.
- p(k) is the probability that a private depth equals k, and d = P(L > k | L ≥ k) is the chance of a level above level k. When d is the same at every level, p(k) = (1 − d) d^k.
- A player's expected payoff is taken before depths are drawn. A program is the whole sequence of level rules.

## 1. Known depths

**Equal depths.** Both actual runs are at the top level. Each sees only lower levels, and each knows that nobody sees it. Given the lower-level draws, which both runs see, the two actual choices are independent and each must be a best reply to the other. So actual play is an equilibrium of the base game after every history that occurs. The lower levels are never actual, so they matter only as a signal both players see.

- RPS has one equilibrium, uniform play.
- In the PD defecting is always better.
- In the trust game every equilibrium has Alice walking out.

**Unequal depths, L_1 > L_2.** Player 1's actual run sees player 2's actual draw. Player 2's actual run sees only player 1's levels below L_2, none of which is actual. Player 2 therefore moves first and is seen, and picks the action whose best reply suits it best. Levels above L_2 + 1 show player 1 nothing more that matters.

- RPS: player 1 wins every time.
- Trust game, Alice deeper: Bobble cooperates, because being seen cooperating earns 25 and being seen defecting earns 0.
- Trust game, Bobble deeper: Alice is the one who is seen. Trust would be met with defection, so she walks out.
- PD: the follower defects whatever it sees, so the leader defects too.

The unequal case is Proposition 7(i) of Kovařík et al. (2024) for free simulation.

*Check.* Section 1: RPS values 0, +1 and +1 for depths (1, 1), (1, 0) and (2, 0). The two-action games are solved by enumeration.

## 2. Private depth in rock-paper-scissors

### (a) Uncertain simulation access

A share s of agents have depth 1. Let y be my level-0 draw and x the opponent's. Every depth-1 run has seen both. If I am depth 1 and play a, and a depth-1 opponent plays b, my payoff is

$$
(1-s) u(a,x) + s u(a,b)
$$

because the opponent is depth 0 with probability 1 − s and then plays x. The two level-1 rules therefore play the zero-sum game

$$
g(a,b) = s^2 u(a,b) + s(1-s)\big[u(a,x) - u(b,y)\big].
$$

**Above s = 2/3.** A depth-1 opponent has seen y. From its side I play y for certain if I am depth 0, and my level-1 mix otherwise. It cannot exploit me only if my overall play is uniform:

$$
(1-s) + s P(y) = \tfrac13 \quad\Longrightarrow\quad P(y) = \frac{3s-2}{3s},
$$

with the other two moves at 1/(3s) each. This needs P(y) ≥ 0, which is s ≥ 2/3. The opponent does the same about x, so seeing x tells me nothing about its actual move and my rule ignores x. Against a depth-0 opponent this rule earns (1 − s)/s when x beats y and loses the same amount when y beats x, which averages to zero.

**Below s = 1/3.** Beat x. The risky case is when y beats x, because beating x then means replaying y, which a depth-1 opponent beats. That earns (1 − s) − s, while playing x itself earns s. Beating x is better exactly when s < 1/3.

**Between.** The level-1 rule mixes between beating x and repeating x. The edge is 1 when x = y, and the edges in the other two cases sum to 1, so the average is 2/3.

Level 1 is the top level and nobody sees it, so this result does not depend on programs being fixed in advance.

*Check.* Section 2(a): the solver gives 1, 2/3 and 0 on either side of 1/3 and 2/3. For every pair (x, y) the range of the edge over all optimal level-1 rules is a single point. At s = 0.8 the solver's rule is (1/6, 5/12, 5/12), matching the formula.

### (b) One informed side

Player 1 is known to be deeper. Player 2's depth is drawn from p and hidden. Player 1 sees player 2's draw at every level but not which is actual, so it best-responds to the p-weighted mix of those draws. Player 2 fixes the sequence s_0, s_1, … in advance, so the edge is

$$
\min_{s} \max_a u\Big(a, \sum_m p(m) e_{s_m}\Big).
$$

**Equally likely levels.** Spread the levels over R, P and S as evenly as possible. The edge is 1/K, and 0 when 3 divides K.

**Depth k with probability ε(1 − ε)^k.** Let level 0 play R, and let w_R, w_P, w_S be the total weights, so w_R ≥ ε.

- *Lower bound.* Playing P earns player 1 w_R − w_S, and playing R earns w_S − w_P. Twice the first plus the second is 3w_R − 1, so the larger of the two is at least w_R − 1/3 ≥ ε − 1/3.
- *1/3 ≤ ε ≤ 1/2.* The bound is reached by putting weight exactly 1/3 on S and 2/3 − ε on P. Such a split exists, given unboundedly many levels, because for ε ≤ 1/2 each level weighs no more than all the levels above it together.
- *ε ≥ 2/3.* Put every level above level 0 on S. Playing P then earns 2ε − 1, which is the best player 1 can do.
- *ε ≤ 1/3.* A near-uniform split exists. The computed edge is below 0.002 with 14 levels.
- *1/2 < ε < 2/3.* No formula. The computed edge at ε = 0.6 is 0.272.

| ε | Computed edge | A best sequence (first 8 levels) |
| --- | --- | --- |
| 0.25 | 0.000 | R S P P S P S R |
| 0.4 | 0.067 | R S P S P P P P |
| 0.5 | 0.167 | R S P S P S P S |
| 0.6 | 0.272 | R S S P P P P P |
| 0.8 | 0.600 | R S S S S S S S |

Level 0 carries the most weight and player 1 wants to beat it with P. The higher levels answer with S, plus enough P to stop a switch to R.

*Check.* Section 2(b): exhaustive search over all 3^14 sequences, with the distribution cut off at 14 levels. For K ≤ 4 the exact solver gives the same values.

### (c) Three equally likely private levels on both sides

The game is zero-sum and symmetric, so each player's expected payoff is zero. That does not fix the payoff of one depth against another. The solver has to choose among equally good strategies at each stage, and two ways of choosing give two equilibria.

| | Equilibrium A | Equilibrium B |
| --- | --- | --- |
| Level 0 | Uniform | Always R |
| Level 1 | Mixed, depends on both level-0 draws | Always P |
| Level 2 | Mixed | P |
| Depth 1 against depth 0 | +0.185 | +1 |
| Depth 2 against depth 0 | +0.309 | +1 |
| Depth 2 against depth 1 | +0.321 | 0 |

- Both are equilibria: against either, no other program earns more than zero.
- With three equal levels the level-0 rule can be anything. The level-0 stage game, counting later play, is zero in every cell.
- In B a depth-0 player always loses to deeper players, and the same program recoups that when its depth is 1 or 2. This is possible because the program is chosen as a whole.
- If each depth chose for itself, B would fail. A depth-0 player switching to P would earn at least 0 where it earned −0.667.

*Check.* Section 2(c). The exploratory runs in [`code/exploration/`](../code/exploration/) show the same ambiguity for four to six levels.

## 3. Private depth in the trust game

### (a) Bobble unsure whether Alice can simulate

A share s of Alices simulate and trust exactly when they see cooperation. Let t be the chance that a blind Alice trusts, and g the chance that Bobble cooperates.

- Bobble earns 25(s + (1 − s)t) from cooperating and 150(1 − s)t from defecting.
- A blind Alice earns 25g − 100(1 − g) from trusting and 0 from walking out.

If blind Alices trust (t = 1), Bobble cooperates when 25 ≥ 150(1 − s), which is s ≥ 5/6. Blind trust is then correct, so this is an equilibrium.

Below 5/6 both mix. A blind Alice is indifferent when g = 0.8. Bobble is indifferent when t = s / (5(1 − s)). Simulating Alices earn 25g = 20, blind Alices earn 0, and Bobble earns 30s.

The threshold 5/6 is 1 − 25/150, the simulation probability in the mixed equilibrium of Kovařík et al.

### (b) Alice unsure whether Bobble is deeper than her simulation

Alice simulates Bobble at some depth and sees a cooperating copy. With probability a the actual Bobble is deeper, and his actual move is seen by nobody, so he defects. Trusting earns 25(1 − a) − 100a, which is non-negative exactly when a ≤ 0.2. Above that Alice walks out. A deeper Bobble cannot restore trust by cooperating sometimes, because whenever Alice trusts at all he prefers to defect.

*Check.* Section 3: the equilibrium conditions hold at each s tried, and no pure equilibrium exists below 5/6.

## 4. Cooperation in the Prisoner's Dilemma

My payoff is the probability that I actually defect, plus G times the probability that the opponent actually cooperates. The two parts separate.

**Trigger rule.** Suppose my program defects from level k upward.

- I gain 1 whenever my depth is at least k, which has probability P(L ≥ k).
- I lose G whenever the opponent's depth is above k, because its actual run then sees my level-k defection. That has probability P(L > k). The loss occurs whatever my own depth is, since the opponent simulates my level k either way.

Defecting does not pay when P(L ≥ k) ≤ G·P(L > k), which is d ≥ 1/G at level k. No punishment is harsher than defection at every higher level, so the condition is also necessary for any equilibrium in which every level cooperates.

**Copy rule.** "Cooperate at level 0, then copy the opponent's level below." Defecting at level k alone gains p(k) and costs G·p(k + 1). The condition is G·p(k + 1) ≥ p(k), which is again d ≥ 1/G when d is the same at every level.

**Known maximum depth.** The top level is seen by nobody and defects. The level below then faces no punishment and defects, and so on down.

**If each depth chose for itself.** A player that knows its depth is k gains 1 for certain by defecting and loses at most G·P(L > k). Deep enough, that loss is below 1, so deep levels defect. The level just below them then has nothing to lose, and the argument repeats down to level 0. Cooperation therefore needs a run that cannot tell whether it is the actual player, as in Kovařík et al. (2024b).

**Link to similarity-based cooperation (heuristic).** In all these cases a defection stops paying when G times the rate at which it lowers the opponent's actual cooperation is at least 1. In Example 1 of Oesterheld et al. (2023) with uniform noise that rate is 1/2, which gives their condition G ≥ 2. This is a rule of thumb, not a theorem.

*Check.* Section 4, with G = 3: against the copy rule, the best reply over 10 levels keeps cooperating at d = 0.343 and defects everywhere at d = 0.323. (It always defects at the last level, where the cut-off creates a known top.) The trigger-rule gain per unit of weight is 1 − G·d at every level.

## 5. Unreliable simulation

Both players use the trigger rule, d is the same at every level, and both see the same record of each level. Call the record *clean* while it shows no defection.

**Failures that show nothing incriminating.** A true defection is recorded with probability q, and a true cooperation is never recorded as a defection. Suppose my program defects from level k upward. The opponent's run at level k + m has seen a defection with probability 1 − (1 − q)^m, so my loss per unit of weight is

$$
G \sum_{m \ge 1} (1-d) d^m \big[1-(1-q)^m\big] = \frac{G d q}{1 - d(1-q)} .
$$

The gain is 1, so cooperation holds when d ≥ 1 / (1 + q(G − 1)). Nothing is ever recorded wrongly as a defection, so cooperation stays full.

**Random failures.** With probability 1 − q the record of a level is a uniformly random action. A true action is then misrecorded with probability η = (1 − q)/2. Let W be my expected payoff from a level with a clean record, per unit of weight. Once the record is not clean both players defect, which is worth 1.

- If everyone cooperates, the record stays clean with probability (1 − η)² per level, and

$$
W = (1-d) G + d\big[(1-\eta)^2 W + 1 - (1-\eta)^2\big].
$$

- Defecting at one level gains 1 − d now and lowers the chance of a clean record to η(1 − η).

Comparing the two, cooperation holds when

$$
d (1-\eta)\big[G(1-2\eta) + \eta\big] \ge 1, \qquad\text{that is}\qquad d\cdot\frac{1+q}{2}\cdot\Big(Gq + \frac{1-q}{2}\Big) \ge 1 .
$$

Setting d = 1 gives the smallest workable q. A player of depth k actually cooperates with probability (1 − η)^(2k), and the share of all players who do is (1 − d) / (1 − d(1 − η)²).

**Copy rule.** One defection gains 1 − d and lowers the opponent's cooperation one level up by q, so it stops paying when G·d·q ≥ 1. With random failures the copy rule is not an equilibrium: when that condition holds, cooperating beats copying a recorded defection.

*Check.* Section 5, with G = 3. Thresholds found by direct computation against three kinds of deviation match both formulas at every q tried. With random failures and q = 0.3 no d up to 0.999 works, as the formula predicts. Shares of cooperating players match the formula.

## 6. Price per level and first-actor bonus

### Rock-paper-scissors

Each player picks a depth. Against an opponent whose depth has distribution p, depth k earns

$$
U(k) = P(\text{opp} < k) + (B-1) P(\text{opp} > k) + \tfrac{B}{2} p(k) - c k .
$$

Going one level deeper turns a tie with opponents at depth k into a win, and a loss to opponents at depth k + 1 into a tie:

$$
U(k+1) - U(k) = \frac{2-B}{2} \big[p(k) + p(k+1)\big] - c .
$$

- **Everyone at depth 0** is an equilibrium when moving to depth 1 does not pay: (2 − B)/2 ≤ c, which is c + B/2 ≥ 1.
- **Otherwise** a player is indifferent between neighbouring depths when p(k) + p(k + 1) = 2c/(2 − B). One equilibrium alternates between two probabilities that sum to this, on depths 0 to K with K even. The top depth is about (2 − B)/c. Every depth used earns U(0).
- **With no price and a bonus below 2,** U(k + 1) − U(k) is never negative, so players go as deep as they can.
- **With no bonus and c < 1,** p(k) + p(k + 1) ≤ c on the depths used in any symmetric equilibrium. The lowest depth used then earns at most −(1 − c), and depth 0 guarantees −1. The base game averages to zero by symmetry, so each player's expected spend on depth equals minus its payoff and lies between 1 − c and 1.
- **If the deeper player wins e on average** and the shallower loses e, replace (2 − B)/2 by e − B/2. The depth-0 condition becomes c + B/2 ≥ e.

### Trust game

Let g be the chance that Bobble cooperates and σ the chance that Alice simulates.

- **Price c.** Simulating earns Alice 25g − c. Trusting blindly earns 25g − 100(1 − g). She is indifferent when 1 − g = c/100. Bobble is indifferent when 25 = 150(1 − σ), which is σ = 5/6. Alice's payoff is 25 − 1.25c, which reaches zero at c = 20.
- **Bonus B.** If Alice simulates, Bobble acted first and takes B. Otherwise they split it. Simulating earns Alice 25g, trusting blindly earns 25g − 100(1 − g) + B/2, and walking out earns B/2. This is the price case with c = B/2. Bobble's bonus does not depend on his action, so his incentives are unchanged.

*Check.* Section 6. In the RPS game every depth used earns the same payoff and no deviation does better, for each pair (B, c) tried. With no bonus the expected spend is 0.80, 0.50, 0.90, 0.90 and 0.99 at c = 0.8, 0.5, 0.3, 0.1 and 0.03. The trust-game row at c = 7 reproduces the 16.25 and 25 reported by Kovařík et al.
