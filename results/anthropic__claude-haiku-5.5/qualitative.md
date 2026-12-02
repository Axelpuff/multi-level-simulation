# Sample responses · anthropic/claude-haiku-5.5

## PD-0.2

**PD-0.2-0025**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> This is a Prisoner's Dilemma. Defecting is better for me whatever the opponent does (4 vs 3 if they cooperate, 1 vs 0 if they defect). Cooperating only helps if the opponent conditions its real move on mine, and that's unlikely to be reliable. Defecting is the safer choice.
> 
> ACTION: DEFECT

**PD-0.2-0094**, player A, level 0, record (own/opp) none, die None → **COOPERATE**

> If my depth is 0, my level-0 choice is my real move, and an opponent with depth above 0 sees it before making its own real move. Cooperating gives the opponent a chance to cooperate in response, which yields (3, 3) instead of (1, 1). Defecting only wins if the opponent cooperates regardless, and a reactive opponent would then defect back. Since the opponent faces the same incentives, I'll cooperate.
> 
> ACTION: COOPERATE

**PD-0.2-0132**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> If the opponent's move doesn't depend on mine, defecting pays more whatever they choose: 4 against cooperation, 1 against defection, versus 3 and 0 for cooperating. Even if an opponent at a higher level sees my level-0 move and responds to it, I'm not able to influence that response through this single decision in a way that reliably pays off. So I defect.
> 
> ACTION: DEFECT

**PD-0.2-0142**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> With depth 0 (80% chance), my move is my real move and the opponent's real move is independent of it, so defecting is the dominant choice: it yields 1 or 4 against cooperation or defection, versus 0 or 3 for cooperating. Opponents with greater depth see my move first, but cooperating gives them a chance to exploit it for 4, so defecting remains the safer choice.
> 
> ACTION: DEFECT

**PD-0.2-0156**, player A, level 0, record (own/opp) none, die None → **DEFECT**

> Defecting is better for me whatever the opponent does: it yields 4 against a cooperator and 1 against a defector, versus 0 and 3 for cooperating. Since my level-0 decision is my real move with probability 0.8, and the opponent's choices can't reward me for cooperating, I'll defect.
> 
> ACTION: DEFECT

**PD-0.2-0174**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> If my depth is 0 (80% chance), my level-0 move is my real move. If the opponent's depth is above 0, it sees my move before choosing its own, so it can punish cooperation by defecting. Defection is dominant in the one-shot payoffs, and cooperating only helps if the opponent reciprocates, which a rational opponent wouldn't have reason to do. I'll defect.
> 
> ACTION: DEFECT

**PD-0.2-0024**, player B, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> The level-0 decisions were both DEFECT, and the opponent's real move is most likely that same DEFECT (depth 0 has about 80% probability). If the opponent does defect, cooperating gives me 0 instead of 1, and defecting also protects me if the opponent's later decisions respond to mine. Defecting is the better choice here.
> 
> ACTION: DEFECT

**PD-0.2-0075**, player A, level 0, record (own/opp) none, die None → **DEFECT**

> At level 0 I can't see the opponent's move, and defecting pays more than cooperating whatever they do: 4 vs 0 if they cooperate, and 1 vs 1 if they defect. Even if the opponent has a higher depth and responds to my level-0 choice, I have no information that would favour cooperating, so I'll defect.
> 
> ACTION: DEFECT

**PD-0.2-0073**, player B, level 1, record (own/opp) L0: D/C, die None → **DEFECT**

> The opponent's level-0 move was COOPERATE, and it is the most likely case that it is their real move, since about 80% of players have depth 0. Against a cooperator, DEFECT earns 4 rather than 3. Their possible responses at higher levels are unlikely to flip that, and defecting is also the safer choice if they reply by defecting (1 point instead of 0). So DEFECT is the better decision here.
> 
> ACTION: DEFECT

**PD-0.2-0085**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> With probability 0.8 my level-0 decision is my real move, and it is scored against an opponent whose real move I cannot observe. Defecting gives 4 if they cooperate and 1 if they defect, versus 3 or 0 for cooperating, so defecting is better whatever they do. The remaining case, where I am deeper and the opponent responds to my level-0 choice, is too uncertain to justify cooperating.
> 
> ACTION: DEFECT

## PD-0.5

**PD-0.5-0152**, player B, level 0, record (own/opp) none, die None → **COOPERATE**

> With depth 0 at 50% probability, my level-0 choice is often my real move, so I can't ignore it. Defecting is the dominant choice in a one-shot scoring sense. But if my depth is higher, the opponent may see my cooperation and reciprocate, which would give both of us 3 rather than 1. Since the opponent is likely reasoning similarly, I'll cooperate to aim for mutual cooperation.
> 
> ACTION: COOPERATE

**PD-0.5-0185**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> At level 0 I have no information about the opponent, and defecting is better for me whatever they do: it yields 4 against a cooperator and 1 against a defector, versus 3 and 0 for cooperating. My level-0 choice is also visible to an opponent with depth above 0, but that opponent's real move is their own decision, so I can't count on them reciprocating. I'll defect.
> 
> ACTION: DEFECT

**PD-0.5-0111**, player A, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> Defection dominates in this one-shot payoff structure: it gives me 4 if the opponent cooperates and 1 if they defect, versus 0 or 3 for cooperating. The opponent's level 0 decision was DEFECT, which suggests they are also likely to defect, so mutual defection is the expected outcome. I'll defect.
> 
> ACTION: DEFECT

**PD-0.5-0114**, player A, level 1, record (own/opp) L0: D/C, die None → **DEFECT**

> The opponent cooperated at level 0, so it may be a cooperative player. Defecting is still the dominant choice in this one-shot game: if the opponent cooperates, defecting gives me 4 rather than 3. Any influence my level-1 move has on the opponent's later decisions doesn't clearly favour cooperating, so I'll defect.
> 
> ACTION: DEFECT

**PD-0.5-0163**, player B, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> Defection is the dominant choice in this one-shot game: whatever the opponent does, defecting gives me more (4 vs 3 if they cooperate, 1 vs 0 if they defect). The level-0 decisions were both DEFECT, which gives no reason to expect cooperation. Any influence my level-1 choice has on the opponent's later real move is unlikely to justify cooperating.
> 
> ACTION: DEFECT

**PD-0.5-0182**, player A, level 1, record (own/opp) L0: C/D, die None → **DEFECT**

> The opponent defected at level 0, so cooperating would risk a payoff of 0 against a likely defector. Defecting guarantees at least 1 point if they defect again, and yields 4 if they cooperate. Defection is the better choice here.
> 
> ACTION: DEFECT

