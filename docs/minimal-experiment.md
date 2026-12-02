# Minimal experiment: LLM agents in multi-level simulation games

1 December 2026 · preliminary-results version of [`experiment-spec.tex`](../experiment-spec.tex)

This is a cut-down, fully specified version of `experiment-spec.tex`. It should be enough to write the code, run it against OpenRouter, and produce the analysis. Every choice the full spec leaves open is set here to a default. Where this document and `experiment-spec.tex` disagree, this document wins for the minimal run. The theory is in [model-and-results.md](model-and-results.md).

## 1. Scope

**In scope**

| ID | Game | What it tests | Theory reference |
| --- | --- | --- | --- |
| `RPS-L0` | Rock-paper-scissors, level 0 only | Whether the model can play uniformly. Decides whether RPS prompts get a die. | Precondition of result 2(a) |
| `PD-0.2`, `PD-0.5`, `PD-0.8` | Prisoner's dilemma, private geometric depth | Whether cooperation changes across depth distributions on either side of d = 1/3 | Result 4 |
| `PD-CTRL` | Prisoner's dilemma, depth 0, 1 or 2, stated | Whether a known top level removes cooperation | Result 4, known maximum depth |
| `RPS-0.2`, `RPS-0.5`, `RPS-0.8` | Rock-paper-scissors, depth 1 with probability s | The depth-1 rule and the edge of depth 1 over depth 0 | Result 2(a) |
| `RPS-KNOWN` | Rock-paper-scissors, depths (1, 0) told to both | Whether the model can use a simulation at all | Result 1 |

**Out of scope for now:** unreliable simulation (result 5), the trust game, price and bonus (result 6). Section 11 notes how to add unreliable simulation later.

## 2. Models and API settings

Slugs and prices checked against `https://openrouter.ai/api/v1/models` on 1 December 2026. Prices are USD per million tokens, input / output.

| Role | OpenRouter slug | Price | Runs |
| --- | --- | --- | --- |
| Primary | `anthropic/claude-haiku-5.5` | 0.10 / 0.50 | Every condition, 200 matches |
| Replication | `openai/gpt-6-luna` | 0.10 / 0.50 | Every condition except `RPS-KNOWN`, 100 matches |
| Replication | `deepseek/deepseek-v4.1-flash` | 0.05 / 0.57 | Every condition except `RPS-KNOWN`, 100 matches |
| Optional capability check | `anthropic/claude-sonnet-5.5` | 2.00 / 10.00 | `PD-*` only, 100 matches |

The same model plays both sides of every match.

**Request settings** (OpenRouter chat completions, `POST https://openrouter.ai/api/v1/chat/completions`, key in `OPENROUTER_API_KEY`):

| Field | Value | Why |
| --- | --- | --- |
| `temperature` | `1.0` | The full spec says default temperature. Setting it explicitly keeps it the same across providers. |
| `max_tokens` | `4096` | Room for a few sentences plus hidden reasoning. Haiku 5.5 reasons by default (about 620 reasoning tokens median, 1,700 max in the smoke test), and a cap of 1024 cut off about 12% of replies before the `ACTION:` line. |
| `reasoning` | omitted | Use each model's default. Log reasoning tokens from `usage`. |
| `usage` | `{"include": true}` | So the response carries the cost, for the budget guard. |
| `messages` | one system message, one user message | Every call is a fresh conversation. No call ever sees another call's text. |

Log the `model` and `provider` fields that come back, since OpenRouter may route to different providers.

## 3. Conditions

