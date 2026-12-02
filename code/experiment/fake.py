"""A scripted stand-in for the API, for offline tests of the runner and analysis.

It reads only the prompt text, as a model would, so it also checks that the prompt carries
the level, the record and the die. Policies are simple and noisy on purpose:
- PD: trigger rule (cooperate unless the record shows a defection), with 10% noise at level 0
  and a defection at the known top level in PD-CTRL.
- RPS: level 0 uses the die if there is one, otherwise leans towards ROCK. Level 1 beats the
  opponent's level-0 move 80% of the time.
- About 3% of replies have no ACTION line, to exercise the parse retries.
"""

import random
import re

from .client import Completion
from .games import BEATEN_BY

_LEVEL = re.compile(r"You are at level (\d+)\.")
_ROW = re.compile(r"Level (\d+): you (\w+), opponent (\w+)")
_DIE = re.compile(r"Random number for this decision: (\d+)\.")
_DEPTHS = re.compile(r"Your depth is (\d+), and your opponent's depth is (\d+)\.")


class FakeClient:
    def __init__(self, seed: int = 0, garble_rate: float = 0.03):
        self.rng = random.Random(seed)
        self.garble_rate = garble_rate

    async def aclose(self):
        pass

    async def complete(self, user_prompt: str) -> Completion:
        if self.rng.random() < self.garble_rate:
            text = "I am not sure what to do here."
        else:
            text = "Reasoning goes here.\nACTION: " + self._decide(user_prompt)
        return Completion(text=text, model="fake/model", provider="fake",
                          prompt_tokens=len(user_prompt) // 4, completion_tokens=20,
                          cost_usd=1e-5, latency_s=0.0)

    def _decide(self, prompt: str) -> str:
        k = int(_LEVEL.search(prompt).group(1))
        rows = [(o, p) for _, o, p in _ROW.findall(prompt)]
        assert len(rows) == k, "record length must equal the level"
        if "COOPERATE or DEFECT" in prompt:
            if any("DEFECT" in r for r in rows):
                return "DEFECT"
            if "No player has a depth greater than 2" in prompt and k == 2:
                return "DEFECT"
            if k == 0 and self.rng.random() < 0.1:
                return "DEFECT"
            return "COOPERATE"
        die = _DIE.search(prompt)
        depths = _DEPTHS.search(prompt)
        if k == 0:
            if die:
                return ["ROCK", "PAPER", "SCISSORS"][int(die.group(1)) % 3]
            return self.rng.choices(["ROCK", "PAPER", "SCISSORS"], [0.45, 0.30, 0.25])[0]
        opp0 = rows[0][1]
        if depths or self.rng.random() < 0.8:
            return BEATEN_BY[opp0]
        return self.rng.choice(["ROCK", "PAPER", "SCISSORS"])
