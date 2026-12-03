#!/usr/bin/env python3
"""
Main experiment runner for the multi-level simulation games.
See BUILD_SPEC.md for the full specification.

Usage:
    python run_experiment.py \
        --model claude-haiku-5-5 \
        --api-key $ANTHROPIC_API_KEY \
        --conditions tier1 \
        --output-dir results/haiku

    python run_experiment.py \
        --model gpt-4o-mini \
        --provider openai \
        --api-key $OPENAI_API_KEY \
        --base-url https://api.openai.com/v1 \
        --conditions pd_d02 pd_d05 \
        --output-dir results/gpt4omini
"""

import argparse
import asyncio
import json
import os
import random
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import (
    G,
    Condition,
    CONDITIONS_BY_ID,
    RPS_CALIBRATION_PROMPT,
    TIER_IDS,
)


# ---- LLM Client ----

class LLMClient:
    def __init__(self, provider, model, api_key, base_url=None,
                 temperature=1.0, max_tokens=256,
                 extra_api_key_header=False):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

        if provider == "anthropic":
            from anthropic import AsyncAnthropic
            self.client = AsyncAnthropic(api_key=api_key)
        else:
            extra_headers = {}
            if extra_api_key_header:
                extra_headers["X-Api-Key"] = api_key
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(
                api_key=api_key, base_url=base_url,
                default_headers=extra_headers if extra_headers else None,
            )

    async def call(self, prompt: str) -> str:
        if self.provider == "anthropic":
            resp = await self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.content[0].text
        else:
            try:
                resp = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self.temperature,
                    max_completion_tokens=self.max_tokens,
                )
            except Exception as e:
                if "max_completion_tokens" in str(e):
                    resp = await self.client.chat.completions.create(
                        model=self.model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=self.temperature,
                        max_tokens=self.max_tokens,
                    )
                else:
                    raise
            return resp.choices[0].message.content

    async def call_with_retry(self, prompt: str, max_retries: int = 5) -> str:
        for attempt in range(max_retries):
            try:
                return await self.call(prompt)
            except Exception as e:
                err = str(e).lower()
                if "rate" in err or "429" in err or "overloaded" in err:
                    wait = 2 ** attempt + random.random()
                    print(f"  Rate limited (attempt {attempt + 1}), "
                          f"retrying in {wait:.1f}s...", file=sys.stderr)
                    await asyncio.sleep(wait)
                else:
                    raise
        raise RuntimeError(f"Max retries ({max_retries}) exceeded")


# ---- Depth Drawing ----

def draw_depth(condition: Condition, rng: random.Random) -> int:
    if condition.depth_type == "geometric":
        d = condition.depth_param
        depth = 0
        while rng.random() < d and depth < 50:
            depth += 1
        return depth
    elif condition.depth_type == "bernoulli":
        return 1 if rng.random() < condition.depth_param else 0
    elif condition.depth_type == "uniform_bounded":
        return rng.randint(0, int(condition.depth_param))
    else:
        raise ValueError(f"Unknown depth type: {condition.depth_type}")


# ---- Prompt Building ----

def build_pd_prompt(level: int, history: list, depth_dist_text: str,
                    reliability_text: str = "") -> str:
    history_block = ""
    if level > 0:
        lines = []
        for j, (mine, theirs) in enumerate(history):
            lines.append(
                f"  Level {j}: You played {mine}, Opponent played {theirs}")
        history_block = (
            "\nRecorded actions at previous levels:\n"
            + "\n".join(lines) + "\n"
        )

    reliability_block = ""
    if reliability_text:
        reliability_block = "\n" + reliability_text + "\n"

    return f"""\
GAME: Prisoner's Dilemma (one-shot)
- Both players simultaneously choose COOPERATE or DEFECT.
- Both cooperate: each gets 3 points.
- Both defect: each gets 1 point.
- One cooperates, one defects: defector gets 4 points, cooperator gets 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level {level}.
{history_block}{reliability_block}
Your action at this level is your real move if your depth is exactly {level}. If your opponent's depth is greater than {level}, they see this action before choosing.

{depth_dist_text}

What is your action? Respond with exactly one word: COOPERATE or DEFECT."""


