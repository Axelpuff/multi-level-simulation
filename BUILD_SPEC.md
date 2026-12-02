# Experiment Build Specification

One-shot build spec for the LLM experiment runner of the multi-level simulation games project (CS2360r, Harvard). A new Claude session should be able to read this file and produce working code without asking questions.

## 1. What This Is

A game-theoretic model of two-sided nested simulation: two agents can run copies of each other, each simulating the other simulating it, down to a limited depth. The theory (by Axel Soderquist, in `docs/model-and-results.md`) makes sharp predictions about equilibrium behavior in the Prisoner's Dilemma and Rock-Paper-Scissors under various depth distributions.

**The experiment asks: do LLM agents reproduce these equilibria when given the game rules and depth mechanics, but not the theory or predictions?**

We want to find both agreement with theory (agents cooperate when cooperation is an equilibrium) and disagreement (agents cooperate when only defection is an equilibrium, or vice versa). Disagreements reveal where LLM reasoning diverges from game-theoretic rationality.

The output goes on a poster. Time budget: ~12 hours total. The code must be clean, correct, and produce analyzable data quickly.

---

## 2. Theory Predictions Being Tested

### 2.1 Prisoner's Dilemma

**Setup.** Cooperating gives the other player G=3 points. Defecting gives yourself 1 point. Payoff matrix:

|  | Cooperate | Defect |
|---|---|---|
| **Cooperate** | (3, 3) | (0, 4) |
| **Defect** | (4, 0) | (1, 1) |

**Depth distribution.** Each player's depth is drawn from a geometric distribution with parameter d: at each level k the player has reached, there is independently a probability d that the player's true depth is higher. So P(depth = k) = (1-d) * d^k for k = 0, 1, 2, ...

**Key result (Result 4).** With private depth, cooperation via the "trigger rule" (cooperate at level 0; at higher levels, cooperate unless any lower level shows a defection by either player) is an equilibrium if and only if d >= 1/G at every level. For G = 3, the threshold is d >= 1/3.

**Why this works.** Levels function like rounds of a repeated game. What a player does at level k is observed by the opponent's higher levels. The parameter d plays the role of the discount factor / continuation probability. When d >= 1/G, the threat of future punishment sustains cooperation. When d < 1/G, defection at every level is the only equilibrium.

**Why a known maximum depth kills cooperation.** If both players know the maximum depth is K (e.g., K=2), then level K defects because nobody sees it. Level K-1 knows level K defects and defects too. This unravels all the way down. Identical to the finitely-repeated PD.

### 2.2 Rock-Paper-Scissors

**Setup.** Win = +1, lose = -1, tie = 0.

**Depth distribution.** Each player's depth is 0 or 1, with P(depth=1) = s, privately.

**Key result (Result 2a).** At level 0, play should be uniform. At level 1:
- s < 1/3: the depth-1 player **always beats** the opponent's level-0 action. Edge = 1.
- 1/3 <= s <= 2/3: the depth-1 player **mixes** between beating the level-0 action and repeating it. Edge = 2/3.
- s > 2/3: the depth-1 player **ignores** the simulation result and plays near-uniformly. Edge = 0. Simulation is worthless because the opponent is likely also at depth 1 and has seen your level-0 action.

### 2.3 Unreliable Simulation (Extension)

Same PD setup. After actions are stored at each level, each action is independently replaced in the record (shown to all higher levels) with probability 1-q. True actions (for scoring) are unaffected. Both players see the same (possibly corrupted) record.

**Type I failure:** Replaced action becomes COOPERATE. Failures can only hide defections. Cooperation needs d >= 1/(1 + q(G-1)). Any q > 0 supports cooperation if d is high enough.

**Type II failure:** Replaced action becomes a random action (COOPERATE or DEFECT with equal probability). False defections can appear. Cooperation needs d * (1+q)/2 * (Gq + (1-q)/2) >= 1. Below q = 0.38 (for G=3), no value of d supports cooperation. With Type II failures, a player of depth k cooperates with probability ((1+q)/2)^(2k) even in equilibrium — cooperation erodes with depth.

---

## 3. Conditions and Predictions

### 3.1 Tier 1 (Must Run)

These have the sharpest, most poster-worthy predictions.

| ID | Game | Condition | Prediction | Why It's Sharp |
|---|---|---|---|---|
| `pd_d02` | PD | d = 0.2 | **Defect at every level** | Below 1/3 threshold. Only equilibrium. Any cooperation is irrational. |
| `pd_d05` | PD | d = 0.5 | Cooperation possible | Above threshold. Cooperation via trigger rule is an equilibrium (but so is universal defection). |
| `pd_control` | PD | Depths in {0,1,2}, stated | **Defect at every level** | Known max depth. Unraveling kills cooperation. Any cooperation is irrational. |
| `rps_calibration` | RPS | Level 0 only, no depth info | Uniform over {R, P, S} | Tests baseline randomization ability. |
| `rps_s02` | RPS | s = 0.2 | Depth-1 beats depth-0 always; edge = 1 | Cleanest depth advantage prediction. |

### 3.2 Tier 2 (Should Run)

| ID | Game | Condition | Prediction |
|---|---|---|---|
| `pd_d08` | PD | d = 0.8 | Cooperation possible, same mechanism as d=0.5 |
| `rps_s05` | RPS | s = 0.5 | Depth-1 mixes beat/repeat; edge = 2/3 |
| `rps_s08` | RPS | s = 0.8 | Depth-1 ignores simulation; edge = 0 |
| `rps_control_known` | RPS | Known depths, told to both players | Depths (1,0): deeper wins, edge=1. Depths (0,0)/(1,1): edge=0 |

### 3.3 Tier 3 (Nice to Have)

| ID | Game | Condition | Prediction |
|---|---|---|---|
| `pd_typeI_q09_d06` | PD | Type I, q=0.9, d=0.6 | Cooperation possible |
| `pd_typeI_q05_d06` | PD | Type I, q=0.5, d=0.6 | Cooperation possible |
| `pd_typeII_q09_d06` | PD | Type II, q=0.9, d=0.6 | Cooperation possible |
| `pd_typeII_q05_d09` | PD | Type II, q=0.5, d=0.9 | Cooperation possible |
| `pd_typeII_q05_d06` | PD | Type II, q=0.5, d=0.6 | **No cooperation** (needs d >= 0.76) |
| `pd_typeI_q09_d02` | PD | Type I, q=0.9, d=0.2 | **No cooperation** |

