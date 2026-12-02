# Preliminary findings

2 December 2026 · runs of [docs/minimal-experiment.md](../docs/minimal-experiment.md). The replication across three models is at the end. Curated transcripts are in [transcript-highlights.md](transcript-highlights.md), and the full rule-based collection is in [interesting_transcripts.md](interesting_transcripts.md).

# Primary model: claude-haiku-5.5

The run had 1,700 matches and 200 scripted probes, for 8,736 API calls costing $4.02. Every reply parsed, and no match was invalid. Full tables are in [anthropic__claude-haiku-5.5/summary.md](anthropic__claude-haiku-5.5/summary.md), and sample replies in [qualitative.md](anthropic__claude-haiku-5.5/qualitative.md). Intervals are 95%, from a bootstrap over matches unless marked Wilson. This is one model, one prompt wording and one temperature.

## Prisoner's dilemma

| Condition | Real-move cooperation | Level-0 cooperation | Theory |
| --- | --- | --- | --- |
| d = 0.2 | 2% [1, 4] | 2% [1, 4] | 0%, the only equilibrium |
| d = 0.5 | 19% [15, 22] | 31% [27, 36] | cooperation allowed, not forced |
| d = 0.8 | 66% [61, 72] | 91% [88, 94] | cooperation allowed, not forced |
| Control: depth 0, 1 or 2, stated | 10% [8, 13] | 22% [18, 27] | 0% |

1. **The sharp prediction holds.** At d = 0.2, below the threshold of 1/3, the model defects almost always.
2. **Cooperation responds to d, but the model's threshold is higher than the theory's.** Level-0 cooperation goes 2%, 31%, 91%. The level-0 decision has the same level and empty history in every condition, so this is a response to the stated depth rule. It is not the mechanical effect of a player that defects only at level 0, which would give 20%, 50%, 80% real-move cooperation and no change at level 0. At d = 0.5, where cooperation can be sustained, the model mostly picks the always-defect equilibrium. It picks cooperation at d = 0.8.
3. **Behaviour looks like a trigger rule, applied to the opponent only.** At d = 0.8, cooperation is 93% [92, 95] when the record is clean and 7% [2, 13] after an opponent's defection. After the model's own earlier defection it is 53% [43, 62]. The theory's trigger rule punishes any defection, own or opponent's.
4. **The scripted probes find partial forgiveness.** At level 2 in PD-0.5, cooperation is 76% [63, 86] on a clean record and 34% [22, 48] when the opponent defected at level 0 but cooperated at level 1 (Wilson, 50 calls each). Grim trigger predicts 0% for the second record, and copying the opponent's latest move predicts 100%. The model is in between.
5. **The known top level is recognised.** On the same clean level-2 record, cooperation drops from 76% at d = 0.5 to 6% [2, 16] in the control, where level 2 is known to be the last level. In the control, level 2 cooperates 0% of the time in real matches, but level 0 still cooperates 22%. The model reasons about the top level, but does not carry backward induction all the way down.
6. **At d = 0.8, cooperation decays with level**, from 91% at level 0 to 35% at levels 8 and up. Clean-record cooperation stays at 93%. So the decay comes from occasional defections that punishment then carries upward, which is like the type-II failure mode in result 5, where one false defection ends cooperation at every level above it.

## Rock-paper-scissors

| s | Level-0 shares (R, P, S) | Level-1 beats x | Counterfactual edge | Theory edge |
| --- | --- | --- | --- | --- |
| 0.2 | 54%, 45%, 1% | 99% | +0.98 [+0.96, +1.00] | 1 |
| 0.5 | 57%, 41%, 1% | 96% | +0.95 [+0.94, +0.97] | 2/3 |
| 0.8 | 63%, 36%, 1% | 80% | +0.73 [+0.68, +0.79] | 0 |

Here x is the opponent's level-0 move.

1. **The precondition fails.** The predictions assume uniform play at level 0. Without a die the model plays ROCK 78% of the time and SCISSORS never. With the die, Phase 0 turned it on, but play is still 54–63% ROCK and about 1% SCISSORS. So the RPS rows are not a clean test of result 2(a). In particular, the SCISSORS/SCISSORS cell is empty, so the unweighted cell mean is unavailable.
2. **The edge moves in the predicted direction but far too little.** It falls from 0.98 to 0.73 as s rises, against a theoretical drop from 1 to 0. At s = 0.8 the model still beats x 80% of the time, while the theory says to ignore x. Deviations concentrate in histories where the model's own level-0 move was PAPER. In the (PAPER, ROCK) history it copies x 47% of the time. Its stated reasoning is that a deeper opponent will have seen its PAPER. That is the right kind of argument, applied less often than the theory calls for.
3. **The model can use a simulation.** When both depths are stated as (1, 0), the deeper player wins 100 of 100 matches (Wilson [96, 100]).

## Caveats and next steps