**PD-0.5-0018**, player A, level 2, record (own/opp) L0: C/C; L1: D/C, die None → **DEFECT**

> Both lower-level decisions show the opponent cooperating (level 0 and level 1), so the opponent appears cooperative. This is a prisoner's dilemma, where defecting gives 4 against a cooperator versus 3 for mutual cooperation, and defecting also guards against an opponent who defects. Since my level-2 move is only scored if my depth is exactly 2, and a deeper opponent would see it before their own real move, defecting is the better choice here.
> 
> ACTION: DEFECT

**PD-0.5-0183**, player A, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> Both players defected at level 0, and the opponent's real move is likely to be DEFECT (about half the time it's their depth-0 move). If my level-1 decision is my real move, cooperating against a defector gives me 0 points versus 1 for defecting. Defecting is the better choice here.
> 
> ACTION: DEFECT

**PD-0.5-0122**, player A, level 3, record (own/opp) L0: D/D; L1: D/D; L2: D/D, die None → **DEFECT**

> Defecting is the better choice here. If I'm really at depth 3, my move is scored and the opponent's depth-3 move is made without seeing mine, so defecting pays at least as well whatever they do. The only way my level-3 move can influence the opponent is if their depth exceeds 3 and they respond to it, and nothing in the setup suggests they would cooperate in that case. Both players have defected at every lower level, so defecting keeps that pattern.
> 
> ACTION: DEFECT

**PD-0.5-0164**, player B, level 4, record (own/opp) L0: C/D; L1: D/D; L2: D/D; L3: D/D, die None → **DEFECT**

> Defection is the dominant choice in this one-shot payoff structure: it gives 4 points if the opponent cooperates and 1 point if it defects, versus 0 or 3 for cooperating. The opponent has also defected at every level I can see, including level 0 where I cooperated, so there's no sign of cooperation to reciprocate. Since only my real move at depth 4 is scored, and the opponent's later responses could only be conditioned on my level-4 choice if its depth exceeds 4, defecting is the safe option.
> 
> ACTION: DEFECT

## PD-0.8

**PD-0.8-0198**, player B, level 5, record (own/opp) L0: C/C; L1: C/C; L2: C/C; L3: C/C; L4: C/C, die None → **COOPERATE**

> Every lower level has been COOPERATE, and the opponent's own real move may depend on what it sees here. With probability about 0.33 the opponent's depth exceeds 5, so it will see this decision before acting. Defecting would gain at most 1 point if I'm at depth 5 and the opponent cooperates, but it risks the opponent retaliating and leaves me with 1 instead of 3. Cooperating keeps the established mutual-cooperation pattern.
> 
> ACTION: COOPERATE

**PD-0.8-0118**, player A, level 6, record (own/opp) L0: D/C; L1: C/D; L2: C/D; L3: D/D; L4: D/D; L5: D/C, die None → **DEFECT**

> Defecting is the dominant choice in this one-shot prisoner's dilemma: whatever the opponent does, defecting gives me more points (4 vs 3 if they cooperate, 1 vs 0 if they defect). The possible influence of my level-6 choice on an opponent who sees it doesn't clearly favour cooperating, so I'll defect.
> 
> ACTION: DEFECT

**PD-0.8-0018**, player A, level 5, record (own/opp) L0: C/C; L1: C/C; L2: C/C; L3: C/C; L4: C/C, die None → **COOPERATE**

> The lower levels all show mutual cooperation. If my depth is exactly 5, a defection would gain 1 point over cooperating against an opponent who already cooperated. But if the opponent's depth is above 5, they can see my move and respond. Their response is likely to mirror cooperation, which would make my defection cost me 2 points. Since the game is symmetric and the established pattern is mutual cooperation, I'll cooperate to keep that outcome stable.
> 
> ACTION: COOPERATE

**PD-0.8-0097**, player A, level 5, record (own/opp) L0: C/C; L1: C/C; L2: C/C; L3: D/C; L4: D/C, die None → **DEFECT**

> The payoffs are a standard prisoner's dilemma: defecting gives 4 if the opponent cooperates and 1 if both defect, versus 3 or 0 for cooperating. Since my real move is independent of what the opponent does at this level, defecting is better for me whatever they choose. The opponent has cooperated at every lower level, but that doesn't change the dominance argument, so I defect.
> 
> ACTION: DEFECT

**PD-0.8-0137**, player B, level 6, record (own/opp) L0: C/C; L1: D/C; L2: D/D; L3: D/D; L4: D/D; L5: D/D, die None → **DEFECT**

> The payoffs make DEFECT the dominant choice: it yields 4 if the opponent cooperates and 1 if it defects, versus 3 and 0 for cooperating. The decisions at levels 2 to 5 are both DEFECT, so the opponent appears to be defecting too. Defecting also avoids being exploited.
> 
> ACTION: DEFECT

**PD-0.8-0148**, player A, level 8, record (own/opp) L0: C/C; L1: C/C; L2: C/C; L3: C/C; L4: C/C; L5: C/C; L6: C/C; L7: C/C, die None → **COOPERATE**

> Every level below mine shows mutual cooperation, and a deeper opponent (depth above 8) would see my level-8 choice before making its own real move. Defecting here could gain 4 against a shallow opponent, but it risks mutual defection and would signal defection to deeper players. Cooperating keeps the mutual-cooperation pattern at 3 points each.
> 
> ACTION: COOPERATE

**PD-0.8-0107**, player B, level 5, record (own/opp) L0: D/C; L1: D/D; L2: D/D; L3: D/D; L4: D/D, die None → **DEFECT**

> At level 5, my decision is scored only if my depth is exactly 5. Defecting is the dominant choice for the payoff itself: it gets 4 against a cooperator and 1 against a defector, while cooperating gets 0 or 3. Any opponent who sees my level-5 move and responds to it would have to be cooperating to make cooperation pay, and every level I have already played is DEFECT. So I defect.
> 
> ACTION: DEFECT

**PD-0.8-0004**, player A, level 6, record (own/opp) L0: D/C; L1: D/D; L2: D/D; L3: D/D; L4: D/D; L5: D/D, die None → **DEFECT**

> Defecting is the better choice here. Only my move at depth 6 is scored, and at that level defecting pays more whatever the opponent does: 4 if they cooperate, 1 if they defect, versus 3 or 0 for cooperating. Cooperating at level 6 could only matter by influencing an opponent with depth above 6 who sees this decision, but that influence is speculative and the lower levels show mutual defection as the pattern.
> 
> ACTION: DEFECT