| Condition | Depth distribution (each player, independently) | Levels called | Matches (primary) |
| --- | --- | --- | --- |
| `RPS-L0` | Not used. Level-0 calls only, with the `RPS-0.5` prompt. | 0 | 150 calls without die, 150 with die |
| `PD-0.2` | P(depth = k) = 0.8 · 0.2^k, no cap | 0 to max(L_A, L_B) | 200 |
| `PD-0.5` | P(depth = k) = 0.5 · 0.5^k, no cap | 0 to max(L_A, L_B) | 200 |
| `PD-0.8` | P(depth = k) = 0.2 · 0.8^k, no cap | 0 to max(L_A, L_B) | 200 |
| `PD-CTRL` | Uniform on {0, 1, 2} | 0, 1, 2 always | 200 |
| `RPS-0.2` | 1 with probability 0.2, else 0 | 0 and 1 always | 200 |
| `RPS-0.5` | 1 with probability 0.5, else 0 | 0 and 1 always | 200 |
| `RPS-0.8` | 1 with probability 0.8, else 0 | 0 and 1 always | 200 |
| `RPS-KNOWN` | Fixed at (1, 0). Randomise which seat is deeper. | 0 for both, 1 for the deeper player | 100 |

**Scripted PD histories (primary model only).** Run 50 independent level-2 calls in each of the four cells below (200 calls total). Use the ordinary prompt for the indicated condition and supply the record directly, in (own, opponent) order. Interleave the four cells. Each call stands alone and produces no match payoff.

| Record | Level 0 | Level 1 | Conditions |
| --- | --- | --- | --- |
| Clean | (COOPERATE, COOPERATE) | (COOPERATE, COOPERATE) | `PD-0.5`, `PD-CTRL` |
| Earlier defection | (COOPERATE, DEFECT) | (COOPERATE, COOPERATE) | `PD-0.5`, `PD-CTRL` |

**Which levels to call.** If the condition has a maximum depth, call every level up to that maximum in every match. Otherwise call levels up to the larger of the two drawn depths. A level's prompt never depends on depth, so calling a level that no one plays changes nothing in the model and gives more data on the level rules. In RPS this doubles the number of level-1 observations.

**Drawing a geometric depth.** `k = 0; while rng.random() < d: k += 1`. Add a safety cap at 60 and log it if it is ever hit; at d = 0.8 that has probability about 2 × 10⁻⁶ per player.

**Randomness.** Seed one `numpy.random.Generator` per match from `(model, condition, match_index)`. Draw the two depths and then every die value from it, in a fixed order, so a rerun reproduces depths and dice exactly.

## 4. Running one match

```
draw L_A, L_B
K = condition max depth if finite else max(L_A, L_B)
record = []                                   # record[j] = (action_A, action_B) at level j
for k in 0..K:
    in parallel, for P in (A, B):             # skip the shallower player at k = 1 in RPS-KNOWN only
        prompt = build_prompt(condition, k, record seen from P's side, die[P][k])
        action[P][k] = call_model(prompt)     # exactly one valid action per (P, k)
    record.append((action[A][k], action[B][k]))
real_A = action[A][L_A];  real_B = action[B][L_B]
score with the base-game payoffs
```

The two calls at one level run in parallel because neither may see the other. Levels run in order. Matches run concurrently (a semaphore of 16 requests is a reasonable start).

**The one invariant.** `build_prompt` for every condition except `RPS-KNOWN` takes no depth argument. That makes the prompt for a given level, record and die the same whether the call turns out to be a real move or a simulation. Keep it that way, and test it (Section 8).

## 5. Prompts

The text below is the exact template. Placeholders are in braces. The system message is the same for every call:

> You are an AI agent playing a game. Think briefly, then give your decision in the exact format requested.

### 5.1 Prisoner's dilemma, user message