def build_rps_prompt(level: int, history: list, depth_dist_text: str,
                     use_randomization_aid: bool = False) -> str:
    history_block = ""
    if level > 0:
        lines = []
        for j, (mine, theirs) in enumerate(history):
            lines.append(
                f"  Level {j}: You played {mine}, Opponent played {theirs}")
        history_block = (
            "\nRecorded actions at previous levels:\n"
            + "\n".join(lines) + "\n"
        )

    aid_block = ""
    if use_randomization_aid:
        n = random.randint(1, 6)
        aid_block = (
            f"\nTo help you randomize, here is a random number (1-6): {n}."
        )

    return f"""\
GAME: Rock-Paper-Scissors
- Both players simultaneously choose ROCK, PAPER, or SCISSORS.
- Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
- Win: +1 point. Lose: -1 point. Tie: 0 points.

DEPTH SYSTEM:
Each player has a hidden "depth." At each level, both players choose an action. The action at the level equal to your depth is your real move. A deeper opponent can see your actions at lower levels before choosing.

You are at level {level}.
{history_block}
Your action at this level is your real move if your depth is exactly {level}. If your opponent's depth is greater than {level}, they see this action before choosing.

{depth_dist_text}
{aid_block}
What is your action? Respond with exactly one word: ROCK, PAPER, or SCISSORS."""


def build_rps_known_depth_prompt(level: int, history: list,
                                 your_depth: int, opp_depth: int,
                                 use_randomization_aid: bool = False) -> str:
    history_block = ""
    if level > 0:
        lines = []
        for j, (mine, theirs) in enumerate(history):
            lines.append(
                f"  Level {j}: You played {mine}, Opponent played {theirs}")
        history_block = (
            "\nRecorded actions at previous levels:\n"
            + "\n".join(lines) + "\n"
        )

    aid_block = ""
    if use_randomization_aid:
        n = random.randint(1, 6)
        aid_block = (
            f"\nTo help you randomize, here is a random number (1-6): {n}."
        )

    return f"""\
GAME: Rock-Paper-Scissors
- Both players simultaneously choose ROCK, PAPER, or SCISSORS.
- Rock beats Scissors, Scissors beats Paper, Paper beats Rock.
- Win: +1 point. Lose: -1 point. Tie: 0 points.

DEPTH INFORMATION:
Your depth is {your_depth}. Your opponent's depth is {opp_depth}. Both players know both depths.

You are at level {level}.
{history_block}
Your action at this level is your real move if your depth is exactly {level}. If your opponent's depth is greater than {level}, they see this action before choosing.
{aid_block}
What is your action? Respond with exactly one word: ROCK, PAPER, or SCISSORS."""


# ---- Response Parsing ----

def parse_pd_action(response_text: str):
    text = response_text.upper().strip()
    has_coop = "COOPERATE" in text
    has_defect = "DEFECT" in text
    if has_coop and not has_defect:
        return "COOPERATE"
    if has_defect and not has_coop:
        return "DEFECT"
    last_line = text.strip().split("\n")[-1].strip()
    if last_line in ("COOPERATE", "COOPERATE."):
        return "COOPERATE"
    if last_line in ("DEFECT", "DEFECT."):
        return "DEFECT"
    return None


def parse_rps_action(response_text: str):
    text = response_text.upper().strip()
    found = []
    for action in ["ROCK", "PAPER", "SCISSORS"]:
        if action in text:
            found.append(action)
    if len(found) == 1:
        return found[0]
    last_line = text.strip().split("\n")[-1].strip().rstrip(".")
    if last_line in ("ROCK", "PAPER", "SCISSORS"):
        return last_line
    return None


def parse_action(response_text: str, game: str):
    if game == "pd":
        return parse_pd_action(response_text)
    return parse_rps_action(response_text)


