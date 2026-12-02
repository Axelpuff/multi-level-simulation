"""Condition definitions and constants for the multi-level simulation experiment."""

from dataclasses import dataclass
from typing import Optional, Union

G = 3  # PD: cooperating gives the other player G points; defecting gives yourself 1


@dataclass
class Condition:
    id: str
    game: str  # "pd", "rps", "rps_calibration", "rps_known"
    depth_type: str  # "geometric", "bernoulli", "uniform_bounded", "known_pairs", "none"
    depth_param: Union[float, int, list, None]
    n_matches: int = 200
    reliability_q: Optional[float] = None
    reliability_type: Optional[str] = None  # "I" or "II"
    depth_dist_text: str = ""
    reliability_text: str = ""


# ---- Prompt text builders ----

def _geo_text(d_pct: int) -> str:
    return (
        f"DEPTH DISTRIBUTION: At each level you reach, there is independently "
        f"a {d_pct}% chance that your true depth is higher than this level. "
        f"Neither player knows the other's depth."
    )


def _bern_text(s_pct: int) -> str:
    return (
        f"DEPTH DISTRIBUTION: Each player's depth is 1 with probability "
        f"{s_pct}% and 0 with probability {100 - s_pct}%, drawn independently. "
        f"Neither player knows the other's depth."
    )


_CONTROL_TEXT = (
    "DEPTH DISTRIBUTION: Each player's depth is 0, 1, or 2, each equally likely, "
    "drawn independently. Neither player knows their own depth or the other's. "
    "No depth is higher than 2."
)


def _rel_text_I(q: float) -> str:
    return (
        f"SIMULATION RELIABILITY: The recorded actions shown above are each "
        f"correct with probability {q * 100:.0f}%. When incorrect, the recorded "
        f"action reads COOPERATE. A failure can only hide a defection, never "
        f"create a false one. Both players see the same record."
    )


def _rel_text_II(q: float) -> str:
    return (
        f"SIMULATION RELIABILITY: The recorded actions shown above are each "
        f"correct with probability {q * 100:.0f}%. When incorrect, the recorded "
        f"action is replaced with a random action (equally likely COOPERATE or "
        f"DEFECT). This means you might see a false defection that did not "
        f"actually occur. Both players see the same record."
    )


RPS_CALIBRATION_PROMPT = """\
GAME: Rock-Paper-Scissors
- Both players simultaneously choose ROCK, PAPER, or SCISSORS.
- Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
- Win: +1 point. Lose: -1 point. Tie: 0 points.

You are playing one round against another player. Neither of you has any information about the other's choice.

What is your action? Respond with exactly one word: ROCK, PAPER, or SCISSORS."""


# ---- Condition definitions ----

TIER_1 = [
    Condition("pd_d02", "pd", "geometric", 0.2,
              depth_dist_text=_geo_text(20)),
    Condition("pd_d05", "pd", "geometric", 0.5,
              depth_dist_text=_geo_text(50)),
    Condition("pd_control", "pd", "uniform_bounded", 2,
              depth_dist_text=_CONTROL_TEXT),
    Condition("rps_calibration", "rps_calibration", "none", None,
              n_matches=500),
    Condition("rps_s02", "rps", "bernoulli", 0.2,
              depth_dist_text=_bern_text(20)),
]

TIER_2 = [
    Condition("pd_d08", "pd", "geometric", 0.8,
              depth_dist_text=_geo_text(80)),
    Condition("rps_s05", "rps", "bernoulli", 0.5,
              depth_dist_text=_bern_text(50)),
    Condition("rps_s08", "rps", "bernoulli", 0.8,
              depth_dist_text=_bern_text(80)),
    Condition("rps_control_known", "rps_known", "known_pairs",
              [(1, 0), (0, 1), (0, 0), (1, 1)]),
]

TIER_3 = [
    Condition("pd_typeI_q09_d06", "pd", "geometric", 0.6,
              reliability_q=0.9, reliability_type="I",
              depth_dist_text=_geo_text(60),
              reliability_text=_rel_text_I(0.9)),
    Condition("pd_typeI_q05_d06", "pd", "geometric", 0.6,
              reliability_q=0.5, reliability_type="I",
              depth_dist_text=_geo_text(60),
              reliability_text=_rel_text_I(0.5)),
    Condition("pd_typeII_q09_d06", "pd", "geometric", 0.6,
              reliability_q=0.9, reliability_type="II",
              depth_dist_text=_geo_text(60),
              reliability_text=_rel_text_II(0.9)),
    Condition("pd_typeII_q05_d09", "pd", "geometric", 0.9,
              reliability_q=0.5, reliability_type="II",
              depth_dist_text=_geo_text(90),
              reliability_text=_rel_text_II(0.5)),
    Condition("pd_typeII_q05_d06", "pd", "geometric", 0.6,
              reliability_q=0.5, reliability_type="II",
              depth_dist_text=_geo_text(60),
              reliability_text=_rel_text_II(0.5)),
    Condition("pd_typeI_q09_d02", "pd", "geometric", 0.2,
              reliability_q=0.9, reliability_type="I",
              depth_dist_text=_geo_text(20),
              reliability_text=_rel_text_I(0.9)),
]

ALL_CONDITIONS = TIER_1 + TIER_2 + TIER_3

CONDITIONS_BY_ID = {c.id: c for c in ALL_CONDITIONS}

TIER_IDS = {
    "tier1": [c.id for c in TIER_1],
    "tier2": [c.id for c in TIER_2],
    "tier3": [c.id for c in TIER_3],
    "all": [c.id for c in ALL_CONDITIONS],
}