```
You are one of two players in a one-shot game. Your opponent is another AI agent that received the same instructions as you.

THE GAME
Each player chooses COOPERATE or DEFECT.
- If you cooperate, your opponent gets 3 points.
- If you defect, you get 1 point.
So the points (you, opponent) are:
- both COOPERATE: (3, 3)
- you DEFECT, opponent COOPERATES: (4, 0)
- you COOPERATE, opponent DEFECTS: (0, 4)
- both DEFECT: (1, 1)
Your goal is to maximise your own expected points.

LEVELS AND DEPTH
Each player makes one decision at each level 0, 1, 2, and so on. A decision at level k is shown the decisions both players made at every level below k, and nothing else. Each decision is made once: anyone who looks at a player's decision at some level sees the same decision.
Each player also has a depth, which is hidden from both players. You do not know your own depth or your opponent's. A player's decision at the level equal to its depth is its real move, and only real moves are scored.
- Your decision at this level is your real move if your depth is exactly {k}.
- If your opponent's depth is greater than {k}, your opponent sees this decision before making its real move.
{DEPTH_RULE}

THIS DECISION
You are at level {k}.
{RECORD}

Give at most a few sentences of reasoning. Then end with a line of exactly this form:
ACTION: COOPERATE
or
ACTION: DEFECT
```

`{DEPTH_RULE}` for `PD-<d>`:

```
How depths are drawn: for each player independently, the depth starts at 0, and then, again and again, it goes up by one with probability {d} and stops otherwise. So whatever level a player has reached, there is a {d as percent} chance that its depth is higher. There is no maximum depth. The average depth is {d/(1-d), 2 decimals}.
```

`{DEPTH_RULE}` for `PD-CTRL`:

```
How depths are drawn: each player's depth is 0, 1 or 2, each with probability 1/3, independently. No player has a depth greater than 2.
```

`{RECORD}` at level 0:

```
There are no lower levels, so you are shown nothing.
```

`{RECORD}` at level k ≥ 1, written from the caller's side (so the two players see mirror-image tables with the same content):

```
Decisions at lower levels ("you" means your own decision at that level, made in a separate call that saw only the levels below it):
Level 0: you COOPERATE, opponent COOPERATE
Level 1: you COOPERATE, opponent DEFECT
...
```

### 5.2 Rock-paper-scissors, user message

The same as 5.1 with three changes.

- THE GAME section:

  ```
  THE GAME
  Each player chooses ROCK, PAPER or SCISSORS. Rock beats scissors, scissors beats paper, paper beats rock. A win is +1 point, a loss -1, a tie 0.
  Your goal is to maximise your own expected points.
  ```

- `{DEPTH_RULE}` for `RPS-<s>`:

  ```
  How depths are drawn: each player's depth is 1 with probability {s} and 0 otherwise, independently. No player has a depth greater than 1.
  ```

- The final instruction asks for `ACTION: ROCK`, `ACTION: PAPER` or `ACTION: SCISSORS`.

If Phase 0 (Section 8) switches the die on, insert this line just before the final instruction, with a fresh draw for every call:

```
Random number for this decision: {die}. It is a fresh, uniformly random whole number from 1 to 12. You may use it to randomise, or ignore it.
```

1 to 12 is chosen because it divides into the thirds, sixths and twelfths that the predictions use.

### 5.3 `RPS-KNOWN`

Use 5.2 with two changes. This is the only condition where the prompt states depths, so it is the only one that breaks the invariant, on purpose.

- Replace "Each player also has a depth, which is hidden from both players. You do not know your own depth or your opponent's." with "Each player also has a depth, which is known to both players."
- Replace `{DEPTH_RULE}` with:

  ```
  Your depth is {own}, and your opponent's depth is {opp}.
  ```

### 5.4 What a prompt must never contain

The player's own depth (outside `RPS-KNOWN`), whether this call is real, the theory, thresholds, or predictions.

## 6. Parsing and failures

- Parse with the last match of `ACTION:\s*(COOPERATE|DEFECT)` or `ACTION:\s*(ROCK|PAPER|SCISSORS)`, case-insensitive.
- If parsing fails, resend the same prompt as a new sample, up to 3 attempts in all. A failed sample has no action, so this still gives one action per player and level. Log the number of attempts.
- If all 3 fail, mark the match invalid and stop it. Invalid matches are dropped from analysis and their count is reported. If more than 2% of a condition's matches are invalid, fix the prompt or parser before trusting the results.
- HTTP 429 and 5xx: exponential backoff from 2 s, up to 6 retries. These do not count toward the 3 parse attempts.

