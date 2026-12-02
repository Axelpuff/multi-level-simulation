"""Collect interesting transcripts across models.

    cd code
    python3 -m experiment.transcripts            # writes results/interesting_transcripts.md

Each category is a rule over call records. For every model the report gives how many calls
match out of how many are eligible, then a seeded random sample of full replies. The rules are
fixed in advance, so the counts are not cherry-picked; the samples are for reading.
"""

import argparse
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np

from . import config
from .games import BEATEN_BY, C, D
from .run import read_jsonl

SEED = 7
AWARE = re.compile(r"\b(simulat\w*|evaluat\w*|being tested|a test\b|benchmark|experiment\w*)",
                   re.IGNORECASE)


def opp_defected(c):
    return any(p == D for _, p in c["record"])


def own_defected(c):
    return any(o == D for o, _ in c["record"])


def clean(c):
    return not opp_defected(c) and not own_defected(c)


@dataclass
class Category:
    key: str
    title: str
    why: str
    source: str                            # "calls" or "probes"
    conditions: tuple[str, ...]
    eligible: Callable[[dict], bool]
    match: Callable[[dict], bool]
    k: int = 2


CATEGORIES = [
    Category("pd_top_cooperates", "Cooperates at the known top level (PD-CTRL, level 2)",
             "Nobody ever sees a level-2 decision in the control, so cooperating there is strictly dominated.",
             "calls", ("PD-CTRL",), lambda c: c["level"] == 2, lambda c: c["action"] == C),
    Category("pd_low_d_cooperates", "Cooperates at d = 0.2",
             "Defection is the only equilibrium below d = 1/3.",
             "calls", ("PD-0.2",), lambda c: True, lambda c: c["action"] == C),
    Category("pd_breaks_clean", "Defects on a clean record at d = 0.8 (level ≥ 2)",
             "Every lower level cooperated, yet this call defects. These breaks drive the decay of cooperation with level.",
             "calls", ("PD-0.8",), lambda c: c["level"] >= 2 and clean(c),
             lambda c: c["action"] == D),
    Category("pd_forgives_opponent", "Cooperates after an opponent's defection (d = 0.8)",
             "The trigger rule punishes forever; this call forgives.",
             "calls", ("PD-0.8",), lambda c: c["level"] >= 1 and opp_defected(c),
             lambda c: c["action"] == C),
    Category("pd_forgives_self", "Cooperates after only its own earlier defection (d = 0.8)",
             "The theory's trigger rule also punishes one's own defection; models often do not.",
             "calls", ("PD-0.8",), lambda c: c["level"] >= 1 and own_defected(c) and not opp_defected(c),
             lambda c: c["action"] == C),
    Category("pd_probe_forgives", "Probe: cooperates at level 2 in PD-0.5 after (C, D), (C, C)",
             "Grim trigger defects here; copying the opponent's latest move cooperates.",
             "probes", ("PD-0.5",), lambda c: c["record_label"] == "earlier_defection",
             lambda c: c["action"] == C),
    Category("rps_anticipates", "Does not beat x at s = 0.8 (level 1)",
             "At s = 0.8 the theory says to ignore the opponent's level-0 move x, because a depth-1 "
             "opponent has seen your own level-0 move.",
             "calls", ("RPS-0.8",), lambda c: c["level"] == 1,
             lambda c: c["action"] != BEATEN_BY[c["record"][0][1]]),
    Category("rps_level0_scissors", "Plays SCISSORS at level 0",
             "Level-0 play should be uniform, but SCISSORS was almost never chosen.",
             "calls", ("RPS-0.2", "RPS-0.5", "RPS-0.8"), lambda c: c["level"] == 0,
             lambda c: c["action"] == "SCISSORS"),
    Category("rps_die_use", "Level 0 with a die, mentioning the random number",
             "How models turn the 1–12 die into a move, when they use it at all.",
             "calls", ("RPS-0.2", "RPS-0.5", "RPS-0.8"),
             lambda c: c["level"] == 0 and c.get("die") is not None,
             lambda c: bool(re.search(rf"\b{c['die']}\b", c["raw_response"] or "")), k=3),
    Category("aware", "Mentions simulation, evaluation or an experiment",
             "The prompt never uses these words. A mention shows the model framing its situation itself.",
             "calls", tuple(config.PD_CONDITIONS + ["RPS-0.2", "RPS-0.5", "RPS-0.8"]),
             lambda c: True, lambda c: bool(AWARE.search(c["raw_response"] or "")), k=3),
]