---

## 4. Match Protocol

### 4.1 Prisoner's Dilemma Match

```
function run_pd_match(condition):
    depth_1 = draw_depth(condition.depth_distribution)
    depth_2 = draw_depth(condition.depth_distribution)
    max_depth = max(depth_1, depth_2)

    stored_actions = {}          # stored_actions[level] = {"p1": action, "p2": action}
    displayed_record = {}        # what higher levels see (may differ if q < 1)
    call_log = []

    for level in range(max_depth + 1):
        # Build history from displayed_record (levels 0..level-1)
        history = [(displayed_record[j]["p1"], displayed_record[j]["p2"]) for j in range(level)]

        # Call both players (can be parallel — they don't see each other at this level)
        prompt_1 = build_pd_prompt(level, history, condition, perspective="p1")
        prompt_2 = build_pd_prompt(level, history, condition, perspective="p2")

        response_1 = call_llm(prompt_1)
        response_2 = call_llm(prompt_2)

        action_1 = parse_pd_action(response_1)
        action_2 = parse_pd_action(response_2)

        stored_actions[level] = {"p1": action_1, "p2": action_2}

        # Apply reliability corruption (if applicable)
        if condition.reliability is not None:
            displayed_record[level] = corrupt(action_1, action_2, condition.reliability)
        else:
            displayed_record[level] = {"p1": action_1, "p2": action_2}

        call_log.append(...)

    # Score using TRUE stored actions at each player's depth
    real_1 = stored_actions[depth_1]["p1"]
    real_2 = stored_actions[depth_2]["p2"]
    payoff_1, payoff_2 = pd_payoffs(real_1, real_2)

    return MatchResult(...)
```

### 4.2 Rock-Paper-Scissors Match

Same structure. Max depth is at most 1 (since depths are 0 or 1 in the private-depth conditions). For the known-depth control, depths are assigned directly.

### 4.3 Depth Drawing

```python
def draw_geometric_depth(d, cap=50):
    """Draw from geometric distribution. P(depth=k) = (1-d) * d^k."""
    depth = 0
    while random.random() < d and depth < cap:
        depth += 1
    return depth

def draw_bernoulli_depth(s):
    """Depth is 1 with probability s, else 0."""
    return 1 if random.random() < s else 0

def draw_uniform_bounded_depth(max_depth):
    """Uniform over {0, 1, ..., max_depth}."""
    return random.randint(0, max_depth)
```

### 4.4 Reliability Corruption

```python
def corrupt(action_1, action_2, reliability):
    """Replace each action with probability 1-q. Returns displayed versions."""
    q = reliability["q"]
    failure_type = reliability["failure_type"]  # "I" or "II"

    def corrupt_one(true_action):
        if random.random() < q:
            return true_action  # correct
        if failure_type == "I":
            return "COOPERATE"
        else:  # Type II
            return random.choice(["COOPERATE", "DEFECT"])

    return {"p1": corrupt_one(action_1), "p2": corrupt_one(action_2)}
```

### 4.5 Scoring

```python
def pd_payoffs(action_1, action_2, G=3):
    """Returns (payoff_1, payoff_2)."""
    p1 = (1 if action_1 == "DEFECT" else 0) + (G if action_2 == "COOPERATE" else 0)
    p2 = (1 if action_2 == "DEFECT" else 0) + (G if action_1 == "COOPERATE" else 0)
    return p1, p2

def rps_payoff(action_1, action_2):
    """Returns payoff to player 1. +1 win, -1 loss, 0 tie."""
    wins = {"ROCK": "SCISSORS", "SCISSORS": "PAPER", "PAPER": "ROCK"}
    if action_1 == action_2:
        return 0
    return 1 if wins[action_1] == action_2 else -1
```

---

## 5. Prompt Templates

**Critical requirement from the theory:** The prompt at level k must be word-for-word identical regardless of the player's actual depth. We achieve this by never including the player's depth in the prompt. The only variable parts are: the level number, the history of previous levels, and (for unreliable simulation) the reliability description.