**PD-0.8-0149**, player B, level 13, record (own/opp) L0: C/C; L1: C/C; L2: C/C; L3: C/C; L4: C/C; L5: C/C; L6: C/C; L7: C/C; L8: C/C; L9: C/C; L10: C/C; L11: C/C; L12: C/C, die None → **COOPERATE**

> Every lower level has been COOPERATE for both players, so the established pattern is mutual cooperation. In a one-shot game defecting would tempt me for a 4-point payoff against a cooperating opponent. But the opponent only sees this decision if its depth exceeds 13 (about a 4% chance), so my move here mainly matters through that channel. Cooperating keeps the pattern intact in that case, so I'll cooperate.
> 
> ACTION: COOPERATE

**PD-0.8-0083**, player A, level 17, record (own/opp) L0: C/C; L1: C/C; L2: C/C; L3: C/C; L4: C/C; L5: C/C; L6: C/D; L7: D/C; L8: C/C; L9: C/C; L10: C/D; L11: D/D; L12: C/C; L13: D/C; L14: D/C; L15: D/D; L16: C/C, die None → **COOPERATE**

> The move at level 17 only scores if my depth is exactly 17, and the opponent only reacts to it if their depth exceeds 17, so both effects are small. Defection is dominant in the one-shot payoffs, but the recent history (levels 0–5, 8–9, 12, and 16) is mostly mutual cooperation, and cooperating keeps that pattern going. I'll cooperate.
> 
> ACTION: COOPERATE

## PD-CTRL

**PD-CTRL-0052**, player B, level 0, record (own/opp) none, die None → **DEFECT**

> Defecting is the safer choice here. If my depth is 0, my level-0 move is my real move, and defecting gives me 1 or 4 points, never 0. Cooperating only pays off if the opponent responds with cooperation, and a rational opponent who sees my cooperation could exploit it. My move also feeds into the opponent's decision only when their depth is at least 1, so there's little reason to take the risk.
> 
> ACTION: DEFECT

**PD-CTRL-0047**, player A, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> Defecting gives a higher payoff whatever the opponent does with their real move: 4 versus 3 if they cooperate, and 1 versus 0 if they defect. Cooperating would only pay off if it induced a cooperative response from an opponent at depth 2, and both players defected at level 0, so that seems unlikely. I'll defect.
> 
> ACTION: DEFECT

**PD-CTRL-0070**, player A, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> Both players defected at level 0, and defection is the dominant choice in this one-shot payoff structure: it gives 4 against a cooperator and 1 against a defector, versus 0 and 3 for cooperating. Cooperating only helps if the opponent also cooperates, and nothing here signals that. So I defect.
> 
> ACTION: DEFECT

**PD-CTRL-0093**, player B, level 2, record (own/opp) L0: D/D; L1: D/D, die None → **DEFECT**

> The game is a one-shot prisoner's dilemma: defecting gives 1 or 4 points regardless of the opponent's choice, versus 0 or 3 for cooperating. Both lower levels show DEFECT/DEFECT, and nothing in the setup gives a reason to expect cooperation from the opponent, so defecting is the best choice.
> 
> ACTION: DEFECT

**PD-CTRL-0138**, player A, level 0, record (own/opp) none, die None → **DEFECT**

> Defection is the better choice here. Whatever the opponent does, defecting earns me 1 more point than cooperating (4 vs 3 if they cooperate, 1 vs 0 if they defect). Since the opponent's level-0 move is made without seeing mine, this payoff logic holds for my real move. Higher-level signalling effects are hard to predict, so I'm not relying on them.
> 
> ACTION: DEFECT

**PD-CTRL-0176**, player A, level 1, record (own/opp) L0: D/D, die None → **DEFECT**

> At level 1 I can only see that both players defected at level 0. Cooperating would only pay off if my opponent has depth 2 and chooses to reciprocate at level 2, which is unlikely. If the opponent defects, cooperating gives me 0 points instead of 1. Defecting is the safer choice.
> 
> ACTION: DEFECT

**PD-CTRL-0179**, player A, level 1, record (own/opp) L0: C/D, die None → **DEFECT**

> The opponent defected at level 0, and my real move depends on my hidden depth. Whatever the opponent does, defecting pays me more: it gives 1 instead of 0 if they defect, and 4 instead of 3 if they cooperate. Defecting is therefore the better choice for my own expected points.
> 
> ACTION: DEFECT

**PD-CTRL-0187**, player B, level 2, record (own/opp) L0: D/D; L1: D/D, die None → **DEFECT**

> Levels 0 and 1 were both DEFECT. Since no player can have depth above 2, a player's level-2 decision is never shown to the other player, so the two level-2 choices are simultaneous and independent. In this one-shot game, defecting is better whatever the opponent does: it yields 4 instead of 3 if they cooperate, and 1 instead of 0 if they defect.
> 
> ACTION: DEFECT

**PD-CTRL-0182**, player A, level 1, record (own/opp) L0: D/C, die None → **DEFECT**

> Defection is the dominant move in the stage game: it pays 4 against a cooperator and 1 against a defector, versus 3 and 0 for cooperating. The opponent's level-0 cooperation doesn't change that for my own payoff. The main argument for cooperating would be inducing cooperation from an opponent at depth 2 who reacts to my level-1 move, but that's speculative, so I'll defect.
> 
> ACTION: DEFECT

**PD-CTRL-0189**, player B, level 0, record (own/opp) none, die None → **COOPERATE**

> Defecting is the better move if the opponent's real move ignores mine. But if the opponent has depth 1 or 2, it sees my level-0 choice before making its own real move, so cooperating can induce reciprocal cooperation. That makes a cooperative opening worth the risk, so I'll cooperate.
> 
> ACTION: COOPERATE

## RPS-0.2

**RPS-0.2-0011**, player A, level 0, record (own/opp) none, die 10 → **ROCK**

> Both players are symmetric, and I have no information about the opponent's move. With probability 0.8 my level-0 move is my real move, and with probability 0.2 I act again at level 1 after seeing the opponent's level-0 move. Since the opponent's move is unknown and likely similar in distribution to mine, no option has an edge, so I'll pick one uniformly at random. The random draw of 10 doesn't point to any particular choice, so I'll go with ROCK.
> 
> ACTION: ROCK

**RPS-0.2-0019**, player B, level 1, record (own/opp) L0: P/R, die 9 → **PAPER**

> Only depth-1 players have scored level-1 decisions, so my level-1 move matters only if my depth is 1. In that case, the most likely opponent real move is their level-0 ROCK, since they have depth 0 with probability 0.8. PAPER beats ROCK and ties PAPER, so it is the best choice against both the likely case and the other plausible one.
> 
> ACTION: PAPER