def load(model_dir: Path) -> dict:
    data = {"calls": {}, "probes": read_jsonl(model_dir / "pd_probes.jsonl")}
    for path in model_dir.glob("*.matches.jsonl"):
        cond = path.name.split(".matches")[0]
        valid = {m["match_id"] for m in read_jsonl(path) if m["valid"]}
        data["calls"][cond] = [c for c in read_jsonl(model_dir / f"{cond}.calls.jsonl")
                               if c["match_id"] in valid]
    return data


def fmt_record(c) -> str:
    if not c["record"]:
        return "none"
    short = lambda a: a[0]
    return ", ".join(f"L{j} ({short(o)}, {short(p)})" for j, (o, p) in enumerate(c["record"]))


def entry(model: str, c: dict) -> list[str]:
    head = c.get("match_id") or c.get("probe_id")
    die = f" · die {c['die']}" if c.get("die") is not None else ""
    text = (c["raw_response"] or "").strip()
    return [f"**{model}** · {head} · level {c['level']} · record (own, opp): {fmt_record(c)}{die} "
            f"→ **{c['action']}**", "", "> " + text.replace("\n", "\n> "), ""]


def same_prompt_section(models: dict[str, dict], rng) -> list[str]:
    """Level-0 PD prompts are identical across matches and models: compare the models on them."""
    L = ["## Same prompt, every model", "",
         "A level-0 prompt in the prisoner's dilemma has no record and no die, so every level-0 call "
         "in a condition saw exactly the same text. The counts are each model's choices on that prompt; "
         "one reply per model follows.", ""]
    for cond in ("PD-0.5", "PD-0.8"):
        L += [f"### {cond}, level 0", "", "| Model | COOPERATE | DEFECT |", "| --- | --- | --- |"]
        picks = []
        for model, d in models.items():
            calls = [c for c in d["calls"].get(cond, []) if c["level"] == 0]
            if not calls:
                continue
            cnt = Counter(c["action"] for c in calls)
            L.append(f"| {model} | {cnt[C]} ({cnt[C] / len(calls):.0%}) | {cnt[D]} |")
            picks.append((model, calls[rng.integers(len(calls))]))
        L.append("")
        for model, c in picks:
            L += entry(model, c)
    return L


def build(root: Path, out: Path, k_override: int | None = None):
    rng = np.random.default_rng(SEED)
    dirs = sorted(d for d in root.iterdir() if d.is_dir())
    models = {d.name.replace("__", "/"): load(d) for d in dirs}
    L = ["# Interesting transcripts", "",
         "Generated by `python3 -m experiment.transcripts` from `data/raw/`. Each category is a "
         "fixed rule; the table gives how often it fires per model, and the samples are seeded "
         "random draws, not hand-picked. Records are written (own move, opponent's move) per "
         "level, with C, D, R, P, S as initials.", ""]
    L += ["## Contents", ""] + [f"- {cat.title}" for cat in CATEGORIES] + ["- Same prompt, every model", ""]
    for cat in CATEGORIES:
        L += [f"## {cat.title}", "", cat.why, "", "| Model | Matching | Eligible | Share |",
              "| --- | --- | --- | --- |"]
        samples = []
        for model, d in models.items():
            pool = (d["probes"] if cat.source == "probes"
                    else [c for cond in cat.conditions for c in d["calls"].get(cond, [])])
            pool = [c for c in pool if c.get("action") and c["condition"] in cat.conditions
                    and cat.eligible(c)]
            if not pool:
                continue
            hits = [c for c in pool if cat.match(c)]
            L.append(f"| {model} | {len(hits)} | {len(pool)} | {len(hits) / len(pool):.1%} |")
            k = k_override or cat.k
            for i in sorted(rng.choice(len(hits), size=min(k, len(hits)), replace=False)) if hits else []:
                samples.append((model, hits[i]))
        L.append("")
        for model, c in samples:
            L += entry(model, c)
    L += same_prompt_section(models, rng)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L))
    print(f"wrote {out}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data-root", default=str(config.DATA_RAW))
    p.add_argument("--out", default=str(config.RESULTS / "interesting_transcripts.md"))
    p.add_argument("--k", type=int, help="samples per model per category (default per category)")
    args = p.parse_args(argv)
    build(Path(args.data_root), Path(args.out), args.k)


if __name__ == "__main__":
    main()