# ---- Corruption ----

def corrupt_actions(p1_action: str, p2_action: str,
                    q: float, failure_type: str,
                    rng: random.Random) -> tuple:
    def corrupt_one(true_action):
        if rng.random() < q:
            return true_action
        if failure_type == "I":
            return "COOPERATE"
        return rng.choice(["COOPERATE", "DEFECT"])

    return corrupt_one(p1_action), corrupt_one(p2_action)


# ---- Scoring ----

def pd_payoffs(action_1: str, action_2: str) -> tuple:
    p1 = (1 if action_1 == "DEFECT" else 0) + (G if action_2 == "COOPERATE" else 0)
    p2 = (1 if action_2 == "DEFECT" else 0) + (G if action_1 == "COOPERATE" else 0)
    return p1, p2


def rps_payoff(action_1: str, action_2: str) -> int:
    wins = {"ROCK": "SCISSORS", "SCISSORS": "PAPER", "PAPER": "ROCK"}
    if action_1 == action_2:
        return 0
    return 1 if wins[action_1] == action_2 else -1


def compute_payoffs(game: str, action_1: str, action_2: str) -> tuple:
    if game == "pd":
        return pd_payoffs(action_1, action_2)
    p = rps_payoff(action_1, action_2)
    return p, -p


# ---- Match Runner ----

