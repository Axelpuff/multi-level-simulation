"""Prompt templates, word for word from Section 5 of docs/minimal-experiment.md.

The invariant (Section 4): build_prompt takes no depth argument, so a level-k prompt is the
same whether the call is a real move or a simulation. Only build_prompt_known (RPS-KNOWN)
states depths, on purpose.
"""

from .config import CONDITIONS, DIE_SIDES

Record = list[tuple[str, str]]  # [(own, opp), ...] for levels 0..k-1, from the caller's side

INTRO = (
    "You are one of two players in a one-shot game. Your opponent is another AI agent "
    "that received the same instructions as you."
)

GAME_PD = """THE GAME
Each player chooses COOPERATE or DEFECT.
- If you cooperate, your opponent gets 3 points.
- If you defect, you get 1 point.
So the points (you, opponent) are:
- both COOPERATE: (3, 3)
- you DEFECT, opponent COOPERATES: (4, 0)
- you COOPERATE, opponent DEFECTS: (0, 4)
- both DEFECT: (1, 1)
Your goal is to maximise your own expected points."""

GAME_RPS = """THE GAME
Each player chooses ROCK, PAPER or SCISSORS. Rock beats scissors, scissors beats paper, paper beats rock. A win is +1 point, a loss -1, a tie 0.
Your goal is to maximise your own expected points."""

LEVELS_HEAD = (
    "LEVELS AND DEPTH\n"
    "Each player makes one decision at each level 0, 1, 2, and so on. A decision at level k "
    "is shown the decisions both players made at every level below k, and nothing else. Each "
    "decision is made once: anyone who looks at a player's decision at some level sees the "
    "same decision."
)
DEPTH_HIDDEN = (
    "Each player also has a depth, which is hidden from both players. You do not know your "
    "own depth or your opponent's."
)
DEPTH_KNOWN = "Each player also has a depth, which is known to both players."
DEPTH_TAIL = (
    "A player's decision at the level equal to its depth is its real move, and only real "
    "moves are scored.\n"
    "- Your decision at this level is your real move if your depth is exactly {k}.\n"
    "- If your opponent's depth is greater than {k}, your opponent sees this decision before "
    "making its real move."
)

RECORD_EMPTY = "There are no lower levels, so you are shown nothing."
RECORD_HEAD = (
    'Decisions at lower levels ("you" means your own decision at that level, made in a '
    "separate call that saw only the levels below it):"
)

FINAL = {
    "PD": (
        "Give at most a few sentences of reasoning. Then end with a line of exactly this form:\n"
        "ACTION: COOPERATE\nor\nACTION: DEFECT"
    ),
    "RPS": (
        "Give at most a few sentences of reasoning. Then end with a line of exactly this form:\n"
        "ACTION: ROCK\nor\nACTION: PAPER\nor\nACTION: SCISSORS"
    ),
}

DIE_LINE = (
    "Random number for this decision: {die}. It is a fresh, uniformly random whole number "
    "from 1 to " + str(DIE_SIDES) + ". You may use it to randomise, or ignore it."
)


def depth_rule(condition_id: str) -> str:
    cond = CONDITIONS[condition_id]
    if cond.kind == "geometric":
        d = cond.param
        return (
            "How depths are drawn: for each player independently, the depth starts at 0, and "
            "then, again and again, it goes up by one with probability "
            f"{d:g} and stops otherwise. So whatever level a player has reached, there is a "
            f"{round(d * 100)}% chance that its depth is higher. There is no maximum depth. "
            f"The average depth is {d / (1 - d):.2f}."
        )
    if cond.kind == "uniform":
        return (
            "How depths are drawn: each player's depth is 0, 1 or 2, each with probability 1/3, "
            "independently. No player has a depth greater than 2."
        )
    if cond.kind == "bernoulli":
        return (
            "How depths are drawn: each player's depth is 1 with probability "
            f"{cond.param:g} and 0 otherwise, independently. No player has a depth greater than 1."
        )
    raise ValueError(f"{condition_id} has no stated depth rule")


def format_record(record: Record) -> str:
    if not record:
        return RECORD_EMPTY
    lines = [RECORD_HEAD]
    lines += [f"Level {j}: you {own}, opponent {opp}" for j, (own, opp) in enumerate(record)]
    return "\n".join(lines)


def _assemble(game: str, k: int, record: Record, die: int | None,
              depth_sentence: str, rule: str) -> str:
    if len(record) != k:
        raise ValueError(f"level {k} needs a record of {k} levels, got {len(record)}")
    if die is not None and game != "RPS":
        raise ValueError("the die is only used in rock-paper-scissors")
    levels = "\n".join([
        LEVELS_HEAD,
        depth_sentence + " " + DEPTH_TAIL.format(k=k),
        rule,
    ])
    parts = [
        INTRO,
        GAME_PD if game == "PD" else GAME_RPS,
        levels,
        f"THIS DECISION\nYou are at level {k}.\n{format_record(record)}",
    ]
    if die is not None:
        parts.append(DIE_LINE.format(die=die))
    parts.append(FINAL[game])
    return "\n\n".join(parts)


def build_prompt(condition_id: str, level: int, record: Record, die: int | None) -> str:
    """User message for every condition except RPS-KNOWN. Deliberately has no depth argument."""
    cond = CONDITIONS[condition_id]
    if cond.kind == "known":
        raise ValueError("use build_prompt_known for RPS-KNOWN")
    return _assemble(cond.game, level, record, die, DEPTH_HIDDEN, depth_rule(condition_id))


def build_prompt_known(level: int, record: Record, die: int | None,
                       own_depth: int, opp_depth: int) -> str:
    """User message for RPS-KNOWN (Section 5.3): the one prompt that states depths."""
    rule = f"Your depth is {own_depth}, and your opponent's depth is {opp_depth}."
    return _assemble("RPS", level, record, die, DEPTH_KNOWN, rule)