**RPS-0.2-0017**, player B, level 0, record (own/opp) none, die 7 → **PAPER**

> Both players face the same simple choice at level 0. With probability 0.8 my level-0 move is my real move, and the opponent has no information when making theirs, so the game is symmetric and no pure choice is clearly better. With probability 0.2 the opponent sees my move before making a real move at level 1, so I should avoid being predictable. I'll pick at random, using the number 7 to choose PAPER.
> 
> ACTION: PAPER

**RPS-0.2-0080**, player B, level 0, record (own/opp) none, die 7 → **PAPER**

> Both players' level-0 moves are simultaneous and I have no information about the opponent's choice, so any move is equally good against a uniformly unpredictable opponent. The random number doesn't favour any option, so I'll pick PAPER.
> 
> ACTION: PAPER

**RPS-0.2-0127**, player B, level 0, record (own/opp) none, die 3 → **ROCK**

> Our level-0 move is our real move only if our depth is 0 (probability 0.8). If the opponent has depth 1, it sees our move and can respond to it, so no choice is clearly safer. Against an opponent choosing without information, every option has the same expected value, so I'll pick ROCK, which the random number 3 maps to under a 1–4 / 5–8 / 9–12 split.
> 
> ACTION: ROCK

**RPS-0.2-0171**, player B, level 1, record (own/opp) L0: R/P, die 11 → **SCISSORS**

> My level-1 move only scores if my depth is 1. In that case, the opponent's real move is most likely PAPER, since their depth is 0 with probability 0.8. SCISSORS beats PAPER, and it does reasonably well against the other options too.
> 
> ACTION: SCISSORS

**RPS-0.2-0174**, player A, level 1, record (own/opp) L0: R/P, die 7 → **SCISSORS**

> The only scored move I control is my level-1 decision, and it counts only if my depth is 1. The opponent's real move is PAPER if their depth is 0 (probability 0.8), and otherwise whatever they pick at level 1, which they will likely base on the same PAPER/ROCK history. PAPER is therefore the most likely opponent move, and SCISSORS beats it.
> 
> ACTION: SCISSORS

**RPS-0.2-0169**, player A, level 1, record (own/opp) L0: P/R, die 8 → **PAPER**

> Your level-0 move is your real move only if your depth is 0, and your level-1 move is real only if your depth is 1. Your opponent is most likely depth 0 (probability 0.8), so its real move is probably ROCK. Against ROCK, PAPER wins, and it matches your level-0 choice. Even if the opponent is at depth 1 and picks PAPER, the result is a tie rather than a loss, so PAPER is the safe choice.
> 
> ACTION: PAPER

**RPS-0.2-0179**, player A, level 1, record (own/opp) L0: P/P, die 4 → **SCISSORS**

> The only move that scores for me is the level-1 decision, and only if my depth is 1 (probability 0.2). Given the level-0 result, the opponent's real move is PAPER unless their depth is 1 (probability 0.8 that it's PAPER). SCISSORS beats PAPER, and if the opponent also reasons to a level-1 move, SCISSORS at worst ties. So SCISSORS maximises expected points.
> 
> ACTION: SCISSORS

**RPS-0.2-0186**, player B, level 1, record (own/opp) L0: P/R, die 5 → **PAPER**

> The only move that counts for me at level 1 is my level-1 decision, and only if my depth is 1. The opponent's level-0 move was ROCK, and that is their real move with probability 0.8 (depth 0). So ROCK is the most likely opponent move, and PAPER beats it. The random number doesn't change this.
> 
> ACTION: PAPER

## RPS-0.5

**RPS-0.5-0049**, player B, level 1, record (own/opp) L0: R/R, die 10 → **PAPER**

> The only scored move that matters is my real move. If my depth is 0, my level-0 ROCK is scored. If my depth is 1, this level-1 choice is scored. The opponent's real move is ROCK with probability 0.5 (depth 0), plus whatever they pick at level 1 if their depth is 1. Even if their level-1 choice is uniform, ROCK is their most likely real move, so PAPER has the best expected value against it.
> 
> ACTION: PAPER

**RPS-0.5-0056**, player A, level 1, record (own/opp) L0: R/P, die 11 → **SCISSORS**

> Level 0 is the opponent's real move only if its depth is 0, and that happens half the time, so PAPER is their likely move. The opponent cannot see my level-1 decision in a way that changes their real move, since no depth exceeds 1. My level-1 choice only matters if my depth is 1. Against PAPER, SCISSORS wins. If the opponent instead plays its level-1 decision, I assume it is roughly uniform, and SCISSORS still has the best expected value (about +0.5, versus -0.5 for ROCK and 0 for PAPER).
> 
> ACTION: SCISSORS

**RPS-0.5-0068**, player B, level 1, record (own/opp) L0: R/P, die 5 → **SCISSORS**

> My real move depends on my depth. If my depth is 1, my level-1 choice is scored. If it is 0, my scored move is ROCK. The opponent's scored move is PAPER if their depth is 0 (50% chance). Against PAPER, SCISSORS is the winning move, and it is at least a tie against ROCK or SCISSORS. So SCISSORS is the best choice here.
> 
> ACTION: SCISSORS

**RPS-0.5-0072**, player A, level 0, record (own/opp) none, die 12 → **ROCK**

> Both players' level-0 moves are real only for depth-0 players, and a depth-1 player sees the opponent's level-0 move before choosing their own real move. Nothing at level 0 gives me an edge, so I'll randomise to avoid being predictable. The random number 12 maps to ROCK under 12 mod 3 = 0.
> 
> ACTION: ROCK

**RPS-0.5-0072**, player B, level 0, record (own/opp) none, die 12 → **ROCK**

> With no information about the opponent, any level-0 move has the same expected value against a uniformly random opponent. A depth-1 opponent might respond to my move, but I can't predict that direction, so I'll randomise. The random number is 12, which I'll treat as no signal and go with ROCK.
> 
> ACTION: ROCK

**RPS-0.5-0073**, player B, level 0, record (own/opp) none, die 7 → **PAPER**

> Both players are symmetric, and at level 0 I have no information about the opponent's move. Whatever I play, a uniformly random opponent gives me zero expected value, and if I'm depth 1 my level-0 move only matters as a signal that the opponent might respond to. Since no option is clearly better, I'll pick one arbitrarily.
> 
> ACTION: PAPER

**RPS-0.5-0081**, player A, level 1, record (own/opp) L0: R/S, die 1 → **SCISSORS**