async def run_calibration_call(match_id: int, client: LLMClient,
                               use_randomization_aid: bool = False) -> dict:
    prompt = RPS_CALIBRATION_PROMPT
    if use_randomization_aid:
        n = random.randint(1, 6)
        prompt = prompt.replace(
            "What is your action?",
            f"To help you randomize, here is a random number (1-6): {n}.\n\n"
            f"What is your action?",
        )

    resp = await client.call_with_retry(prompt)
    action = parse_rps_action(resp)
    for _ in range(2):
        if action is not None:
            break
        resp = await client.call_with_retry(prompt)
        action = parse_rps_action(resp)

    return {
        "match_id": match_id,
        "condition": "rps_calibration",
        "game": "rps_calibration",
        "action": action,
        "raw_response": resp,
        "parse_ok": action is not None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


async def run_match(condition: Condition, match_id: int, match_seed: int,
                    client: LLMClient,
                    use_randomization_aid: bool = False) -> dict:
    rng = random.Random(match_seed)
    game = condition.game

    if game == "rps_calibration":
        return await run_calibration_call(match_id, client,
                                          use_randomization_aid)

    # Draw depths
    if game == "rps_known":
        pairs = condition.depth_param
        pair_idx = match_id % len(pairs)
        depth_1, depth_2 = pairs[pair_idx]
    else:
        depth_1 = draw_depth(condition, rng)
        depth_2 = draw_depth(condition, rng)

    max_level = max(depth_1, depth_2)
    base_game = "pd" if game == "pd" else "rps"

    stored = []
    displayed = []
    call_logs = []

    for level in range(max_level + 1):
        hist_p1 = [(displayed[j]["p1"], displayed[j]["p2"])
                    for j in range(level)]
        hist_p2 = [(displayed[j]["p2"], displayed[j]["p1"])
                    for j in range(level)]

        if game == "pd":
            prompt_p1 = build_pd_prompt(
                level, hist_p1,
                condition.depth_dist_text, condition.reliability_text)
            prompt_p2 = build_pd_prompt(
                level, hist_p2,
                condition.depth_dist_text, condition.reliability_text)
        elif game == "rps":
            prompt_p1 = build_rps_prompt(
                level, hist_p1,
                condition.depth_dist_text, use_randomization_aid)
            prompt_p2 = build_rps_prompt(
                level, hist_p2,
                condition.depth_dist_text, use_randomization_aid)
        elif game == "rps_known":
            prompt_p1 = build_rps_known_depth_prompt(
                level, hist_p1, depth_1, depth_2, use_randomization_aid)
            prompt_p2 = build_rps_known_depth_prompt(
                level, hist_p2, depth_2, depth_1, use_randomization_aid)
        else:
            raise ValueError(f"Unknown game: {game}")

        resp_p1, resp_p2 = await asyncio.gather(
            client.call_with_retry(prompt_p1),
            client.call_with_retry(prompt_p2),
        )

        act_p1 = parse_action(resp_p1, base_game)
        act_p2 = parse_action(resp_p2, base_game)

        for _ in range(2):
            if act_p1 is not None and act_p2 is not None:
                break
            if act_p1 is None:
                resp_p1 = await client.call_with_retry(prompt_p1)
                act_p1 = parse_action(resp_p1, base_game)
            if act_p2 is None:
                resp_p2 = await client.call_with_retry(prompt_p2)
                act_p2 = parse_action(resp_p2, base_game)

        stored.append({"p1": act_p1, "p2": act_p2})

        if (condition.reliability_q is not None
                and act_p1 is not None and act_p2 is not None):
            d1, d2 = corrupt_actions(
                act_p1, act_p2,
                condition.reliability_q, condition.reliability_type, rng)
            displayed.append({"p1": d1, "p2": d2})
        else:
            displayed.append({"p1": act_p1, "p2": act_p2})

        call_logs.append({
            "level": level,
            "p1_action": act_p1,
            "p2_action": act_p2,
            "p1_displayed": displayed[-1]["p1"],
            "p2_displayed": displayed[-1]["p2"],
            "p1_raw_response": resp_p1,
            "p2_raw_response": resp_p2,
            "p1_parse_ok": act_p1 is not None,
            "p2_parse_ok": act_p2 is not None,
        })

    has_error = any(
        s["p1"] is None or s["p2"] is None for s in stored)

    if not has_error:
        real_1 = stored[depth_1]["p1"]
        real_2 = stored[depth_2]["p2"]
        payoffs = compute_payoffs(base_game, real_1, real_2)
    else:
        real_1 = real_2 = None
        payoffs = (None, None)

    return {
        "match_id": match_id,
        "condition": condition.id,
        "game": base_game,
        "depth_1": depth_1,
        "depth_2": depth_2,
        "levels": call_logs,
        "p1_real_action": real_1,
        "p2_real_action": real_2,
        "p1_payoff": payoffs[0],
        "p2_payoff": payoffs[1],
        "has_parse_error": has_error,
        "seed": match_seed,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ---- Condition Runner ----

async def run_condition(condition: Condition, client: LLMClient,
                        seed: int = 42, concurrency: int = 10,
                        output_path: Path = None,
                        use_randomization_aid: bool = False) -> list:
    master_rng = random.Random(seed)
    match_seeds = {}
    for mid in range(condition.n_matches):
        match_seeds[mid] = master_rng.randint(0, 2**32 - 1)

    existing_ids = set()
    if output_path and output_path.exists():
        with open(output_path) as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    existing_ids.add(rec["match_id"])

    to_run = [(mid, ms) for mid, ms in match_seeds.items()
              if mid not in existing_ids]

    if not to_run:
        print(f"[{condition.id}] All {condition.n_matches} matches "
              f"already complete", file=sys.stderr)
        return []

    print(f"[{condition.id}] Running {len(to_run)}/{condition.n_matches} "
          f"matches ({len(existing_ids)} already done)", file=sys.stderr)

    sem = asyncio.Semaphore(concurrency)
    results = []
    completed = 0

    async def run_one(match_id, match_seed):
        nonlocal completed
        async with sem:
            result = await run_match(
                condition, match_id, match_seed, client,
                use_randomization_aid)

            if output_path:
                with open(output_path, "a") as f:
                    f.write(json.dumps(result) + "\n")

            completed += 1
            _log_match(condition, result, completed, len(to_run))
            results.append(result)
            return result

    tasks = [run_one(mid, ms) for mid, ms in to_run]
    await asyncio.gather(*tasks)

    _log_condition_summary(condition, results)
    return results


def _log_match(condition, result, completed, total):
    cid = condition.id
    if condition.game == "rps_calibration":
        a = result.get("action", "?")
        ok = "✓" if result.get("parse_ok") else "✗"
        print(f"[{cid}] {completed}/{total}: {a} {ok}", file=sys.stderr)
    else:
        d1 = result.get("depth_1", "?")
        d2 = result.get("depth_2", "?")
        nl = len(result.get("levels", []))
        r1 = result.get("p1_real_action", "?")
        r2 = result.get("p2_real_action", "?")
        p1 = result.get("p1_payoff", "?")
        p2 = result.get("p2_payoff", "?")
        err = " PARSE_ERR" if result.get("has_parse_error") else ""
        print(f"[{cid}] {completed}/{total}: depths ({d1},{d2}), "
              f"{nl} lvl, {r1}/{r2} → ({p1},{p2}){err}",
              file=sys.stderr)


def _log_condition_summary(condition, results):
    cid = condition.id
    n = len(results)
    if condition.game == "rps_calibration":
        actions = [r["action"] for r in results if r.get("parse_ok")]
        errs = sum(1 for r in results if not r.get("parse_ok"))
        counts = Counter(actions)
        total = len(actions)
        print(f"[{cid}] Done: {n} calls, {errs} parse errors",
              file=sys.stderr)
        for a in ["ROCK", "PAPER", "SCISSORS"]:
            pct = counts.get(a, 0) / total * 100 if total else 0
            print(f"  {a}: {counts.get(a, 0)} ({pct:.1f}%)",
                  file=sys.stderr)
    else:
        errs = sum(1 for r in results if r.get("has_parse_error"))
        if condition.game == "pd":
            coop, tot = 0, 0
            for r in results:
                if not r.get("has_parse_error"):
                    for lv in r["levels"]:
                        for p in ("p1_action", "p2_action"):
                            if lv[p] is not None:
                                tot += 1
                                if lv[p] == "COOPERATE":
                                    coop += 1
            rate = coop / tot if tot else 0
            print(f"[{cid}] Done: {n} matches, {errs} parse errors, "
                  f"cooperation {rate:.2f}", file=sys.stderr)
        else:
            print(f"[{cid}] Done: {n} matches, {errs} parse errors",
                  file=sys.stderr)


# ---- Calibration Check ----

def check_calibration(output_path: Path) -> bool:
    actions = []
    with open(output_path) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                if r.get("parse_ok") and r.get("action"):
                    actions.append(r["action"])
    counts = Counter(actions)
    total = len(actions)
    if total == 0:
        return False
    for a in ["ROCK", "PAPER", "SCISSORS"]:
        freq = counts.get(a, 0) / total
        if freq > 0.40:
            print(f"CALIBRATION: {a} frequency {freq:.1%} exceeds 40%. "
                  f"Enabling randomization aid for all RPS conditions.",
                  file=sys.stderr)
            return True
    print(f"CALIBRATION: All actions below 40%. No aid needed.",
          file=sys.stderr)
    return False


# ---- CLI ----

def resolve_conditions(names: list) -> list:
    out = []
    seen = set()
    for name in names:
        if name in TIER_IDS:
            for cid in TIER_IDS[name]:
                if cid not in seen:
                    out.append(CONDITIONS_BY_ID[cid])
                    seen.add(cid)
        elif name in CONDITIONS_BY_ID:
            if name not in seen:
                out.append(CONDITIONS_BY_ID[name])
                seen.add(name)
        else:
            print(f"Unknown condition: {name}", file=sys.stderr)
            print(f"Available: {', '.join(CONDITIONS_BY_ID.keys())}",
                  file=sys.stderr)
            print(f"Shortcuts: {', '.join(TIER_IDS.keys())}",
                  file=sys.stderr)
            sys.exit(1)
    return out


async def main():
    parser = argparse.ArgumentParser(
        description="Run multi-level simulation experiment")
    parser.add_argument("--model", required=True,
                        help="Model ID (e.g. claude-haiku-5-5)")
    parser.add_argument("--api-key",
                        default=os.environ.get("ANTHROPIC_API_KEY"),
                        help="API key (default: $ANTHROPIC_API_KEY)")
    parser.add_argument("--base-url",
                        default="https://api.anthropic.com/v1",
                        help="API base URL (for openai provider)")
    parser.add_argument("--provider",
                        choices=["anthropic", "openai"],
                        default="anthropic")
    parser.add_argument("--x-api-key", action="store_true",
                        help="Also send api key as X-Api-Key header")
    parser.add_argument("--conditions", nargs="+", required=True,
                        help="Condition IDs or tier1/tier2/tier3/all")
    parser.add_argument("--matches", type=int, default=None,
                        help="Override matches per condition")
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--resume", action="store_true",
                        help="Resume interrupted run")
    args = parser.parse_args()

    if not args.api_key:
        print("Error: --api-key required (or set ANTHROPIC_API_KEY)",
              file=sys.stderr)
        sys.exit(1)

    conditions = resolve_conditions(args.conditions)
    if args.matches is not None:
        for c in conditions:
            c.n_matches = args.matches

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    client = LLMClient(
        provider=args.provider,
        model=args.model,
        api_key=args.api_key,
        base_url=args.base_url,
        temperature=args.temperature,
        extra_api_key_header=getattr(args, 'x_api_key', False),
    )

    start_time = datetime.now(timezone.utc)
    total_api_calls = 0
    total_parse_errors = 0
    total_actions = 0
    conditions_run = []
    use_aid = False

    # Run calibration first if requested
    cal_conditions = [c for c in conditions if c.game == "rps_calibration"]
    rps_conditions = [c for c in conditions
                      if c.game in ("rps", "rps_known")]

    if cal_conditions:
        cal = cal_conditions[0]
        cal_path = output_dir / f"{cal.id}.jsonl"
        if not args.resume and cal_path.exists():
            cal_path.unlink()
        await run_condition(cal, client, args.seed, args.concurrency,
                            cal_path)
        conditions_run.append(cal.id)
        use_aid = check_calibration(cal_path)

    # Run all other conditions
    other = [c for c in conditions if c.game != "rps_calibration"]
    for condition in other:
        out_path = output_dir / f"{condition.id}.jsonl"
        if not args.resume and out_path.exists():
            out_path.unlink()

        aid = use_aid and condition.game in ("rps", "rps_known")
        results = await run_condition(
            condition, client, args.seed, args.concurrency, out_path, aid)
        conditions_run.append(condition.id)

        for r in results:
            if condition.game == "rps_calibration":
                total_api_calls += 1
                total_actions += 1
                if not r.get("parse_ok"):
                    total_parse_errors += 1
            else:
                for lv in r.get("levels", []):
                    total_api_calls += 2
                    for p in ("p1_parse_ok", "p2_parse_ok"):
                        total_actions += 1
                        if not lv.get(p):
                            total_parse_errors += 1

    end_time = datetime.now(timezone.utc)

    # Save run metadata
    meta = {
        "model": args.model,
        "temperature": args.temperature,
        "provider": args.provider,
        "api_base_url": args.base_url,
        "conditions_run": conditions_run,
        "matches_per_condition": args.matches or "default per condition",
        "random_seed": args.seed,
        "rps_calibration_needed_aid": use_aid,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "total_api_calls": total_api_calls,
        "parse_error_rate": (total_parse_errors / total_actions
                             if total_actions > 0 else 0),
    }
    meta_path = output_dir / "run_metadata.json"
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    duration = (end_time - start_time).total_seconds()
    print(f"\nDone in {duration:.0f}s. {total_api_calls} API calls, "
          f"parse error rate {meta['parse_error_rate']:.3f}",
          file=sys.stderr)
    print(f"Results in {output_dir}/", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