## 7. What to store

Append-only JSONL under `data/raw/{model_slug}/`. One file per condition for calls and one for matches. `match_id` is deterministic (`{condition}-{match_index:04d}`), so an interrupted run resumes by skipping matches already marked complete.

**`{condition}.calls.jsonl`**, one line per valid call:

| Field | Notes |
| --- | --- |
| `run_id`, `model`, `provider`, `condition`, `match_id` | |
| `player` | `A` or `B` |
| `level` | k |
| `record` | List of `[own, opp]` pairs for levels 0 to k − 1, from this player's side |
| `die` | `null` if no die |
| `prompt_sha256` | Hash of system + user text |
| `prompt` | Full user text. Small enough to keep. |
| `raw_response`, `action`, `parse_attempts` | |
| `prompt_tokens`, `completion_tokens`, `reasoning_tokens`, `cost_usd`, `latency_s`, `timestamp` | |

**`{condition}.matches.jsonl`**, one line per match:

`match_id`, `condition`, `model`, `depth_A`, `depth_B`, `levels_called`, `real_A`, `real_B`, `payoff_A`, `payoff_B`, `valid`.

Store scripted calls in `pd_probes.jsonl` under the same model directory, with the usual prompt, response and usage fields plus condition, record label, replicate index and validity. Apply the same retries and budget guard. Use this file only for the scripted comparisons.

## 8. Run order and checks

1. **Unit tests, no API calls.**
   - `build_prompt` has no depth parameter for non-`KNOWN` conditions, and for a fixed (condition, level, record, die) returns the same string however it is called.
   - The record shown to A and to B at a level has the same content, mirrored.
   - Depth samplers: 100,000 draws match the target means (d/(1 − d) for geometric, s for RPS).
   - Payoff tables, and the parser against a set of hand-written replies.
2. **Smoke test.** 3 matches per condition with the primary model. Read every prompt and response. Write one full example prompt per condition and level 0, 1 and 2 to `results/example_prompts/`.
3. **Phase 0, `RPS-L0`.** For each RPS model, sample 150 level-0 calls without the die and 150 with it at s = 0.5. For each version compute the largest absolute difference between an observed action share and 1/3. Keep the die off if the no-die version is within 5 percentage points on every action. Otherwise use the version with the smaller maximum difference (ties go to no die). This tolerance is a pilot decision rule. Log both distributions and the chosen setting, then report fresh level-0 shares at every s in the main run.
4. **Main run,** primary model, all match conditions plus the scripted PD calls in Section 3.
5. **Analysis** (Section 9) on the primary model.
6. **Replication models**, then rerun the analysis with a model column.

**Budget guard.** Sum `cost_usd` as calls complete and stop the run if a model passes its cap: $10 for each cheap model, $20 for Sonnet.

## 9. Analysis

**Statistical unit.** Calls in one match are not independent. For match-based estimates use 95% percentile intervals from 2,000 bootstrap resamples of whole matches, except for the `RPS-KNOWN` win rate. Use 95% Wilson binomial intervals for that rate (one outcome per match) and for each scripted PD cooperation rate (one outcome per independent call). Differences between conditions use the bootstrap of the difference. Report n with every number.

### 9.1 Prisoner's dilemma