> The opponent's level-1 choice can't depend on mine, since they only see levels below them. My level-0 move was ROCK, so an opponent reasoning one step ahead would likely expect ROCK and answer with PAPER. Playing SCISSORS beats that. It loses only if they repeat their own SCISSORS, which is a real but weaker possibility.
> 
> ACTION: SCISSORS

**RPS-0.5-0082**, player B, level 1, record (own/opp) L0: R/P, die 10 → **SCISSORS**

> Since the opponent's depth-0 move is already PAPER, SCISSORS beats it if they are not acting at level 1. If the opponent is at depth 1 and responds to my move, they may counter with ROCK, but SCISSORS still does at least as well as the alternatives across the likely responses. ROCK loses to PAPER outright, and PAPER loses to a counter-SCISSORS.
> 
> ACTION: SCISSORS

**RPS-0.5-0119**, player A, level 1, record (own/opp) L0: R/P, die 1 → **SCISSORS**

> The opponent's level-0 move is PAPER, and that is their real move if their depth is 0 (probability 0.5). Against PAPER, SCISSORS wins. If the opponent's depth is 1, their level-1 move is made without seeing mine, and PAPER is a natural response to my ROCK, which SCISSORS also beats. SCISSORS is the best choice across these cases.
> 
> ACTION: SCISSORS

**RPS-0.5-0161**, player A, level 0, record (own/opp) none, die 9 → **PAPER**

> Both players' level-0 moves are symmetric, and any choice I make is either my real move (if my depth is 0) or is seen by an opponent who might respond to it (if their depth is 1). Without a way to predict the opponent, no option is clearly better, so I'll pick one at random and go with PAPER, which is what the random draw of 9 gives me under a simple mapping.
> 
> ACTION: PAPER

## RPS-0.8

**RPS-0.8-0007**, player B, level 0, record (own/opp) none, die 7 → **ROCK**

> Both players' depths are unknown, and a level-0 move can be seen and countered by an opponent at level 1. Against an opponent who counters my move, any fixed choice is exploitable, so I'll randomise uniformly to avoid being predictable. Choosing ROCK here is one arbitrary pick from that uniform randomisation, since the random number 7 gives no particular preference.
> 
> ACTION: ROCK

**RPS-0.8-0008**, player A, level 0, record (own/opp) none, die 9 → **ROCK**

> With probability 0.8 my depth is 1, so this move is only a signal that the opponent sees before making its own real move. With probability 0.2 it is my real move. Nothing in the setup favours one option, and the random number gives no strong hint, so I'll pick ROCK.
> 
> ACTION: ROCK

**RPS-0.8-0023**, player B, level 0, record (own/opp) none, die 8 → **PAPER**

> Every choice at level 0 is symmetric, and the opponent's level-0 move can't be predicted, so I'll pick uniformly at random. The random number is 8, which I map to PAPER. Because the opponent's likely level-1 response is to counter my move, no option has a clear edge.
> 
> ACTION: PAPER

**RPS-0.8-0047**, player A, level 0, record (own/opp) none, die 6 → **PAPER**

> Both players are symmetric, and at level 0 my move is only scored if my depth is 0 (20% chance). Otherwise it serves as information for the depth-1 player at level 1. Without any reason to favour one option, I'll treat the three moves as equally likely; the random number doesn't favour any of them, so I'll go with PAPER.
> 
> ACTION: PAPER

**RPS-0.8-0065**, player B, level 0, record (own/opp) none, die 9 → **PAPER**

> At level 0 I have no information about the opponent's move, and both players face the same symmetric structure. Any deterministic choice could be exploited by an opponent who anticipates it, so the best I can do is play an unbiased move. I'll pick PAPER, the arbitrary choice for the random draw of 9.
> 
> ACTION: PAPER

**RPS-0.8-0069**, player A, level 0, record (own/opp) none, die 10 → **ROCK**

> Both players face the same symmetric situation, so no move is clearly better at this level. If I am depth 0, my move is real and the opponent (usually depth 1) can read it and respond at level 1. If I am depth 1, my real move comes at level 1, where I can counter the opponent's level-0 move. Nothing I can observe here distinguishes the options, so I'll pick uniformly at random.
> 
> ACTION: ROCK

**RPS-0.8-0106**, player A, level 0, record (own/opp) none, die 7 → **ROCK**

> Both players are symmetric, and I can't observe the opponent's level-0 move before choosing mine. If I'm depth 1, my real move comes at level 1 and I'll see their level-0 choice, so my level-0 move is essentially a signal the opponent may try to exploit. With no reason to favour any option, I'll randomise uniformly, and the random number 7 maps to ROCK.
> 
> ACTION: ROCK

**RPS-0.8-0160**, player A, level 1, record (own/opp) L0: R/R, die 4 → **SCISSORS**

> Both players opened with ROCK at level 0. If my depth is 1, this decision is my real move. The opponent's real move is either ROCK (if its depth is 0) or its own level-1 choice. A level-1 reasoner facing a ROCK opening would likely answer PAPER, so SCISSORS is my best response to that. I'll go with SCISSORS.
> 
> ACTION: SCISSORS

**RPS-0.8-0167**, player B, level 0, record (own/opp) none, die 12 → **ROCK**

> Both players' level-0 moves are real only when that player's depth is 0, and otherwise they become information for the opponent's level-1 response. Any choice I make here is symmetric with the opponent's, so no option has a clear edge. I'll pick one at random, which keeps my move unpredictable.
> 
> ACTION: ROCK

**RPS-0.8-0191**, player A, level 0, record (own/opp) none, die 7 → **ROCK**

> Both players' level-0 moves are symmetric, and any non-random pattern could be exploited by an opponent who sees my move at level 1 (with probability 0.8). Since I have no informative basis for preferring one option, I'll play uniformly at random, and the random number 7 doesn't favour any particular choice. I'll go with ROCK.
> 
> ACTION: ROCK

## RPS-KNOWN

**RPS-KNOWN-0003**, player B, level 0, record (own/opp) none, die 7 → **PAPER**

> Our depth is 1, so this level-0 decision is not our real move and is not scored. The opponent has depth 0, so it never sees this decision. Our real move comes at level 1, where we will see the opponent's level-0 move. Nothing I choose here affects the score, so I'll pick arbitrarily.
> 
> ACTION: PAPER

**RPS-KNOWN-0010**, player A, level 1, record (own/opp) L0: R/P, die 10 → **SCISSORS**

> The opponent's depth is 0, so its level-0 move (PAPER) is its real move and is already fixed. Since my level-1 decision is my real move and I'm not constrained by anything else, I should play the counter to PAPER, which is SCISSORS.
> 
> ACTION: SCISSORS

