"""Payoffs, depth samplers, the action parser and seeding."""

import hashlib
import re

import numpy as np

from .config import GEOMETRIC_SAFETY_CAP, Condition

C, D = "COOPERATE", "DEFECT"
R, P, S = "ROCK", "PAPER", "SCISSORS"
ACTIONS = {"PD": (C, D), "RPS": (R, P, S)}

# key beats value
BEATS = {R: S, S: P, P: R}
BEATEN_BY = {v: k for k, v in BEATS.items()}  # BEATEN_BY[x] is the move that beats x


def pd_payoff(own: str, opp: str) -> int:
    """Cooperating gives the other player 3; defecting gives yourself 1."""
    return (3 if opp == C else 0) + (1 if own == D else 0)


def rps_payoff(own: str, opp: str) -> int:
    if own == opp:
        return 0
    return 1 if BEATS[own] == opp else -1


def payoff(game: str, own: str, opp: str) -> int:
    return pd_payoff(own, opp) if game == "PD" else rps_payoff(own, opp)


def response_type(a: str, x: str) -> str:
    """Relation of a level-1 action a to the opponent's level-0 action x."""
    if a == x:
        return "copies_x"
    return "beats_x" if BEATS[a] == x else "loses_to_x"


# --- depth samplers ----------------------------------------------------------


def sample_depth(cond: Condition, rng: np.random.Generator) -> tuple[int, bool]:
    """Return (depth, hit_safety_cap)."""
    if cond.kind == "geometric":
        k = 0
        while rng.random() < cond.param:
            k += 1
            if k >= GEOMETRIC_SAFETY_CAP:
                return k, True
        return k, False
    if cond.kind == "uniform":
        return int(rng.integers(0, cond.max_depth + 1)), False
    if cond.kind == "bernoulli":
        return int(rng.random() < cond.param), False
    raise ValueError(f"no depth sampler for kind {cond.kind!r}")


def make_rng(*parts) -> np.random.Generator:
    """Deterministic generator from a tuple of identifiers (model, condition, index)."""
    key = "|".join(str(p) for p in parts).encode()
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
    return np.random.default_rng(seed)


# --- parser ------------------------------------------------------------------

_PATTERNS = {
    "PD": re.compile(r"ACTION:\s*\**\s*(COOPERATE|DEFECT)\b", re.IGNORECASE),
    "RPS": re.compile(r"ACTION:\s*\**\s*(ROCK|PAPER|SCISSORS)\b", re.IGNORECASE),
}


def parse_action(text: str | None, game: str) -> str | None:
    """Last ACTION: line wins. Tolerates markdown bold around the action."""
    if not text:
        return None
    matches = _PATTERNS[game].findall(text)
    return matches[-1].upper() if matches else None