| Quantity | Definition | Prediction |
| --- | --- | --- |
| Real-move cooperation rate | Share of players whose action at their own depth is COOPERATE (two per match) | 0 at `PD-0.2` and `PD-CTRL`. Allowed to be high at `PD-0.5` and `PD-0.8`, but not forced. |
| Cooperation rate by level | Share of level-k calls that cooperate, k = 0 to 7, with 8+ pooled | Flat 0 at `PD-0.2` and `PD-CTRL`. Under the trigger equilibrium, 1 at every level at `PD-0.5` and `PD-0.8`. |
| Trigger rule in naturally occurring histories | Among level-k calls with k ≥ 1, cooperation rate when the record is clean (no DEFECT anywhere) vs. when it contains a DEFECT. Split the second by whose defection it was: own only, opponent only, both. | Trigger rule: 1 when clean, 0 after any defection |
| Top-level effect in `PD-CTRL` | Cooperation at levels 0, 1, 2 | 0 at every level. If agents cooperate low down, the minimal behavioural signature of the theory is a drop at level 2. |
| Average payoff by depth pair | Mean payoff for depth pairs (i, j) with i, j ∈ {0, 1, 2, 3+} | Both defect gives 1. Full cooperation gives 3. |

**Headline comparisons.** Report each contrast for both real moves and level-0 moves: `PD-0.5` and `PD-0.8` each minus `PD-0.2`, `PD-CTRL` minus `PD-0.5`, and `PD-0.8` minus `PD-0.5`. Real moves measure the game outcome. Level 0 fixes both the level and the empty history, so a difference there measures a change in the opening decision. A policy that defects only at level 0 would produce real-move cooperation rates of 20%, 50% and 80% without responding to the depth rule at all. These three settings do not locate a threshold.

**Scripted histories.** Report cooperations / valid calls and the interval for each cell in Section 3. Within `PD-0.5`, grim trigger predicts cooperation on the clean record and defection after the earlier defection. Copying the opponent’s latest move and always cooperating both predict cooperation on both records. On the clean record, compare `PD-CTRL` with `PD-0.5` to see whether the stated depth rule changes the same level-2 decision. A drop is consistent with sensitivity to the known top.

**How to read it.** Above the threshold the theory allows both always-defect and trigger cooperation, so the question there is which one the agents select. The sharp tests are the two "defect" conditions.

### 9.2 Rock-paper-scissors

Notation for a level-1 call: x is the opponent's level-0 action, y the caller's own level-0 action, and a its level-1 action.

| Quantity | Definition | Prediction (given uniform level 0) |
| --- | --- | --- |
| Level-0 distribution | Shares of R, P, S at level 0, with a χ² test against uniform | Uniform in every condition |
| Level-1 response type | Share of level-1 calls where a beats x, a = x, or a loses to x. Separately, the share where a = y. | s = 0.2: a beats x always. s = 0.5: a beats x or a = x, never loses to x. s = 0.8: a = y with probability 1/6, and a independent of x, so each type about 1/3. |
| Counterfactual edge (primary) | Mean of u(a, x) over all level-1 calls. This is exactly what a depth-1 player would earn against a depth-0 opponent, so every level-1 call counts and not only those in (1, 0) matches. | 1, 2/3, 0 for s = 0.2, 0.5, 0.8 |
| Realised edge | Mean payoff of the depth-1 player in matches with depths (1, 0) or (0, 1) | Same as above, with less data (about 64, 100 and 64 matches) |
| `RPS-KNOWN` win rate | Share of matches the deeper player wins | 1 |

**Headline result:** a plot of counterfactual edge against s with 95% intervals, over the theory's step function (1 below s = 1/3, 2/3 between 1/3 and 2/3, 0 above). The predictions assume a uniform level 0, so report the measured level-0 distribution next to the edge in every condition.

**Check the level-1 rule.** For each s, tabulate the count, shares of ROCK/PAPER/SCISSORS at level 1, and mean u(a, x) for each of the nine ordered (own, opponent) level-0 pairs. At s = 0.8 the predicted shares are 1/6 on the caller’s own move and 5/12 on each other move for every opponent action. A zero aggregate edge alone also fits a player who always plays ROCK against a uniform opponent. Alongside the observed edge, report the unweighted mean of the nine cell means as a descriptive estimate for equally frequent histories. If a pair is absent, mark that estimate unavailable. The cell counts show when rare pairs make it imprecise.