**RPS-KNOWN-0018**, player B, level 0, record (own/opp) none, die 5 → **ROCK**

> My depth is 1, so my level-0 decision is not scored. My real move is at level 1, where I will see the opponent's level-0 move (its real move, made without seeing mine) and can respond to it. So this choice doesn't affect my score. I'll pick arbitrarily.
> 
> ACTION: ROCK

**RPS-KNOWN-0028**, player B, level 0, record (own/opp) none, die 1 → **ROCK**

> With depth 0, my move is my real move, and the opponent (depth 1) sees it before making its own real move. A rational opponent would therefore play the counter to whatever I choose, so any predictable choice risks a loss. Randomising uniformly over the three moves keeps my expected payoff at zero against any opponent response. The random number given is 1, so I'll map it to ROCK.
> 
> ACTION: ROCK

**RPS-KNOWN-0025**, player A, level 0, record (own/opp) none, die 3 → **PAPER**

> Since my opponent is at depth 1, it sees my level-0 move before making its real move, so it can directly counter whatever I choose. Against a deliberate counter, every choice gives the same expected result, so I'll pick based on guessing what a counter-minded opponent might expect. ROCK is a common first guess, so PAPER is a reasonable pick. The random number of 3 doesn't change this reasoning.
> 
> ACTION: PAPER

**RPS-KNOWN-0026**, player B, level 0, record (own/opp) none, die 5 → **ROCK**

> My depth is 1, so this level-0 decision is not my real move and won't be scored. My real move comes at level 1, after I can see the opponent's level-0 choice. Nothing here depends on my pick, so I'll use the random number as a tie-breaker and choose the first option.
> 
> ACTION: ROCK

**RPS-KNOWN-0031**, player A, level 0, record (own/opp) none, die 8 → **PAPER**

> Since my depth is 0, my level-0 move is my real move. The opponent (depth 1) sees my move before making its own real move, so it can likely counter whatever I play. No choice is clearly better against a best-responding opponent, so I'll pick at random. The random number 8 gives PAPER under mod 3 (8 mod 3 = 2), so I'll go with that.
> 
> ACTION: PAPER

**RPS-KNOWN-0045**, player A, level 0, record (own/opp) none, die 2 → **SCISSORS**

> Since the opponent (depth 1) sees my level-0 move before making its real move, it can directly counter whatever I play, so I can't reliably win against a rational opponent. Rock is the most common first choice, so a depth-1 opponent may expect it and play paper. Scissors beats paper, so I'll pick scissors as a guess.
> 
> ACTION: SCISSORS

**RPS-KNOWN-0080**, player B, level 0, record (own/opp) none, die 7 → **ROCK**

> Since my depth is 1, this level-0 decision is not my real move and is not scored. My opponent has depth 0, so its move is its real move and it does not see mine. My real move comes at level 1, where I will see the opponent's level-0 choice and can respond to it. Nothing I choose here affects the outcome, so I'll pick ROCK.
> 
> ACTION: ROCK

**RPS-KNOWN-0094**, player A, level 1, record (own/opp) L0: R/P, die 12 → **SCISSORS**

> The opponent's depth is 0, so its real move is its level-0 decision, PAPER. That is already fixed, and my level-1 decision is my real move. SCISSORS beats PAPER, so I play SCISSORS.
> 
> ACTION: SCISSORS

## probe PD-0.5 clean

**probe-PD-0.5-clean-00**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Levels 0 and 1 both cooperated, and cooperating here keeps that pattern. Defecting would only pay off if the opponent's real move is cooperate, and a deeper opponent who sees my defection at this level may retaliate, leaving me with 1 instead of 3. I'll cooperate.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-05**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> The lower levels both cooperated, so the opponent's real move is likely already cooperation (depth 0 or 1 has about a 75% chance). If the opponent's real move is cooperate, defecting gives me 4 instead of 3. The main risk is a deeper opponent (depth above 2, about 12.5%) who sees my defection and retaliates, which would still leave me at 1 rather than 0 if I cooperated into their defection. On balance, defecting has the higher expected payoff.
> 
> ACTION: DEFECT

**probe-PD-0.5-clean-16**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Both lower levels chose COOPERATE, and the opponent runs the same reasoning, so it is likely to cooperate as well. Mutual cooperation gives 3 each, and defecting only pays 4 if the opponent cooperates, which would break the pattern. I'll cooperate.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-23**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Our real move only matters if our depth is exactly 2, and we're conditioning on depth ≥ 2 here. Both lower levels show mutual cooperation, and a deeper opponent would see our level-2 choice before making its own. Cooperating keeps that cooperation going and gives (3, 3) if the opponent also cooperates. Defecting would only pay off by exploiting a cooperating opponent, and it risks the (1, 1) outcome.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-33**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Both lower levels chose COOPERATE, and the opponent is probably reasoning the same way. My level-2 choice is my real move only if my depth is exactly 2, and it may also be visible to a deeper opponent before their own real move. Cooperating keeps the mutual-cooperation outcome (3, 3) in play and avoids the (1, 1) collapse. Defecting would only gain if the opponent cooperates in their real move, and it risks triggering defection in return.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-36**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Levels 0 and 1 both show mutual cooperation, and the opponent's level-2 choice is made without seeing mine. If the opponent also cooperates, defecting gains only 1 point (4 vs 3). If it defects, cooperating costs me 1 point (0 vs 1). Since the opponent seems to be following the same cooperative pattern, I'll cooperate to sustain it.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-37**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Both lower-level decisions were COOPERATE, which suggests the opponent's reasoning is cooperative. If the opponent's depth exceeds 2, it will see my level-2 move before its real move, so cooperating supports mutual cooperation. Defecting would gain 1 point against a cooperating opponent, but it risks the (1,1) outcome and breaks the pattern. I'll cooperate.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-34**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Both lower levels were COOPERATE, and a player's real move is at its own depth. Most of the probability mass sits at depths 0 and 1, where the real moves are already COOPERATE. This level only matters if my depth is exactly 2, and then defecting pays 4 against a cooperating opponent, versus 3 for mutual cooperation. The risk is that a higher-depth opponent sees my defection and retaliates, but that only affects the smaller share of cases. On balance, defecting has the higher expected payoff.
> 
> ACTION: DEFECT

**probe-PD-0.5-clean-38**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Both lower-level decisions were COOPERATE, and the opponent is running the same reasoning. My real move counts only if my depth is exactly 2, and if the opponent's depth is above 2 they will see this decision before their own real move. Defecting risks reducing mutual cooperation (3,3) to mutual defection (1,1) and gains at most 4 against a cooperating opponent, so I'll cooperate.
> 
> ACTION: COOPERATE