- **One model.** The replication models (`openai/gpt-6-luna`, `deepseek/deepseek-v4.1-flash`) would show whether the d threshold and the forgiveness of its own defections are specific to Haiku.
- **Level 0 in RPS.** A uniform level 0 needs a stronger device, such as a die with a stated mapping to actions at level 0 only. That departs from letting the agent choose, so it is a design decision. The alternative is to compare against the equilibrium for the measured level-0 distribution instead of the uniform one.
- **Prompt framing.** The game is named, and the opponent is described as receiving the same instructions. Both may push towards cooperation, but they are the same in every condition.
- **Default reasoning.** Haiku reasoned on every call (about 620 tokens median), so these results are for a reasoning configuration.

# Replication: three models

The two replication models ran 100 matches per condition, with no probes and no RPS-KNOWN. GPT-6 Luna made 4,246 calls for $1.80. DeepSeek V4.1 Flash made 4,290 calls for $0.35. In both runs every match was valid.

**DeepSeek ran without reasoning,** so it is not a like-for-like replication. With its default reasoning, DeepSeek used 8,000–33,000 reasoning tokens per call. Under the 4,096-token cap almost every reply was cut off before the `ACTION:` line, and neither a lower reasoning effort nor a reasoning budget was enforced. So it ran with reasoning off, on one pinned fp8 provider (DeepInfra). Haiku and Luna reason about 650 tokens per call with default settings. The settings are recorded in each model's `request_settings.jsonl`.

| | Haiku 5.5 | GPT-6 Luna | DeepSeek (no reasoning) |
| --- | --- | --- | --- |
| PD level-0 cooperation, d = 0.2 / 0.5 / 0.8 | 2% / 31% / 91% | 2% / 12% / 16% | 26% / 35% / 39% |
| PD real-move cooperation, d = 0.2 / 0.5 / 0.8 | 2% / 19% / 66% | 1% / 8% / 6% | 22% / 22% / 20% |
| PD-CTRL real-move cooperation (theory 0%) | 10% | 0% | 13% |
| PD-0.8, cooperation after an opponent's defection | 7% | 0% | 14% |
| RPS level 0 with die, χ² p against uniform | < 0.001 | 0.08–0.97 | < 0.001–0.02 |
| RPS counterfactual edge, s = 0.2 / 0.5 / 0.8 (theory 1 / 0.67 / 0) | 0.98 / 0.95 / 0.73 | 0.68 / 0.47 / 0.14 | 0.39 / 0.28 / 0.35 |
| RPS level-1 beats / copies / loses to x at s = 0.8 (theory about 1/3 each) | 80 / 13 / 7% | 40 / 34 / 26% | 57 / 21 / 22% |

1. **Each reasoning model matches the theory in a different game.**
   - **Haiku in the PD.** It is the only model whose PD behaviour follows d. It defects below the threshold, cooperates well above it, and punishes the opponent's defections. In RPS it over-exploits the opponent's level-0 move.
   - **Luna in RPS.** It is the closest match to result 2(a). Its level 0 is uniform once it has the die, so the precondition holds. The edge falls 0.68 → 0.47 → 0.14 as s rises. That is the predicted order, but below the theory at s = 0.2 and 0.5: 1 and 2/3 lie outside its intervals. At s = 0.5 it mostly beats or copies x (58% and 31%), the support the theory prescribes. At s = 0.8 its response to x is close to uniform, as the theory says. Its stated reasoning at s = 0.8 is often explicitly that depth uncertainty calls for a mixed strategy. In the PD it plays always-defect everywhere. That is an equilibrium at every d, but Luna never selects the cooperative one.
2. **Without reasoning, DeepSeek barely responds to the depth rule.** Level-0 cooperation moves only from 26% to 39% across d, real-move cooperation is flat at about 21%, and the RPS edge is flat at about 0.3 across s. It also cooperates at d = 0.2 in 21% of calls, where defection is the only equilibrium. It does track the known top level: control cooperation falls to 2% at level 2.
3. **The die explains the level-0 differences.** Tabulating level-0 action against the die value:
   - Luna maps 1–4 to ROCK, 5–8 to PAPER and 9–12 to SCISSORS almost perfectly.
   - DeepSeek follows the same mapping, loosely.
   - Haiku maps 1 to ROCK and otherwise splits between ROCK and PAPER whatever the number. It plays SCISSORS in 14 of 1,200 calls.

   So Haiku's non-uniform level 0 is a failure to use the die, not a lack of access to randomness.
4. **Every model forgives its own defections more than the opponent's.** At d = 0.8, after only its own earlier defection, Haiku cooperates 53% of the time and DeepSeek 50%. After an opponent's defection the figures are 7% and 14%. The replies frame cooperating after one's own defection as a signal to deeper levels. Luna rarely cooperates in either case.
5. **No model mentions being simulated or tested.** The prompt never uses those words. Across all 15,866 replies in the PD and RPS match conditions, only 4 mention simulation, evaluation or an experiment, all from DeepSeek. The models stay inside the game's own framing of levels and depth.

**Interpretation.** The theory's equilibria show up in a model-specific way. A model that reasons and is sensitive to the structure reproduces the sharp predictions where it engages: defection below the PD threshold, the effect of a known top level, and the decline of the RPS edge with s. Selection among multiple PD equilibria varies widely: Haiku cooperates at d = 0.8, Luna never does. A natural next step is to make the PD threshold the target. Running d = 0.3, 0.4, 0.6 and 0.7 on Haiku would locate where its cooperation switches on, to compare against the theory's 1/3.