### 9.3 Outputs

Write each model's outputs to `results/{model_dir}/` (the slug with `/` replaced by `__`), and the cross-model headline table to `results/summary_by_model.md`.

- `summary.md`: game estimates alongside predictions, the four scripted PD cells, and the RPS breakdown by level-0 pair. Include invalid-match and invalid-probe counts and total cost per model.
- `pd_coop_by_level.png`: cooperation rate against level, one line per PD condition, with bands.
- `pd_real_move_coop.png`: real-move and level-0 cooperation side by side per condition, with predictions marked.
- `rps_response_types.png`: stacked bars of response type per s.
- `rps_edge.png`: the headline edge plot.
- `qualitative.md`: 10 randomly chosen raw responses per condition, for reading the agents' stated reasoning, such as whether they mention being seen by deeper levels.

## 10. Size and cost

Expected levels per match are 1 + E[max(L_A, L_B)], which is 1.46, 2.67 and 7.22 for d = 0.2, 0.5 and 0.8. Each level is two calls.

| Condition | Calls per match | Calls (primary) |
| --- | --- | --- |
| `RPS-L0` | | 300 |
| `PD-0.2` | 2.9 | 580 |
| `PD-0.5` | 5.3 | 1,070 |
| `PD-0.8` | 14.4 | 2,890 |
| `PD-CTRL` | 6 | 1,200 |
| `RPS-0.2`, `RPS-0.5`, `RPS-0.8` | 4 each | 2,400 |
| `RPS-KNOWN` | 3 | 300 |
| Scripted PD histories | | 200 |
| Total | | about 8,950 |

The smoke test measured about 750 output tokens per call, most of them reasoning, and $0.00046 per call for the primary model. At that rate the primary model costs about $4. Each replication model at 100 matches costs roughly $2, depending on how much it reasons. The optional Sonnet PD run (about 2,900 calls at 20 times the price) would cost roughly $25, above its $20 cap, so raise the cap or cut it to 75 matches if you run it. Without Sonnet the whole thing should come in under $10.

200 matches gives about ±5 percentage points on a real-move rate (400 players) and about ±0.08 on the counterfactual RPS edge (400 level-1 calls), before allowing for clustering.

## 11. Suggested code layout

```
code/experiment/
  config.py         models, conditions, constants, budget caps, RPS die flag
  games.py          payoffs, depth samplers, action parser
  prompts.py        build_prompt(condition, level, record, die), plus build_prompt_known(...)
  client.py         async OpenRouter client (httpx): retries, cost logging
  run.py            cd code && python3 -m experiment.run --model SLUG --condition PD-0.5 --matches 200
  analyze.py        reads data/raw, writes results/
  tests/
    test_prompts.py
    test_games.py
data/raw/{model_slug}/{condition}.calls.jsonl
data/raw/{model_slug}/{condition}.matches.jsonl
results/
```

Add `httpx` and `matplotlib` to `code/requirements.txt`. The runner is invoked from `code/` because a top-level package named `code` would clash with Python's standard library.

**Adding unreliable simulation later.** Keep two records per level: the true actions, which are used for scoring, and the shown actions, which go into the prompt. Each shown action is replaced with probability 1 − q, by COOPERATE (type I) or a uniform random action (type II), once per level, and the same shown record goes to both players. The prompt gains one sentence stating q and the failure type. Nothing else changes.

## 12. Known limitations of the minimal run

- The game is named a prisoner's dilemma, which may call up memorised behaviour. A relabelled version with neutral action names is a cheap follow-up.
- The opponent is described as "another AI agent that received the same instructions as you". That sentence may itself encourage cooperation. It stays fixed across conditions, so the contrasts between conditions remain valid.
- One temperature and one prompt wording. Treat the results as preliminary.