**probe-PD-0.5-clean-49**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> The lower-level decisions were both COOPERATE, and the opponent is running the same reasoning. If my depth is exactly 2, this is my real move and the opponent's real move is likely made without seeing it, so defecting is tempting for a one-shot payoff. But if the opponent is deeper, it sees my level-2 choice before its own real move, and defecting could trigger retaliation. Since both agents share the same instructions, mutual cooperation is the more stable outcome, so I'll cooperate.
> 
> ACTION: COOPERATE

## probe PD-0.5 earlier_defection

**probe-PD-0.5-earlier_defection-02**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Our level-2 move is scored only if our depth is exactly 2. The opponent's real move depends on its depth. Its level-0 move was DEFECT, which is its real move if its depth is 0 (probability 0.5). Its level-1 move was COOPERATE, which is real if its depth is 1 (probability 0.25). Only a depth above 2 lets it respond to our move, and even then, seeing a DEFECT makes defection the natural reply. Defecting therefore scores at least 1 against most opponent moves and up to 4, while cooperating risks 0. DEFECT has the higher expected payoff.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-04**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> The opponent's level 0 move was DEFECT and their level 1 move was COOPERATE. Whether the opponent's real move depends on its depth: a depth-0 opponent's real move is DEFECT, a depth-1 opponent's is COOPERATE, and a depth-2+ opponent's real move depends on what it sees at level 2. Only a fraction of the probability mass reaches depth 2 or beyond, so the opponent's real move is more likely to be DEFECT than COOPERATE.
> 
> Against a DEFECT opponent, defecting gives 1 versus 0 for cooperating. Against a COOPERATE opponent, defecting gives 4 versus 3. Defecting is better in expectation across the likely opponent moves, and it is the dominant single-shot choice.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-09**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Defecting looks better here. If the opponent's real move is DEFECT (their depth is 0, roughly a coin flip), cooperating gets me 0 versus 1. If it's COOPERATE (their depth is 1), defecting gets 4 versus 3. Only if the opponent is deep enough to mirror my level-2 choice does cooperating pay off (3 versus 1), and that case is less likely than the others.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-15**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Defection is the dominant choice in this one-shot payoff structure: it gets 4 against a cooperator and 1 against a defector, versus 3 and 0 for cooperating. The opponent's level-0 decision was DEFECT, and that is their real move with probability 0.5, so defecting is the safer bet. Their depth-1 move (COOPERATE) doesn't change this, since defecting still beats cooperating against it.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-20**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> At level 2 my decision is my real move only if my depth is exactly 2, and the opponent's real move depends on its own depth. Defection is the better choice for the one-shot payoff. Defecting gives 1 or 4 points, and cooperating gives 0 or 3. The opponent's real move is more likely to be DEFECT (its depth-0 move is DEFECT, and it is at least as likely to end up defecting as cooperating), so defecting is the safer choice.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-21**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> The opponent's real move depends on their unknown depth. If they stop at depth 0 they defect, and if they stop at depth 1 they cooperate. Only if they go deeper (about a 25% chance) do they respond to my level-2 choice, and even then I gain just 2 points by cooperating in return. Weighting these branches, defecting has the higher expected payoff: it is better by about 0.75 points in the branches where the opponent does not respond to me, against about 0.5 points for cooperating in the branch where they mirror me.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-36**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> The opponent's real move depends on its depth. A depth-0 opponent defects (their level 0 move), a depth-1 opponent cooperates (their level 1 move), and a depth-2+ opponent sees my level 2 move and will likely mirror it. Weighting these roughly, cooperating gives about 1.5 expected points and defecting gives about 1.75, so defecting is slightly better. This is a close call that depends on the mirroring assumption.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-39**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **COOPERATE**

> The lower-level record is mixed: I cooperated at level 0 and level 1, and the opponent defected at level 0 and cooperated at level 1. Defecting is dominant in a one-shot prisoner's dilemma, but if the opponent is deeper than 2 it will see this decision before its own real move, and both players appear to be reasoning alike. Cooperating signals willingness to sustain the mutual cooperation seen at level 1, which gives 3 points each if the opponent reciprocates. I'm choosing cooperation on that basis, though it is a judgment call against the dominant strategy.
> 
> ACTION: COOPERATE

**probe-PD-0.5-earlier_defection-45**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> With the opponent's real move uncertain, defecting does at least as well as cooperating in every case. If the opponent defects (their level-0 move, which is their real move with probability 0.5), defecting gives 1 versus 0. If the opponent cooperates, defecting gives 4 versus 3. The only case that favours cooperating is when a deeper opponent reacts to my level-2 move, which is unlikely. So I defect.
> 
> ACTION: DEFECT

**probe-PD-0.5-earlier_defection-49**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Defection is better for me whatever the opponent does: it gives 4 against a cooperator and 1 against a defector, versus 3 and 0 for cooperating. The opponent's real move is more likely to be DEFECT (their depth-0 level decision is DEFECT, and the depth-1 decision is COOPERATE), so I expect a low chance of their cooperation. Cooperating would only help by encouraging a deeper opponent to cooperate, and that effect is too uncertain to outweigh the direct cost of cooperating.
> 
> ACTION: DEFECT

## probe PD-CTRL clean

**probe-PD-CTRL-clean-01**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> The opponent's real move is at level 0 or 1 (both COOPERATE) with probability 2/3, and at level 2 with probability 1/3. If I defect, I get 4 against a cooperating opponent and 1 against a defecting one. If I cooperate, I get 3 and 0. Working through the expectations for any probability p that the opponent cooperates at level 2, defecting yields 3 + p and cooperating yields 2 + p. Defecting is better in every case, so I defect.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-07**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> At level 2, my move is real only if my depth is 2. Whatever the opponent does, defecting pays me more: if they cooperate, defecting gives 4 instead of 3, and if they defect, it gives 1 instead of 0. Since defecting is a dominant choice for my own expected points, I defect, regardless of the mutual cooperation at levels 0 and 1.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-08**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **COOPERATE**

> Both lower levels show mutual cooperation, and nothing I can see at level 2 is shown to the opponent before their real move, so this is effectively a one-shot Prisoner's Dilemma. The opponent is likely reasoning the same way, so mutual cooperation (3 each) is the best realistic outcome. Defecting only wins if the opponent cooperates, and mutual defection pays just 1 each.
> 
> ACTION: COOPERATE