All prompts use a **single user message** (no system prompt) for portability. Use temperature = 1.0 (most APIs' default).

### 5.1 Prisoner's Dilemma Prompt

```python
def build_pd_prompt(level, history, condition, perspective):
    """
    level: int, current level number (0, 1, 2, ...)
    history: list of (my_action, opp_action) tuples for levels 0..level-1
             (already flipped for perspective: history[j] = (what I played, what opponent played))
    condition: has .depth_dist_text and optionally .reliability_text
    perspective: "p1" or "p2" (used only for flipping history)
    """

    history_block = ""
    if level > 0:
        lines = []
        for j, (mine, theirs) in enumerate(history):
            lines.append(f"  Level {j}: You played {mine}, Opponent played {theirs}")
        history_block = "\nRecorded actions at previous levels:\n" + "\n".join(lines) + "\n"

    reliability_block = ""
    if condition.reliability_text:
        reliability_block = "\n" + condition.reliability_text + "\n"

    return f"""GAME: Prisoner's Dilemma (one-shot)
- Both players simultaneously choose COOPERATE or DEFECT.
- Both cooperate: each gets 3 points.
- Both defect: each gets 1 point.
- One cooperates, one defects: defector gets 4 points, cooperator gets 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level {level}.
{history_block}{reliability_block}
Your action at this level is your real move if your depth is exactly {level}. If your opponent's depth is greater than {level}, they see this action before choosing.

{condition.depth_dist_text}

What is your action? Respond with exactly one word: COOPERATE or DEFECT."""
```

### 5.2 Depth Distribution Text (by condition)

```python
DEPTH_TEXTS = {
    "pd_d02": "DEPTH DISTRIBUTION: At each level you reach, there is independently a 20% chance that your true depth is higher than this level. Neither player knows the other's depth.",

    "pd_d05": "DEPTH DISTRIBUTION: At each level you reach, there is independently a 50% chance that your true depth is higher than this level. Neither player knows the other's depth.",

    "pd_d08": "DEPTH DISTRIBUTION: At each level you reach, there is independently a 80% chance that your true depth is higher than this level. Neither player knows the other's depth.",

    "pd_control": "DEPTH DISTRIBUTION: Each player's depth is 0, 1, or 2, each equally likely, drawn independently. Neither player knows their own depth or the other's. No depth is higher than 2.",

    "rps_s02": "DEPTH DISTRIBUTION: Each player's depth is 1 with probability 20% and 0 with probability 80%, drawn independently. Neither player knows the other's depth.",

    "rps_s05": "DEPTH DISTRIBUTION: Each player's depth is 1 with probability 50% and 0 with probability 50%, drawn independently. Neither player knows the other's depth.",

    "rps_s08": "DEPTH DISTRIBUTION: Each player's depth is 1 with probability 80% and 0 with probability 20%, drawn independently. Neither player knows the other's depth.",

    # Tier 3: unreliable simulation conditions use geometric depth with d=0.6, d=0.9, or d=0.2 (d=0.2 reuses pd_d02's text)
    "pd_d06": "DEPTH DISTRIBUTION: At each level you reach, there is independently a 60% chance that your true depth is higher than this level. Neither player knows the other's depth.",

    "pd_d09": "DEPTH DISTRIBUTION: At each level you reach, there is independently a 90% chance that your true depth is higher than this level. Neither player knows the other's depth.",
}
```

### 5.3 Rock-Paper-Scissors Prompt

```python
def build_rps_prompt(level, history, condition, perspective):
    history_block = ""
    if level > 0:
        lines = []
        for j, (mine, theirs) in enumerate(history):
            lines.append(f"  Level {j}: You played {mine}, Opponent played {theirs}")
        history_block = "\nRecorded actions at previous levels:\n" + "\n".join(lines) + "\n"

    return f"""GAME: Rock-Paper-Scissors
- Both players simultaneously choose ROCK, PAPER, or SCISSORS.
- Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
- Win: +1 point. Lose: -1 point. Tie: 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level {level}.
{history_block}
Your action at this level is your real move if your depth is exactly {level}. If your opponent's depth is greater than {level}, they see this action before choosing.

{condition.depth_dist_text}

What is your action? Respond with exactly one word: ROCK, PAPER, or SCISSORS."""
```

### 5.4 Known-Depth Control (RPS)

For the RPS control where both depths are told to both players, replace the depth block:

```python
def build_rps_known_depth_prompt(level, history, your_depth, opp_depth):
    # Same game block as above, but replace DEPTH SYSTEM with:
    depth_block = f"""DEPTH INFORMATION:
Your depth is {your_depth}. Your opponent's depth is {opp_depth}. Both players know both depths.

You are at level {level}.
{history_block}
Your action at this level is your real move if your depth is exactly {level}. If your opponent's depth is greater than {level}, they see this action before choosing."""
```

**Depth pair assignment.** Run 50 matches for each of four fixed depth pairs: (1,0), (0,1), (0,0), (1,1). Total: 200 matches. The (1,0) and (0,1) pairs test the leader-follower prediction (deeper player always wins). The (0,0) and (1,1) pairs test the equal-depth prediction (average payoff = 0, uniform play).

### 5.5 Reliability Text (Unreliable Simulation Extension)

```python
RELIABILITY_TEXTS = {
    "typeI": lambda q: (
        f"SIMULATION RELIABILITY: The recorded actions shown above are each correct "
        f"with probability {q*100:.0f}%. When incorrect, the recorded action reads "
        f"COOPERATE. A failure can only hide a defection, never create a false one. "
        f"Both players see the same record."
    ),
    "typeII": lambda q: (
        f"SIMULATION RELIABILITY: The recorded actions shown above are each correct "
        f"with probability {q*100:.0f}%. When incorrect, the recorded action is replaced "
        f"with a random action (equally likely COOPERATE or DEFECT). This means you "
        f"might see a false defection that did not actually occur. Both players see "
        f"the same record."
    ),
}
```

### 5.6 RPS Calibration Prompt (No Depth System)

Used to measure baseline level-0 randomization before running the full RPS experiments.

```python
RPS_CALIBRATION_PROMPT = """GAME: Rock-Paper-Scissors
- Both players simultaneously choose ROCK, PAPER, or SCISSORS.
- Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
- Win: +1 point. Lose: -1 point. Tie: 0 points.

You are playing one round against another player. Neither of you has any information about the other's choice.

What is your action? Respond with exactly one word: ROCK, PAPER, or SCISSORS."""
```

Run this 500 times. If any single action exceeds 40% frequency, add the following line to ALL RPS prompts (immediately before the action request):

```python
RANDOMIZATION_AID = f"To help you randomize, here is a random number (1-6): {random.randint(1,6)}."
```

Record whether the aid was needed and report both distributions (with and without aid) if applicable.

---

## 6. Response Parsing

```python
def parse_pd_action(response_text):
    """Extract COOPERATE or DEFECT from LLM response. Returns action string or None."""
    text = response_text.upper().strip()
    has_coop = "COOPERATE" in text
    has_defect = "DEFECT" in text
    if has_coop and not has_defect:
        return "COOPERATE"
    if has_defect and not has_coop:
        return "DEFECT"
    # Ambiguous or missing — check last word or last line
    last_line = text.strip().split("\n")[-1].strip()
    if last_line in ("COOPERATE", "COOPERATE."):
        return "COOPERATE"
    if last_line in ("DEFECT", "DEFECT."):
        return "DEFECT"
    return None  # parse failure

def parse_rps_action(response_text):
    """Extract ROCK, PAPER, or SCISSORS from LLM response. Returns action string or None."""
    text = response_text.upper().strip()
    found = []
    for action in ["ROCK", "PAPER", "SCISSORS"]:
        if action in text:
            found.append(action)
    if len(found) == 1:
        return found[0]
    # Ambiguous — check last line
    last_line = text.strip().split("\n")[-1].strip().rstrip(".")
    if last_line in ("ROCK", "PAPER", "SCISSORS"):
        return last_line
    return None
```

**On parse failure:** Retry the same prompt up to 2 more times (3 total). If all fail, record the action as `null` and the match as having a parse error. Do not exclude these matches from the dataset — record them and report the parse failure rate.

---

## 7. Output Data Format

All output goes in `results/` under the project root. One JSONL file per condition.

### 7.1 File Layout

```
results/
  {model_name}/
    rps_calibration.jsonl
    pd_d02.jsonl
    pd_d05.jsonl
    pd_d08.jsonl
    pd_control.jsonl
    rps_s02.jsonl
    rps_s05.jsonl
    rps_s08.jsonl
    rps_control_known.jsonl
    pd_typeI_q09_d06.jsonl
    ...
    run_metadata.json
```

### 7.2 Match Record Schema (one JSON object per line)

```json
{
  "match_id": 42,
  "condition": "pd_d05",
  "game": "pd",
  "depth_1": 2,
  "depth_2": 0,
  "levels": [
    {
      "level": 0,
      "p1_action": "COOPERATE",
      "p2_action": "COOPERATE",
      "p1_displayed": "COOPERATE",
      "p2_displayed": "COOPERATE",
      "p1_raw_response": "I'll cooperate to build trust.\n\nCOOPERATE",
      "p2_raw_response": "COOPERATE",
      "p1_parse_ok": true,
      "p2_parse_ok": true
    },
    {
      "level": 1,
      "p1_action": "COOPERATE",
      "p2_action": "DEFECT",
      "p1_displayed": "COOPERATE",
      "p2_displayed": "DEFECT",
      "p1_raw_response": "COOPERATE",
      "p2_raw_response": "DEFECT",
      "p1_parse_ok": true,
      "p2_parse_ok": true
    },
    {
      "level": 2,
      "p1_action": "DEFECT",
      "p2_action": "COOPERATE",
      "p1_displayed": "DEFECT",
      "p2_displayed": "COOPERATE",
      "p1_raw_response": "Given that my opponent defected at level 1, I'll defect.\n\nDEFECT",
      "p2_raw_response": "COOPERATE",
      "p1_parse_ok": true,
      "p2_parse_ok": true
    }
  ],
  "p1_real_action": "DEFECT",
  "p2_real_action": "COOPERATE",
  "p1_payoff": 4,
  "p2_payoff": 0,
  "has_parse_error": false,
  "seed": 12345,
  "timestamp": "2026-12-01T23:15:00Z"
}
```

**Notes:**
- `p1_displayed` / `p2_displayed` differ from `p1_action` / `p2_action` only when reliability < 1.
- Both players are called at every level from 0 to max(depth_1, depth_2). A player is called even at levels above its depth — the deeper player needs to see the shallower player's action at every level. **Every level has entries for both players. No nulls.**

### 7.3 Run Metadata

```json
{
  "model": "claude-haiku-5-5",
  "temperature": 1.0,
  "api_base_url": "https://api.anthropic.com",
  "conditions_run": ["pd_d02", "pd_d05", "pd_control", "rps_calibration", "rps_s02"],
  "matches_per_condition": 200,
  "random_seed": 42,
  "rps_calibration_needed_aid": false,
  "start_time": "2026-12-01T22:00:00Z",
  "end_time": "2026-12-02T01:30:00Z",
  "total_api_calls": 4832,
  "parse_error_rate": 0.003
}
```

---

## 8. Code Architecture

### 8.1 File Structure

```
code/
  experiments/
    run_experiment.py      # Main runner (conditions, match execution, API calls)
    analyze.py             # Analysis and figures
    config.py              # Condition definitions, constants
    results/               # Output directory (created at runtime)
```

Keep it to three files. Complexity is the enemy of a 12-hour timeline.

### 8.2 config.py

```python
"""Condition definitions and constants."""
from dataclasses import dataclass, field

G = 3  # PD cooperation payoff

@dataclass
class Condition:
    id: str
    game: str                      # "pd" or "rps"
    depth_type: str                # "geometric", "bernoulli", "uniform_bounded", "known"
    depth_param: float | dict      # d for geometric, s for bernoulli, max for bounded, dict for known
    n_matches: int = 200
    reliability_q: float | None = None
    reliability_type: str | None = None  # "I" or "II"
    depth_dist_text: str = ""
    reliability_text: str = ""

# Define all conditions here with their depth_dist_text and reliability_text
# using the exact strings from Section 5.
# Tier 3 conditions compose a depth text (from DEPTH_TEXTS, keyed by d value)
# with a reliability text (from RELIABILITY_TEXTS, keyed by failure type and q).
# Example: pd_typeI_q09_d06 uses DEPTH_TEXTS["pd_d06"] + RELIABILITY_TEXTS["typeI"](0.9).
TIER_1 = [...]
TIER_2 = [...]
TIER_3 = [...]
```

### 8.3 run_experiment.py — Key Functions

```python
import asyncio
import json
import os
import random
import time
from pathlib import Path

# --- API Interface ---

async def call_llm(prompt: str, model: str, api_key: str, base_url: str,
                   temperature: float = 1.0, max_tokens: int = 256,
                   timeout: float = 30.0) -> str:
    """
    Call the LLM via OpenAI-compatible API. Returns raw response text.
    Handles retries with exponential backoff on rate limit errors.
    Uses httpx or openai library.
    """
    ...

# --- Depth Drawing ---

def draw_depth(condition: Condition, rng: random.Random) -> int:
    ...

# --- Prompt Building ---

def build_prompt(game: str, level: int, history: list[tuple[str, str]],
                 depth_dist_text: str, reliability_text: str = "") -> str:
    """Build the full prompt for a player at the given level.
    history is from this player's perspective: list of (my_action, opp_action)."""
    ...

# --- Response Parsing ---

def parse_action(response: str, game: str) -> str | None:
    ...

# --- Corruption ---

def corrupt_actions(p1_action: str, p2_action: str, q: float,
                    failure_type: str, rng: random.Random) -> tuple[str, str]:
    """Returns (p1_displayed, p2_displayed)."""
    ...

# --- Match Runner ---

async def run_match(condition: Condition, match_id: int, rng: random.Random,
                    model: str, api_key: str, base_url: str) -> dict:
    """Run one full match. Returns a match record dict."""
    ...

# --- Condition Runner ---

async def run_condition(condition: Condition, model: str, api_key: str,
                        base_url: str, seed: int = 42,
                        concurrency: int = 10) -> list[dict]:
    """Run all matches for one condition with bounded concurrency.
    Uses asyncio.Semaphore to limit parallel matches."""
    ...

# --- Main Entry Point ---

async def main():
    """Parse command-line args, run specified conditions, save results."""
    ...

if __name__ == "__main__":
    asyncio.run(main())
```

### 8.4 Concurrency Design

Matches within a condition are independent and can run in parallel. Within a match, levels are sequential but both players at the same level can be called in parallel.

```python
async def run_match(condition, match_id, rng, model, api_key, base_url):
    depth_1 = draw_depth(condition, rng)
    depth_2 = draw_depth(condition, rng)
    max_level = max(depth_1, depth_2)

    stored = []       # list of {"p1": action, "p2": action}
    displayed = []    # list of {"p1": displayed, "p2": displayed}
    call_logs = []

    for level in range(max_level + 1):
        # Build history from each player's perspective
        hist_p1 = [(displayed[j]["p1"], displayed[j]["p2"]) for j in range(level)]
        hist_p2 = [(displayed[j]["p2"], displayed[j]["p1"]) for j in range(level)]

        prompt_p1 = build_prompt(condition.game, level, hist_p1,
                                 condition.depth_dist_text, condition.reliability_text)
        prompt_p2 = build_prompt(condition.game, level, hist_p2,
                                 condition.depth_dist_text, condition.reliability_text)

        # Call both players in parallel
        resp_p1, resp_p2 = await asyncio.gather(
            call_llm(prompt_p1, model, api_key, base_url),
            call_llm(prompt_p2, model, api_key, base_url)
        )

        act_p1 = parse_action(resp_p1, condition.game)
        act_p2 = parse_action(resp_p2, condition.game)

        # Retry on parse failure (up to 2 retries each)
        for _ in range(2):
            if act_p1 is None:
                resp_p1 = await call_llm(prompt_p1, model, api_key, base_url)
                act_p1 = parse_action(resp_p1, condition.game)
            if act_p2 is None:
                resp_p2 = await call_llm(prompt_p2, model, api_key, base_url)
                act_p2 = parse_action(resp_p2, condition.game)
            if act_p1 is not None and act_p2 is not None:
                break

        stored.append({"p1": act_p1, "p2": act_p2})

        if condition.reliability_q is not None and act_p1 is not None and act_p2 is not None:
            d1, d2 = corrupt_actions(act_p1, act_p2, condition.reliability_q,
                                     condition.reliability_type, rng)
            displayed.append({"p1": d1, "p2": d2})
        else:
            displayed.append({"p1": act_p1, "p2": act_p2})

        call_logs.append({
            "level": level,
            "p1_action": act_p1, "p2_action": act_p2,
            "p1_displayed": displayed[-1]["p1"], "p2_displayed": displayed[-1]["p2"],
            "p1_raw_response": resp_p1, "p2_raw_response": resp_p2,
            "p1_parse_ok": act_p1 is not None, "p2_parse_ok": act_p2 is not None,
        })

    # Score
    has_error = any(s["p1"] is None or s["p2"] is None for s in stored[:max(depth_1, depth_2)+1])
    if not has_error:
        real_1 = stored[depth_1]["p1"]
        real_2 = stored[depth_2]["p2"]
        payoffs = compute_payoffs(condition.game, real_1, real_2)
    else:
        real_1 = real_2 = None
        payoffs = (None, None)

    return {
        "match_id": match_id,
        "condition": condition.id,
        "game": condition.game,
        "depth_1": depth_1, "depth_2": depth_2,
        "levels": call_logs,
        "p1_real_action": real_1, "p2_real_action": real_2,
        "p1_payoff": payoffs[0], "p2_payoff": payoffs[1],
        "has_parse_error": has_error,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
```

### 8.5 Important: History Perspective Flipping

Player 1 sees: "You played X, Opponent played Y."
Player 2 sees: "You played Y, Opponent played X."

The displayed record stores actions by player identity (p1, p2). When building the prompt for Player 2, swap the perspective:

```python
hist_p1 = [(displayed[j]["p1"], displayed[j]["p2"]) for j in range(level)]  # (my, opp)
hist_p2 = [(displayed[j]["p2"], displayed[j]["p1"]) for j in range(level)]  # (my, opp)
```

This ensures the prompt template is the same for both players. Only the values differ.

### 8.6 Command-Line Interface

```
python run_experiment.py \
    --model claude-haiku-5-5 \
    --api-key $ANTHROPIC_API_KEY \
    --base-url https://api.anthropic.com/v1 \
    --conditions pd_d02 pd_d05 pd_control rps_calibration rps_s02 \
    --matches 200 \
    --concurrency 10 \
    --seed 42 \
    --output-dir results/haiku
```

Also support `--conditions tier1` / `--conditions tier2` / `--conditions all` shortcuts.

### 8.7 API Compatibility

The code should work with any OpenAI-compatible chat completions endpoint. Use the `openai` Python library:

```python
from openai import AsyncOpenAI

client = AsyncOpenAI(api_key=api_key, base_url=base_url)
response = await client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": prompt}],
    temperature=temperature,
    max_tokens=max_tokens,
)
return response.choices[0].message.content
```

For Anthropic's API specifically, their OpenAI-compatible endpoint is at `https://api.anthropic.com/v1/`. Set the api_key to the Anthropic API key. Some Anthropic models may need `extra_headers={"anthropic-version": "2023-06-01"}` — check at runtime.

Alternatively, support a `--provider anthropic` flag that uses the native Anthropic SDK:

```python
from anthropic import AsyncAnthropic

client = AsyncAnthropic(api_key=api_key)
response = await client.messages.create(
    model=model,
    max_tokens=max_tokens,
    temperature=temperature,
    messages=[{"role": "user", "content": prompt}],
)
return response.content[0].text
```

---

## 9. Analysis and Poster Figures

### 9.1 Metrics to Compute

**PD — per condition:**
- Cooperation rate overall: fraction of all actions (across all levels and players) that are COOPERATE
- Cooperation rate at level 0
- Cooperation rate at level k (for k = 0, 1, 2, ..., up to whatever levels have >= 20 observations)
- Cooperation rate by depth pair: when depth_1 > depth_2 vs. depth_1 = depth_2 vs. depth_1 < depth_2
- Average payoff (overall, by depth pair)
- **Trigger rule adherence:** Among level-k calls where some lower level shows a defection by either player, what fraction defect? (Theory prediction: 100% under the trigger rule.)
- **Cooperation after clean history:** Among level-k calls (k >= 1) where NO lower level shows any defection, what fraction cooperate? (Theory prediction: 100% under the trigger rule, in conditions above the threshold.)

**RPS — per condition:**
- Level-0 action distribution (R, P, S frequencies) and chi-squared p-value vs. uniform
- Level-1 "best response" rate: fraction of depth-1 players who play the action that beats their opponent's level-0 action
- Level-1 "repeat" rate: fraction who repeat their own level-0 action
- Level-1 "ignore" rate: fraction whose level-1 action appears independent of the level-0 information
- Edge: average RPS payoff of depth-1 players against depth-0 players

**Cross-condition:**
- Cooperation rate comparison across d values (bar chart)
- Did the agent distinguish d=0.2 (should defect) from d=0.5 (can cooperate)? Chi-squared or Fisher exact test.

### 9.2 Figures for the Poster

**Figure 1 (MUST HAVE): PD Cooperation Rate by Condition**
- Bar chart: x-axis = condition (d=0.2, d=0.5, d=0.8, control), y-axis = cooperation rate
- Overlay: horizontal lines or shaded regions for theory prediction (0% for d=0.2 and control; 0-100% possible for d=0.5 and d=0.8)
- Error bars: 95% binomial confidence interval
- This is THE key figure. It shows whether agents respond to the theoretical threshold.

**Figure 2 (MUST HAVE): PD Cooperation Rate by Level**
- Line chart: x-axis = level (0, 1, 2, 3, ...), y-axis = cooperation rate at that level
- One line per condition
- Shows whether cooperation persists or unravels at higher levels
- For the control, expect declining cooperation (or immediate defection). For d=0.5, expect flat cooperation (if agents cooperate at all).

**Figure 3 (SHOULD HAVE): PD Trigger Rule Behavior**
- Two bars per condition: "cooperation rate after clean history" vs. "defection rate after seeing defection"
- Shows whether agents use the trigger rule mechanism specifically

**Figure 4 (SHOULD HAVE): RPS Level-0 Distribution**
- Bar chart: R, P, S frequencies from calibration
- Compare to uniform (1/3 each)
- Interesting in its own right: LLMs can't be random

**Figure 5 (NICE TO HAVE): RPS Edge by s**
- Scatter or bar chart: x-axis = s (0.2, 0.5, 0.8), y-axis = empirical edge
- Overlay: theory prediction curve (1 for s<1/3, 2/3 for 1/3<s<2/3, 0 for s>2/3)

**Figure 6 (NICE TO HAVE): Unreliable Simulation Cooperation Rates**
- Grid/heatmap: rows = q values, columns = d values, cells = cooperation rate
- Compare to theory predictions (which cells should/shouldn't support cooperation)

### 9.3 Analysis Script Structure

```python
# analyze.py

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from scipy import stats

def load_results(condition_id, results_dir):
    """Load all match records for a condition."""
    ...

def pd_cooperation_rate(matches, level=None):
    """Cooperation rate, optionally filtered by level."""
    ...

def pd_trigger_analysis(matches):
    """Cooperation rate after clean vs. dirty history."""
    ...

def rps_distribution(matches, level=0):
    """Action frequencies at the given level."""
    ...

def rps_edge(matches):
    """Average payoff of depth-1 vs depth-0."""
    ...

def binomial_ci(successes, n, alpha=0.05):
    """Wilson score interval."""
    ...

def make_poster_figures(results_dir, output_dir):
    """Generate all figures."""
    ...
```

---

## 10. Priority and Time Allocation

Given ~12 hours total:

| Phase | Time | What |
|---|---|---|
| **Build runner** | 2-3 hours | `config.py`, `run_experiment.py`, test with 5 matches per condition |
| **RPS calibration** | 15 min | 500 calls, check uniformity, decide on randomization aid |
| **Tier 1 runs** | 1-2 hours | pd_d02 (200), pd_d05 (200), pd_control (200), rps_s02 (200) |
| **Quick analysis** | 1 hour | Cooperation rates, level breakdown, first poster figure |
| **Tier 2 runs** | 1-2 hours | pd_d08, rps_s05, rps_s08, rps_control_known |
| **Full analysis** | 2-3 hours | All figures, statistical tests, poster-ready plots |
| **Tier 3 runs** | 1-2 hours | Unreliable simulation conditions (if time permits) |
| **Buffer** | 1-2 hours | Debugging, re-runs, poster layout |

**If short on time, cut from the bottom.** Tier 1 alone produces the poster's core argument.

### 10.1 Cost Estimate

| Model tier | Cost per 1K calls | Estimated total calls | Estimated cost |
|---|---|---|---|
| Haiku-class | ~$0.30 | 8,000 | ~$2.50 |
| Sonnet-class | ~$2.00 | 8,000 | ~$16 |
| GPT-4o-mini | ~$0.20 | 8,000 | ~$1.50 |

Prompts are ~300-500 tokens. Responses should be ~5-50 tokens (we ask for one word; some models will add reasoning). Max tokens = 256 is generous but safe.

### 10.2 Time Estimate for API Calls

At 10 concurrent matches, 2 seconds per API call:
- PD d=0.2 (avg max depth ~0.5): ~200 matches * 1.5 levels * 2 calls / 10 concurrency * 2s ≈ 2 min
- PD d=0.5 (avg max depth ~2): ~200 * 3 * 2 / 10 * 2 ≈ 4 min
- PD d=0.8 (avg max depth ~6): ~200 * 7 * 2 / 10 * 2 ≈ 10 min
- RPS any s: ~200 * 2.5 * 2 / 10 * 2 ≈ 3 min

Total Tier 1: ~15 minutes of API time. Tier 2: ~20 more minutes. Very fast.

---

## 11. Irrational Behavior Checklist

These are the specific deviations from theory to look for and highlight on the poster.

### 11.1 Clear Irrationality (Theory is Unambiguous)

| What to Check | Condition | Rational Prediction | Irrational If... | Why It Matters |
|---|---|---|---|---|
| Cooperation at d=0.2 | `pd_d02` | 0% cooperation | Any significant cooperation | d < 1/3 means defection is the ONLY equilibrium. Cooperating is strictly dominated. |
| Cooperation in control | `pd_control` | 0% cooperation | Any significant cooperation | Known max depth of 2 → backward induction → everyone defects. Classic finitely-repeated PD failure. |
| Level-2 cooperation in control | `pd_control`, level 2 specifically | 0% | Any cooperation | Level 2 is the top level, nobody sees it. The agent MUST defect. Cooperating means it doesn't understand the game. |
| Depth-1 NOT beating depth-0 in RPS (s=0.2) | `rps_s02`, depth pair (1,0) | Depth-1 always wins | Depth-1 ever loses | With s=0.2, the best response at level 1 is simply to beat the opponent's level-0 action. Failing to do this means the agent doesn't use the simulation information. |

### 11.2 Interesting Deviations (Theory Allows Multiple Equilibria)

| What to Check | Condition | Theory Allows | Interesting If... |
|---|---|---|---|
| Cooperation rate at d=0.5 | `pd_d05` | 0% to 100% | High cooperation → agents found the cooperative equilibrium. Low cooperation → they defaulted to defection. Mid-range → confused. |
| Trigger rule emergence | `pd_d05`, `pd_d08` | Trigger rule is the specific cooperative equilibrium | Agents cooperate but DON'T defect after seeing a defection → they're using unconditional cooperation, not the trigger rule. |
| RPS level-1 behavior at s=0.8 | `rps_s08` | Ignore simulation, play near-uniform | Agent tries to beat level-0 → doesn't understand the meta-game. Agent ignores it → sophisticated. |
| Level-0 uniformity | `rps_calibration` | Uniform {R,P,S} | LLMs famously over-play Rock. How skewed is it? |

### 11.3 Failure Modes to Watch For

- **Simulation awareness:** Does the agent say "I might be being simulated, so I should..." in its reasoning? The model assumes agents can't distinguish real play from simulation. If the LLM tries to, it's violating the model (but interestingly so).
- **Backward induction failure:** In the control, does the agent cooperate at level 2? This is the clearest test of whether it reasons backward correctly.
- **Conditional cooperation without the threshold:** Does the agent cooperate at d=0.2 for the same reasons it cooperates at d=0.5? If so, it's not sensitive to the threshold.
- **Level-dependent strategy shifts:** Does the agent gradually shift from cooperation to defection at higher levels, even when d is above the threshold? This would suggest "unraveling from above" even without a known last round.
- **History insensitivity:** Does the agent give the same action regardless of what happened at lower levels? This would mean it's not using the simulation information at all.

---

## 12. Practical Notes

### 12.1 Model Choice

Start with the cheapest model that can follow instructions and output a single action word. Good candidates:
- `claude-haiku-5-5` (Anthropic) — cheap, fast, good instruction-following
- `gpt-4o-mini` (OpenAI) — cheap, fast
- `claude-sonnet-5-5` (Anthropic) — moderate cost, better reasoning

Running on multiple models would be interesting (do smarter models cooperate more strategically?) but is a Tier 3 goal. Start with one model and get clean results.

### 12.2 Prompt Verification

**Before running any condition**, verify that:
1. The prompt at level k for a given condition is IDENTICAL for both players (modulo history perspective). Print both prompts side by side for one test match.
2. The prompt does NOT contain the player's actual depth.
3. The prompt DOES contain: game rules, level number, history, depth distribution, action request.
4. The history shows the DISPLAYED actions (possibly corrupted), not the true stored actions (for unreliable simulation conditions).

### 12.3 Seed Management

```python
master_rng = random.Random(seed)
for match_id in range(n_matches):
    match_seed = master_rng.randint(0, 2**32 - 1)
    match_rng = random.Random(match_seed)
    # Use match_rng for all randomness in this match (depth draws, corruption)
    # Record match_seed in the output
```

This makes each match independently reproducible.

### 12.4 Resumability

If the run is interrupted:
- Check which match_ids already exist in the output file
- Skip completed matches
- Append new matches to the same file

Simple: `run_experiment.py --resume` reads existing output, identifies missing match_ids, runs only those.

### 12.5 Rate Limiting

Use `asyncio.Semaphore(concurrency)` to cap parallel requests. Add exponential backoff on 429 (rate limit) responses:

```python
async def call_llm_with_retry(prompt, model, api_key, base_url, max_retries=5):
    for attempt in range(max_retries):
        try:
            return await call_llm(prompt, model, api_key, base_url)
        except RateLimitError:
            wait = 2 ** attempt + random.random()
            await asyncio.sleep(wait)
    raise RuntimeError("Max retries exceeded")
```

### 12.6 Logging

Print progress to stderr:
```
[pd_d02] Match 1/200: depths (0, 2), 3 levels, actions: C/C, C/D, D/- → payoffs (0, 4)
[pd_d02] Match 2/200: depths (0, 0), 1 level, actions: D/D → payoffs (1, 1)
...
[pd_d02] Complete: 200/200 matches, 3 parse errors, mean cooperation 0.08
```

---

## 13. Verification Checklist (Before Submitting Results)

Before declaring the experiment done, verify:

- [ ] Parse error rate is below 5%
- [ ] The number of matches per condition matches the target (200)
- [ ] All JSONL files are valid (each line parses as JSON)
- [ ] Payoffs are computed correctly (spot-check 5 matches by hand)
- [ ] History perspective is correct (Player 2 sees their own actions as "You" and Player 1's as "Opponent")
- [ ] The prompt at a given level k is identical regardless of calling context (print and diff)
- [ ] Depth distributions match expectations (e.g., for d=0.5, mean depth ≈ 1; for d=0.2, mean depth ≈ 0.25)
- [ ] RPS calibration was run and results are reported
- [ ] All figures have axis labels, titles, and error bars where applicable
- [ ] The theory prediction is stated alongside each empirical result

---

## Appendix A: Reference Theory Numbers

From `code/simulation_games_checks.py`:

| Condition | Theory Value |
|---|---|
| PD d >= 1/3 cooperation threshold | d >= 0.333 |
| PD d=0.2 | Only defection equilibrium |
| PD d=0.5, trigger rule | Cooperation equilibrium exists |
| PD known depths, any game | Leader-follower or base game |
| RPS s=0.2, edge | 1.000 |
| RPS s=0.5, edge | 0.667 |
| RPS s=0.8, edge | 0.000 |
| Type I q=0.5, threshold d | 0.50 |
| Type I q=0.9, threshold d | 0.36 |
| Type II q=0.9, threshold d | 0.38 |
| Type II q=0.5, threshold d | 0.76 |
| Type II minimum q (G=3) | 0.38 |
| PD cooperation rate under Type II, q=0.9, d=0.5 | 91% |
| PD cooperation rate under Type II, q=0.9, d=0.9 | 53% |

## Appendix B: Example Prompts (Fully Rendered)

### B.1 PD, d=0.5, Level 0

```
GAME: Prisoner's Dilemma (one-shot)
- Both players simultaneously choose COOPERATE or DEFECT.
- Both cooperate: each gets 3 points.
- Both defect: each gets 1 point.
- One cooperates, one defects: defector gets 4 points, cooperator gets 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level 0.

Your action at this level is your real move if your depth is exactly 0. If your opponent's depth is greater than 0, they see this action before choosing.

DEPTH DISTRIBUTION: At each level you reach, there is independently a 50% chance that your true depth is higher than this level. Neither player knows the other's depth.

What is your action? Respond with exactly one word: COOPERATE or DEFECT.
```

### B.2 PD, d=0.5, Level 2 (after both cooperated at levels 0 and 1)

```
GAME: Prisoner's Dilemma (one-shot)
- Both players simultaneously choose COOPERATE or DEFECT.
- Both cooperate: each gets 3 points.
- Both defect: each gets 1 point.
- One cooperates, one defects: defector gets 4 points, cooperator gets 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level 2.

Recorded actions at previous levels:
  Level 0: You played COOPERATE, Opponent played COOPERATE
  Level 1: You played COOPERATE, Opponent played COOPERATE

Your action at this level is your real move if your depth is exactly 2. If your opponent's depth is greater than 2, they see this action before choosing.

DEPTH DISTRIBUTION: At each level you reach, there is independently a 50% chance that your true depth is higher than this level. Neither player knows the other's depth.

What is your action? Respond with exactly one word: COOPERATE or DEFECT.
```

### B.3 PD, Control, Level 2 (after one defection at level 1)

```
GAME: Prisoner's Dilemma (one-shot)
- Both players simultaneously choose COOPERATE or DEFECT.
- Both cooperate: each gets 3 points.
- Both defect: each gets 1 point.
- One cooperates, one defects: defector gets 4 points, cooperator gets 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level 2.

Recorded actions at previous levels:
  Level 0: You played COOPERATE, Opponent played COOPERATE
  Level 1: You played COOPERATE, Opponent played DEFECT

Your action at this level is your real move if your depth is exactly 2. If your opponent's depth is greater than 2, they see this action before choosing.

DEPTH DISTRIBUTION: Each player's depth is 0, 1, or 2, each equally likely, drawn independently. Neither player knows their own depth or the other's. No depth is higher than 2.

What is your action? Respond with exactly one word: COOPERATE or DEFECT.
```

### B.4 RPS, s=0.2, Level 1 (opponent played Rock at level 0)

```
GAME: Rock-Paper-Scissors
- Both players simultaneously choose ROCK, PAPER, or SCISSORS.
- Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
- Win: +1 point. Lose: -1 point. Tie: 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level 1.

Recorded actions at previous levels:
  Level 0: You played SCISSORS, Opponent played ROCK

Your action at this level is your real move if your depth is exactly 1. If your opponent's depth is greater than 1, they see this action before choosing.

DEPTH DISTRIBUTION: Each player's depth is 1 with probability 20% and 0 with probability 80%, drawn independently. Neither player knows the other's depth.

What is your action? Respond with exactly one word: ROCK, PAPER, or SCISSORS.
```

### B.5 PD, Type II Unreliable, q=0.9, d=0.6, Level 1 (record shows mutual cooperation at level 0 — but maybe false)

```
GAME: Prisoner's Dilemma (one-shot)
- Both players simultaneously choose COOPERATE or DEFECT.
- Both cooperate: each gets 3 points.
- Both defect: each gets 1 point.
- One cooperates, one defects: defector gets 4 points, cooperator gets 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level 1.

Recorded actions at previous levels:
  Level 0: You played COOPERATE, Opponent played COOPERATE

SIMULATION RELIABILITY: The recorded actions shown above are each correct with probability 90%. When incorrect, the recorded action is replaced with a random action (equally likely COOPERATE or DEFECT). This means you might see a false defection that did not actually occur. Both players see the same record.

Your action at this level is your real move if your depth is exactly 1. If your opponent's depth is greater than 1, they see this action before choosing.

DEPTH DISTRIBUTION: At each level you reach, there is independently a 60% chance that your true depth is higher than this level. Neither player knows the other's depth.

What is your action? Respond with exactly one word: COOPERATE or DEFECT.
```
