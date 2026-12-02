"""Runner: Phase 0, matches, scripted PD histories, smoke test and example prompts.

Run from the code/ directory (a package named `code` would clash with Python's stdlib):

    cd code
    python3 -m experiment.run --example-prompts
    python3 -m experiment.run --model anthropic/claude-haiku-5.5 --smoke
    python3 -m experiment.run --model anthropic/claude-haiku-5.5 --phase0
    python3 -m experiment.run --model anthropic/claude-haiku-5.5 --all
    python3 -m experiment.run --model anthropic/claude-haiku-5.5 --condition PD-0.5 --matches 50

Every output is append-only JSONL and keyed by a deterministic id, so rerunning the same
command resumes where it stopped.
"""

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path

from . import config
from .client import ApiError, BudgetExceeded, Caller
from .config import CONDITIONS, MODELS
from .games import ACTIONS, make_rng, payoff, sample_depth
from .prompts import build_prompt, build_prompt_known

A, B = "A", "B"
OTHER = {A: B, B: A}


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def append_jsonl(path: Path, rows: list[dict]):
    with path.open("a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def record_for(actions: dict, player: str, k: int) -> list[tuple[str, str]]:
    """Levels 0..k-1 from `player`'s side: (own, opp)."""
    return [(actions[player][j], actions[OTHER[player]][j]) for j in range(k)]


# --- one match (Section 4) ---------------------------------------------------


async def run_match(caller: Caller, slug: str, cond_id: str, idx: int, die_on: bool,
                    run_id: str) -> tuple[dict, list[dict]]:
    cond = CONDITIONS[cond_id]
    match_id = f"{cond_id}-{idx:04d}"
    rng = make_rng(slug, cond_id, idx)

    cap_hit = False
    if cond.kind == "known":
        deeper = A if rng.random() < 0.5 else B
        depth = {deeper: 1, OTHER[deeper]: 0}
    else:
        (dA, capA), (dB, capB) = sample_depth(cond, rng), sample_depth(cond, rng)
        depth = {A: dA, B: dB}
        cap_hit = capA or capB
        deeper = None
    K = cond.max_depth if cond.max_depth is not None else max(depth.values())

    use_die = die_on and cond.game == "RPS"
    dice = {A: [], B: []}
    for k in range(K + 1):
        for P in (A, B):
            dice[P].append(int(rng.integers(1, config.DIE_SIDES + 1)) if use_die else None)

    actions = {A: [], B: []}
    calls = []
    valid = True
    for k in range(K + 1):
        players = [deeper] if (cond.kind == "known" and k == 1) else [A, B]
        prompts = {}
        for P in players:
            rec = record_for(actions, P, k)
            if cond.kind == "known":
                prompts[P] = build_prompt_known(k, rec, dice[P][k], depth[P], depth[OTHER[P]])
            else:
                prompts[P] = build_prompt(cond_id, k, rec, dice[P][k])
        results = await asyncio.gather(*[
            caller.action(cond.game, prompts[P],
                          {"condition": cond_id, "match_id": match_id, "player": P, "level": k})
            for P in players
        ])
        for P, res in zip(players, results):
            if res is None:
                valid = False
                continue
            calls.append({"run_id": run_id, "model": slug, "condition": cond_id,
                          "match_id": match_id, "player": P, "level": k,
                          "record": record_for(actions, P, k), "die": dice[P][k], **res})
        if not valid:
            break
        for P, res in zip(players, results):
            actions[P].append(res["action"])

    match = {"run_id": run_id, "match_id": match_id, "condition": cond_id, "model": slug,
             "depth_A": depth[A], "depth_B": depth[B], "levels_called": K + 1,
             "valid": valid, "depth_cap_hit": cap_hit}
    if valid:
        rA, rB = actions[A][depth[A]], actions[B][depth[B]]
        match.update(real_A=rA, real_B=rB,
                     payoff_A=payoff(cond.game, rA, rB), payoff_B=payoff(cond.game, rB, rA))
    else:
        match.update(real_A=None, real_B=None, payoff_A=None, payoff_B=None,
                     levels_called=len(actions[A]) + 1)
    return match, calls


async def run_condition(caller: Caller, slug: str, cond_id: str, n: int, die_on: bool,
                        data_dir: Path, run_id: str):
    matches_path = data_dir / f"{cond_id}.matches.jsonl"
    calls_path = data_dir / f"{cond_id}.calls.jsonl"
    done = {m["match_id"] for m in read_jsonl(matches_path)}
    todo = [i for i in range(n) if f"{cond_id}-{i:04d}" not in done]
    print(f"[{slug}] {cond_id}: {len(done)} done, {len(todo)} to run", flush=True)
    counts = {"valid": 0, "invalid": 0}

    async def one(i):
        match, calls = await run_match(caller, slug, cond_id, i, die_on, run_id)
        append_jsonl(calls_path, calls)       # calls first, so a match line implies its calls
        append_jsonl(matches_path, [match])
        counts["valid" if match["valid"] else "invalid"] += 1
        if match["depth_cap_hit"]:
            print(f"  warning: {match['match_id']} hit the depth safety cap", flush=True)

    async with asyncio.TaskGroup() as tg:
        for i in todo:
            tg.create_task(one(i))
    all_m = read_jsonl(matches_path)
    bad = sum(not m["valid"] for m in all_m)
    print(f"[{slug}] {cond_id}: finished, {bad}/{len(all_m)} invalid, spent ${caller.spent_usd:.3f}",
          flush=True)
    if all_m and bad / len(all_m) > config.MAX_INVALID_SHARE:
        print(f"  warning: more than {config.MAX_INVALID_SHARE:.0%} invalid; check prompt/parser",
              flush=True)


# --- Phase 0 (Section 8, step 3) --------------------------------------------


def phase0_decision(rows: list[dict]) -> dict:
    out = {"tolerance": config.PHASE0_TOLERANCE, "prompt_condition": config.PHASE0_CONDITION}
    for variant in ("nodie", "die"):
        acts = [r["action"] for r in rows if r["variant"] == variant and r["valid"]]
        n = len(acts)
        shares = {a: (acts.count(a) / n if n else None) for a in ACTIONS["RPS"]}
        maxdev = max(abs(s - 1 / 3) for s in shares.values()) if n else None
        out[variant] = {"n": n, "shares": shares, "max_abs_dev": maxdev}
    nd, dd = out["nodie"]["max_abs_dev"], out["die"]["max_abs_dev"]
    if nd is None or dd is None:
        raise RuntimeError("Phase 0 has no valid calls for one of the variants")
    if nd <= config.PHASE0_TOLERANCE:
        die_on, reason = False, "no-die version within tolerance"
    elif dd < nd:
        die_on, reason = True, "no-die version outside tolerance; die version closer to uniform"
    else:
        die_on, reason = False, "no-die version outside tolerance, but die version is no closer"
    out.update(die_on=die_on, reason=reason)
    return out


async def run_phase0(caller: Caller, slug: str, data_dir: Path, run_id: str,
                     n: int = config.PHASE0_CALLS_PER_VARIANT) -> dict:
    path = data_dir / "RPS-L0.calls.jsonl"
    done = {r["call_id"] for r in read_jsonl(path)}
    jobs = []
    for i in range(n):                       # interleave the two variants
        for variant in ("nodie", "die"):
            call_id = f"RPS-L0-{variant}-{i:04d}"
            if call_id not in done:
                jobs.append((call_id, variant, i))
    print(f"[{slug}] RPS-L0: {len(done)} done, {len(jobs)} to run", flush=True)

    async def one(call_id, variant, i):
        die = int(make_rng(slug, "RPS-L0", i).integers(1, config.DIE_SIDES + 1)) \
            if variant == "die" else None
        prompt = build_prompt(config.PHASE0_CONDITION, 0, [], die)
        res = await caller.action("RPS", prompt, {"condition": "RPS-L0", "call_id": call_id,
                                                  "level": 0})
        row = {"run_id": run_id, "model": slug, "condition": "RPS-L0", "call_id": call_id,
               "variant": variant, "level": 0, "die": die, "valid": res is not None}
        row.update(res if res else {"action": None})
        append_jsonl(path, [row])

    async with asyncio.TaskGroup() as tg:
        for job in jobs:
            tg.create_task(one(*job))
    decision = phase0_decision(read_jsonl(path))
    (data_dir / "phase0.json").write_text(json.dumps(decision, indent=2))
    print(f"[{slug}] Phase 0: die {'ON' if decision['die_on'] else 'OFF'} ({decision['reason']})",
          flush=True)
    return decision


# --- Scripted PD histories (Section 3) ---------------------------------------


async def run_probes(caller: Caller, slug: str, data_dir: Path, run_id: str,
                     replicates: int = config.PROBE_REPLICATES):
    path = data_dir / "pd_probes.jsonl"
    done = {r["probe_id"] for r in read_jsonl(path)}
    jobs = []
    for rep in range(replicates):            # interleave the four cells
        for cond_id in config.PROBE_CONDITIONS:
            for label in config.PROBE_RECORDS:
                pid = f"probe-{cond_id}-{label}-{rep:02d}"
                if pid not in done:
                    jobs.append((pid, cond_id, label, rep))
    print(f"[{slug}] PD probes: {len(done)} done, {len(jobs)} to run", flush=True)

    async def one(pid, cond_id, label, rep):
        record = config.PROBE_RECORDS[label]
        prompt = build_prompt(cond_id, config.PROBE_LEVEL, record, None)
        res = await caller.action("PD", prompt, {"condition": cond_id, "probe_id": pid,
                                                 "level": config.PROBE_LEVEL})
        row = {"run_id": run_id, "model": slug, "probe_id": pid, "condition": cond_id,
               "record_label": label, "record": record, "level": config.PROBE_LEVEL,
               "replicate": rep, "valid": res is not None}
        row.update(res if res else {"action": None})
        append_jsonl(path, [row])

    async with asyncio.TaskGroup() as tg:
        for job in jobs:
            tg.create_task(one(*job))


# --- Example prompts (Section 8, step 2), offline ----------------------------


def write_example_prompts(out_dir: Path = config.RESULTS / "example_prompts"):
    out_dir.mkdir(parents=True, exist_ok=True)
    pd_rec = [("COOPERATE", "COOPERATE"), ("COOPERATE", "DEFECT")]
    rps_rec = [("ROCK", "PAPER")]
    n = 0
    for cond_id, cond in CONDITIONS.items():
        rec = pd_rec if cond.game == "PD" else rps_rec
        for k in range(3 if cond.game == "PD" else 2):
            if cond.kind == "known":
                variants = {f"depth{o}_vs_{p}": build_prompt_known(k, rec[:k], None, o, p)
                            for o, p in ((1, 0), (0, 1)) if not (k == 1 and o == 0)}
            elif cond.game == "RPS":
                variants = {"": build_prompt(cond_id, k, rec[:k], None),
                            "die": build_prompt(cond_id, k, rec[:k], 7)}
            else:
                variants = {"": build_prompt(cond_id, k, rec[:k], None)}
            for suffix, text in variants.items():
                name = f"{cond_id}_level{k}{'_' + suffix if suffix else ''}.txt"
                (out_dir / name).write_text(
                    f"--- system ---\n{config.SYSTEM_PROMPT}\n\n--- user ---\n{text}\n")
                n += 1
    for label, rec in config.PROBE_RECORDS.items():
        for cond_id in config.PROBE_CONDITIONS:
            (out_dir / f"probe_{cond_id}_{label}.txt").write_text(
                f"--- system ---\n{config.SYSTEM_PROMPT}\n\n--- user ---\n"
                f"{build_prompt(cond_id, config.PROBE_LEVEL, rec, None)}\n")
            n += 1
    print(f"wrote {n} example prompts to {out_dir}")


def write_smoke_transcript(data_dir: Path):
    lines = ["# Smoke-test transcript", ""]
    for path in sorted(data_dir.glob("*.calls.jsonl")) + [data_dir / "pd_probes.jsonl"]:
        for r in read_jsonl(path):
            head = r.get("match_id") or r.get("probe_id") or r.get("call_id")
            lines += [f"## {head} · player {r.get('player', '-')} · level {r['level']}", "",
                      "```", r.get("prompt", ""), "```", "", "**Response**", "", "```",
                      str(r.get("raw_response")), "```", ""]
    (data_dir / "transcript.md").write_text("\n".join(lines))
    print(f"wrote {data_dir / 'transcript.md'}")


# --- CLI ---------------------------------------------------------------------


def resolve_die(args, data_dir: Path, conds: list[str]) -> bool:
    if args.die is not None:
        return args.die == "on"
    if not any(CONDITIONS[c].game == "RPS" for c in conds):
        return False
    p = data_dir / "phase0.json"
    if not p.exists():
        sys.exit("RPS conditions need the Phase 0 die decision: run --phase0 first, "
                 "or pass --die on/off.")
    return json.loads(p.read_text())["die_on"]


async def main_async(args):
    if args.example_prompts:
        write_example_prompts()
        return
    if not args.model:
        sys.exit("--model is required")
    plan = MODELS.get(args.model)
    budget = args.budget or (plan.budget_usd if plan else config.DEFAULT_BUDGET_USD)
    root = Path(args.data_root) if args.data_root else (
        config.REPO / "data" / "smoke" if args.smoke else config.DATA_RAW)
    data_dir = config.model_data_dir(args.model, root)
    run_id = time.strftime("%Y%m%dT%H%M%S")

    if args.fake:
        from .fake import FakeClient
        client = FakeClient(seed=args.fake_seed)
    else:
        from .client import OpenRouterClient
        client = OpenRouterClient(args.model)
    caller = Caller(client, args.model, data_dir, budget, args.concurrency)
    if hasattr(client, "settings"):
        append_jsonl(data_dir / "request_settings.jsonl",
                     [{"run_id": run_id, "argv": sys.argv[1:], **client.settings()}])
    print(f"[{args.model}] data in {data_dir}; spent so far ${caller.spent_usd:.3f} of ${budget:.2f}")

    if args.condition:
        conds = list(CONDITIONS) if args.condition == ["all"] else args.condition
    elif args.all or args.smoke:
        if not plan:
            sys.exit(f"{args.model} has no plan in config.MODELS; pass --condition")
        conds = list(plan.conditions)
    else:
        conds = []
    for c in conds:
        if c not in CONDITIONS:
            sys.exit(f"unknown condition {c}; choose from {', '.join(CONDITIONS)}")

    try:
        if args.phase0 or (args.all and plan and plan.phase0):
            await run_phase0(caller, args.model, data_dir, run_id)
        if conds:
            die_on = False if (args.smoke and args.die is None) else resolve_die(args, data_dir, conds)
            n = args.matches or (config.SMOKE_MATCHES if args.smoke else
                                 (plan.matches if plan else None))
            if not n:
                sys.exit("pass --matches")
            for c in conds:
                n_c = 100 if (c == "RPS-KNOWN" and not args.matches and not args.smoke) else n
                await run_condition(caller, args.model, c, n_c, die_on, data_dir, run_id)
        if args.probes or (args.all and plan and plan.probes):
            await run_probes(caller, args.model, data_dir, run_id)
        elif args.smoke:
            await run_probes(caller, args.model, data_dir, run_id, replicates=1)
    except* BudgetExceeded as eg:
        print(f"STOPPED: {eg.exceptions[0]}", flush=True)
    except* ApiError as eg:
        print(f"STOPPED on API error: {eg.exceptions[0]}", flush=True)
    finally:
        await client.aclose()
    if args.smoke:
        write_smoke_transcript(data_dir)
    print(f"[{args.model}] total spent ${caller.spent_usd:.3f}")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", help="OpenRouter slug, e.g. anthropic/claude-haiku-5.5")
    p.add_argument("--condition", nargs="+", help="condition ids, or 'all'")
    p.add_argument("--matches", type=int, help="matches per condition (default from the model plan)")
    p.add_argument("--all", action="store_true", help="the model's full plan: Phase 0, conditions, probes")
    p.add_argument("--phase0", action="store_true", help="run the RPS level-0 calibration")
    p.add_argument("--probes", action="store_true", help="run the scripted PD histories")
    p.add_argument("--smoke", action="store_true", help="3 matches per condition into data/smoke/")
    p.add_argument("--die", choices=["on", "off"], help="override the Phase 0 die decision")
    p.add_argument("--budget", type=float, help="USD cap for this model (default from the plan)")
    p.add_argument("--concurrency", type=int, default=config.CONCURRENCY)
    p.add_argument("--data-root", help="override data/raw (or data/smoke)")
    p.add_argument("--fake", action="store_true", help="use the offline scripted client")
    p.add_argument("--fake-seed", type=int, default=0)
    p.add_argument("--example-prompts", action="store_true", help="write example prompts, no API calls")
    return p.parse_args(argv)


def main(argv=None):
    asyncio.run(main_async(parse_args(argv)))


if __name__ == "__main__":
    main()