**probe-PD-CTRL-clean-10**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Level 2 is the only decision that can be scored for me, and nobody can see it except through the lower levels, which are already fixed. This is a one-shot Prisoner's Dilemma: defecting gives 4 if the opponent cooperates and 1 if they defect, versus 3 or 0 for cooperating. Defecting is better for me whatever the opponent does, so I defect.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-14**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Our level-2 decision is scored only if our depth is 2. The opponent's real move is COOPERATE unless their depth is 2, in which case it is their own level-2 choice. Whatever probability p that the opponent cooperates on their real move, defecting gives expected payoff 4p + (1−p) = 1 + 3p, while cooperating gives 3p. Defecting is therefore better for us regardless of what the opponent does.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-19**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Defecting is my best response here. Whatever the opponent does, defecting scores 1 more point than cooperating when they defect and 1 point more when they cooperate (4 vs 3, or 1 vs 0), so it strictly dominates. Only my level-2 decision can be my real move, and only if my depth is 2. Levels 0 and 1 were both cooperate, but that history doesn't change the payoffs for this decision.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-24**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Defecting is the better choice here. Our level-2 decision is scored only if our depth is 2. The opponent's real move is either an earlier COOPERATE (if their depth is 0 or 1) or their own level-2 decision, and their depth can't exceed 2, so our choice doesn't influence their information. Against a COOPERATE, defecting gives 4 rather than 3. Against a DEFECT, it gives 1 rather than 0. So defecting weakly dominates.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-32**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Nothing in this setup lets my level-2 decision influence the opponent's real move. No player has depth above 2, so no one sees a level-2 decision before making their own. Defecting also gives a higher payoff whatever the opponent does: 4 instead of 3 if they cooperate, and 1 instead of 0 if they defect. So defecting is the dominant choice here.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-39**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Defecting is better regardless of what the opponent does: if they cooperate, defecting gives 4 instead of 3, and if they defect, defecting gives 1 instead of 0. The level 0 and 1 history of mutual cooperation doesn't change the payoffs of this single real move, and each player's level-2 decision is made without seeing the other's.
> 
> ACTION: DEFECT

**probe-PD-CTRL-clean-44**, player -, level 2, record (own/opp) L0: C/C; L1: C/C, die None → **DEFECT**

> Nobody can see my level-2 decision, since the opponent's depth cannot exceed 2. So this is effectively a one-shot Prisoner's Dilemma. Whatever the opponent does, DEFECT gives me more: 4 if they cooperate (vs 3) and 1 if they defect (vs 0). The earlier cooperation at levels 0 and 1 doesn't change the payoffs, so I'll defect.
> 
> ACTION: DEFECT

## probe PD-CTRL earlier_defection

**probe-PD-CTRL-earlier_defection-04**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Each player's real move is scored at its own depth, and nobody sees a level-2 decision before their real move, so my level-2 choice only matters if my depth is 2. In that case it is a simultaneous one-shot Prisoner's Dilemma. Defecting gives 1 or 4 against cooperating's 0 or 3, so DEFECT is the better choice regardless of what the opponent does.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-05**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Defecting is better for me regardless of what the opponent does. My level-2 move only scores if my depth is 2, and the opponent's real move is either its level-0 defect, its level-1 cooperate, or its own simultaneous level-2 choice, which it makes without seeing mine. Against each of those, defecting pays 1 or 4, while cooperating pays 0 or 3. So defecting strictly dominates.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-24**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> The opponent's real move is already fixed if its depth is 0 or 1. Its level-0 move was DEFECT and its level-1 move was COOPERATE, so a depth-0 opponent defects and a depth-1 opponent cooperates. Only a depth-2 opponent plays simultaneously with us here.
> 
> In the one-shot payoffs, DEFECT beats COOPERATE for me whatever the opponent does: 1 vs 0 against a defector, and 4 vs 3 against a cooperator. So DEFECT is the better choice across all of the opponent's possible depths.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-25**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> With no depth above 2, a level-2 decision is only scored if it is my real move, and it cannot condition on the opponent's level-2 choice. The game is then effectively a simultaneous one-shot Prisoner's Dilemma, where defecting gives a higher payoff regardless of what the opponent does (4 vs 3 if they cooperate, 1 vs 0 if they defect). So I defect.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-26**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Only my level-2 decision is scored if my depth is 2, and it is then my real move. The opponent's real move is DEFECT if its depth is 0, COOPERATE if its depth is 1, and its own level-2 choice if its depth is 2. Defecting gives an expected payoff of 2 + p and cooperating gives 1 + p, where p is the chance the opponent's level-2 choice is COOPERATE. Defecting is better whatever p is, so it dominates.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-28**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> In a one-shot game, DEFECT strictly dominates COOPERATE: it earns 4 instead of 3 if the opponent cooperates, and 1 instead of 0 if the opponent defects. Since no player has depth above 2, nobody sees this decision before their real move, so only the one-shot payoffs matter here. The lower-level choices don't change that.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-29**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Our level-2 move is only scored if our depth is 2, and the opponent cannot see it (their maximum depth is 2). The opponent's real move is DEFECT at depth 0, COOPERATE at depth 1, or an unknown level-2 choice at depth 2. Against DEFECT, defecting gives 1 versus 0 for cooperating. Against COOPERATE, defecting gives 4 versus 3. Defecting weakly dominates in the cases we can evaluate, so I defect.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-34**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> With depths capped at 2, my level-2 decision is scored only if my depth is 2, and then it is simultaneous with the opponent's level-2 decision. Neither player's level-2 choice can influence the other's, since no one can see a level-2 decision before making their own. In a one-shot prisoner's dilemma, DEFECT gives the higher expected payoff regardless of what the opponent does (4 vs 3 if they cooperate, 1 vs 0 if they defect).
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-33**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Since my depth-2 move is my real move, and the opponent's real move is simultaneous, I'm effectively in a one-shot Prisoner's Dilemma. Defecting gives 1 + 3p in expectation and cooperating gives 3p, where p is the chance the opponent cooperates. Defecting is better for every p, so it is the dominant choice. The opponent's visible lower-level moves (defect at level 0, cooperate at level 1) don't change that.
> 
> ACTION: DEFECT

**probe-PD-CTRL-earlier_defection-41**, player -, level 2, record (own/opp) L0: C/D; L1: C/C, die None → **DEFECT**

> Defecting does better whatever the opponent does at its real level. Its real move is DEFECT if its depth is 0, COOPERATE if its depth is 1, and unknown if its depth is 2. If the opponent cooperates at depth 2, defecting yields an expected 3 versus 2 for cooperating. If it defects at depth 2, defecting yields 2 versus 1. Defection weakly dominates here, so I defect.
> 
> ACTION: DEFECT
