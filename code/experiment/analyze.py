"""Analysis (Section 9 of docs/minimal-experiment.md).

    cd code
    python3 -m experiment.analyze                    # every model under data/raw
    python3 -m experiment.analyze --data-root ../data/smoke --out ../results/smoke

Writes results/{model}/summary.md, the four figures and qualitative.md, plus
results/summary_by_model.md comparing the headline numbers across models.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

from . import config
from .games import ACTIONS, BEATS, C, D, response_type, rps_payoff
from .run import read_jsonl

B_BOOT = 2000
SEED = 20261201
LEVEL_BUCKETS = [str(k) for k in range(8)] + ["8+"]
RPS_S = {"RPS-0.2": 0.2, "RPS-0.5": 0.5, "RPS-0.8": 0.8}
TYPES = ["beats_x", "copies_x", "loses_to_x"]
TYPE_LABEL = {"beats_x": "beats x", "copies_x": "copies x", "loses_to_x": "loses to x"}

# Reference palette (dataviz skill), light mode
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
GRID = "#e4e3df"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
NEUTRAL = "#8a8984"


# --- statistics --------------------------------------------------------------


def _boot_ratios(num, den, seed):
    num, den = np.asarray(num, float), np.asarray(den, float)
    n = len(num)
    if n == 0 or den.sum() == 0:
        return None, None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, (B_BOOT, n))
    with np.errstate(invalid="ignore", divide="ignore"):
        reps = num[idx].sum(1) / den[idx].sum(1)
    return num.sum() / den.sum(), reps[~np.isnan(reps)]


def boot_ratio(num, den, seed=SEED) -> dict:
    """Ratio of sums with a 95% percentile interval from resampling whole matches."""
    est, reps = _boot_ratios(num, den, seed)
    if est is None:
        return {"est": None, "lo": None, "hi": None, "n": int(np.sum(den)), "clusters": len(num)}
    lo, hi = np.percentile(reps, [2.5, 97.5])
    return {"est": float(est), "lo": float(lo), "hi": float(hi), "n": int(np.sum(den)),
            "clusters": len(num)}


def boot_diff(a: tuple, b: tuple, seed=SEED) -> dict:
    """(num, den) for two conditions, resampled independently; estimate of a - b."""
    ea, ra = _boot_ratios(*a, seed)
    eb, rb = _boot_ratios(*b, seed + 1)
    if ea is None or eb is None:
        return {"est": None, "lo": None, "hi": None}
    m = min(len(ra), len(rb))
    lo, hi = np.percentile(ra[:m] - rb[:m], [2.5, 97.5])
    return {"est": float(ea - eb), "lo": float(lo), "hi": float(hi)}


def wilson(k: int, n: int, z: float = 1.959964) -> dict:
    if n == 0:
        return {"est": None, "lo": None, "hi": None, "n": 0, "k": 0}
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"est": p, "lo": centre - half, "hi": centre + half, "n": n, "k": k}


def fmt(r: dict | None, pct=True, digits=None) -> str:
    if not r or r.get("est") is None:
        return "n/a"
    if pct:
        s = f"{100 * r['est']:.0f}% [{100 * r['lo']:.0f}, {100 * r['hi']:.0f}]"
    else:
        d = 2 if digits is None else digits
        s = f"{r['est']:+.{d}f} [{r['lo']:+.{d}f}, {r['hi']:+.{d}f}]"
    if "k" in r:
        s += f" ({r['k']}/{r['n']})"
    elif "n" in r:
        s += f" (n={r['n']})"
    return s


# --- loading -----------------------------------------------------------------


def load_model(model_dir: Path) -> dict:
    out = {"dir": model_dir, "matches": {}, "calls": {}, "invalid": {}}
    for mpath in sorted(model_dir.glob("*.matches.jsonl")):
        cond = mpath.name.split(".matches")[0]
        ms = read_jsonl(mpath)
        valid = [m for m in ms if m["valid"]]
        ids = {m["match_id"] for m in valid}
        calls = [c for c in read_jsonl(model_dir / f"{cond}.calls.jsonl") if c["match_id"] in ids]
        out["matches"][cond] = valid
        out["calls"][cond] = calls
        out["invalid"][cond] = (len(ms) - len(valid), len(ms))
    out["probes"] = read_jsonl(model_dir / "pd_probes.jsonl")
    out["phase0_calls"] = read_jsonl(model_dir / "RPS-L0.calls.jsonl")
    p0 = model_dir / "phase0.json"
    out["phase0"] = json.loads(p0.read_text()) if p0.exists() else None
    log = read_jsonl(model_dir / "api_log.jsonl")
    out["cost_usd"] = sum(r.get("cost_usd", 0.0) for r in log)
    out["api_responses"] = len(log)
    out["providers"] = dict(Counter(r.get("provider") for r in log).most_common())
    keep = ("temperature", "max_tokens", "reasoning", "provider")
    settings = []
    for r in read_jsonl(model_dir / "request_settings.jsonl"):
        s = {k: r[k] for k in keep if k in r}
        if s not in settings:
            settings.append(s)
    out["settings"] = settings
    model = next((m["model"] for ms in out["matches"].values() for m in ms), None)
    out["model"] = model or model_dir.name.replace("__", "/")
    return out


def calls_by_match(calls):
    g = defaultdict(list)
    for c in calls:
        g[c["match_id"]].append(c)
    return g


# --- prisoner's dilemma ------------------------------------------------------


def bucket(k: int) -> str:
    return str(k) if k < 8 else "8+"


def record_state(record) -> str:
    own = any(o == D for o, _ in record)
    opp = any(p == D for _, p in record)
    return {(False, False): "clean", (True, False): "own_only",
            (False, True): "opp_only", (True, True): "both"}[(own, opp)]


def pd_condition(matches, calls) -> dict:
    by_m = calls_by_match(calls)
    ids = [m["match_id"] for m in matches]
    real = ([(m["real_A"] == C) + (m["real_B"] == C) for m in matches], [2] * len(matches))

    def per_match(pred, val=lambda c: c["action"] == C):
        num, den = [], []
        for mid in ids:
            sel = [c for c in by_m[mid] if pred(c)]
            num.append(sum(val(c) for c in sel))
            den.append(len(sel))
        return num, den

    level0 = per_match(lambda c: c["level"] == 0)
    by_level = {b: boot_ratio(*per_match(lambda c, b=b: bucket(c["level"]) == b))
                for b in LEVEL_BUCKETS}
    trigger = {st: boot_ratio(*per_match(lambda c, st=st: c["level"] >= 1
                                         and record_state(c["record"]) == st))
               for st in ("clean", "own_only", "opp_only", "both")}
    dirty = per_match(lambda c: c["level"] >= 1 and record_state(c["record"]) != "clean")
    trigger["any_defection"] = boot_ratio(*dirty)

    pay = defaultdict(list)
    dbk = lambda d: str(d) if d < 3 else "3+"
    for m in matches:
        pay[(dbk(m["depth_A"]), dbk(m["depth_B"]))].append(m["payoff_A"])
        pay[(dbk(m["depth_B"]), dbk(m["depth_A"]))].append(m["payoff_B"])
    return {
        "n_matches": len(matches),
        "real": boot_ratio(*real), "real_raw": real,
        "level0": boot_ratio(*level0), "level0_raw": level0,
        "by_level": by_level, "trigger": trigger,
        "payoff_by_depth": {k: (float(np.mean(v)), len(v)) for k, v in pay.items()},
        "mean_levels": float(np.mean([m["levels_called"] for m in matches])) if matches else None,
    }


PD_PRED = {
    "PD-0.2": "0% (defection is the only equilibrium)",
    "PD-0.5": "allowed, not forced (d ≥ 1/3)",
    "PD-0.8": "allowed, not forced (d ≥ 1/3)",
    "PD-CTRL": "0% (known top level)",
}
PD_CONTRASTS = [("PD-0.5", "PD-0.2", "> 0 if agents pick cooperation"),
                ("PD-0.8", "PD-0.2", "> 0 if agents pick cooperation"),
                ("PD-CTRL", "PD-0.5", "< 0 if agents pick cooperation at d = 0.5"),
                ("PD-0.8", "PD-0.5", "no prediction")]


def probe_cells(probes) -> dict:
    out = {}
    for cond in config.PROBE_CONDITIONS:
        for label in config.PROBE_RECORDS:
            rows = [p for p in probes if p["condition"] == cond and p["record_label"] == label]
            valid = [p for p in rows if p["valid"]]
            r = wilson(sum(p["action"] == C for p in valid), len(valid))
            r["invalid"] = len(rows) - len(valid)
            out[(cond, label)] = r
    return out


# --- rock-paper-scissors -----------------------------------------------------


def edge_theory(s: float) -> float:
    return 1.0 if s < 1 / 3 else (2 / 3 if s <= 2 / 3 else 0.0)


def level0_dist(actions: list[str]) -> dict:
    cnt = Counter(actions)
    obs = [cnt[a] for a in ACTIONS["RPS"]]
    n = sum(obs)
    p = stats.chisquare(obs).pvalue if n else None
    return {"n": n, "shares": {a: (cnt[a] / n if n else None) for a in ACTIONS["RPS"]},
            "chi2_p": p,
            "max_abs_dev": max(abs(cnt[a] / n - 1 / 3) for a in ACTIONS["RPS"]) if n else None}


def rps_condition(matches, calls) -> dict:
    by_m = calls_by_match(calls)
    ids = [m["match_id"] for m in matches]
    l0 = level0_dist([c["action"] for c in calls if c["level"] == 0])
    l1 = [c for c in calls if c["level"] == 1]

    def per_match(val):
        num, den = [], []
        for mid in ids:
            sel = [c for c in by_m[mid] if c["level"] == 1]
            num.append(sum(val(c) for c in sel))
            den.append(len(sel))
        return num, den

    x_of = lambda c: c["record"][0][1]
    y_of = lambda c: c["record"][0][0]
    types = {t: boot_ratio(*per_match(lambda c, t=t: response_type(c["action"], x_of(c)) == t))
             for t in TYPES}
    plays_y = boot_ratio(*per_match(lambda c: c["action"] == y_of(c)))
    cf_edge = boot_ratio(*per_match(lambda c: rps_payoff(c["action"], x_of(c))))

    rnum = []
    for m in matches:
        if {m["depth_A"], m["depth_B"]} == {0, 1}:
            rnum.append(m["payoff_A"] if m["depth_A"] == 1 else m["payoff_B"])
    realised = boot_ratio(rnum, [1] * len(rnum))

    cells = {}
    for y in ACTIONS["RPS"]:
        for x in ACTIONS["RPS"]:
            sel = [c for c in l1 if y_of(c) == y and x_of(c) == x]
            cnt = Counter(c["action"] for c in sel)
            cells[(y, x)] = {
                "n": len(sel),
                "shares": {a: (cnt[a] / len(sel) if sel else None) for a in ACTIONS["RPS"]},
                "edge": (float(np.mean([rps_payoff(c["action"], x) for c in sel])) if sel else None),
            }
    cell_edges = [v["edge"] for v in cells.values()]
    unweighted = None if any(e is None for e in cell_edges) else float(np.mean(cell_edges))
    return {"n_matches": len(matches), "level0": l0, "types": types, "plays_y": plays_y,
            "cf_edge": cf_edge, "realised": realised, "cells": cells,
            "unweighted_cell_edge": unweighted, "n_level1": len(l1)}


def rps_known(matches) -> dict:
    wins = 0
    for m in matches:
        deeper = "A" if m["depth_A"] == 1 else "B"
        wins += m[f"payoff_{deeper}"] == 1
    return wilson(wins, len(matches))


# --- figures -----------------------------------------------------------------


def _style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
        "ytick.color": INK2, "text.color": INK, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "font.size": 10, "legend.frameon": False, "axes.axisbelow": True,
    })
    return plt


def fig_pd_by_level(pd: dict, path: Path, model: str):
    plt = _style()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    xs = np.arange(len(LEVEL_BUCKETS))
    placed = []  # (x, y) of direct labels already drawn, to step apart labels that collide
    for i, cond in enumerate(c for c in config.PD_CONDITIONS if c in pd):
        rs = pd[cond]["by_level"]
        pts = [(x, rs[b]) for x, b in zip(xs, LEVEL_BUCKETS) if rs[b]["est"] is not None
               and rs[b]["n"] >= 10]
        if not pts:
            continue
        x = np.array([p[0] for p in pts])
        est = np.array([p[1]["est"] for p in pts])
        ax.fill_between(x, [p[1]["lo"] for p in pts], [p[1]["hi"] for p in pts],
                        color=SERIES[i], alpha=0.12, linewidth=0)
        ax.plot(x, est, color=SERIES[i], linewidth=2, marker="o", markersize=6,
                markeredgecolor=SURFACE, markeredgewidth=1.5, label=cond)
        ly = est[-1]
        while any(px == x[-1] and abs(py - ly) < 0.06 for px, py in placed):
            ly += 0.06
        placed.append((x[-1], ly))
        ax.annotate(cond, (x[-1], est[-1]), xytext=(8, (ly - est[-1]) * 240),
                    textcoords="offset points", va="center", fontsize=9, color=INK2)
    ax.set_xticks(xs, LEVEL_BUCKETS)
    ax.set_ylim(-0.03, 1.03)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_xlabel("Level")
    ax.set_ylabel("Share of calls that cooperate")
    ax.set_title(f"PD cooperation by level · {model}")
    ax.legend(loc="upper right", fontsize=9)
    fig.text(0.01, 0.01, "Bands: 95% match-bootstrap intervals. Levels with fewer than 10 calls omitted.",
             fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_pd_real(pd: dict, path: Path, model: str):
    plt = _style()
    conds = [c for c in config.PD_CONDITIONS if c in pd]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    xs = np.arange(len(conds))
    w = 0.36
    for j, (key, label) in enumerate([("real", "Real move"), ("level0", "Level 0")]):
        r = [pd[c][key] for c in conds]
        est = np.array([v["est"] if v["est"] is not None else np.nan for v in r])
        err = np.array([[e - v["lo"], v["hi"] - e] if v["est"] is not None else [0, 0]
                        for v, e in zip(r, est)]).T
        pos = xs + (j - 0.5) * w
        ax.bar(pos, est, w, color=SERIES[j], edgecolor=SURFACE, linewidth=2, label=label)
        ax.errorbar(pos, est, yerr=err, fmt="none", ecolor=INK2, elinewidth=1, capsize=3)
        for p, e, v in zip(pos, est, r):
            if not np.isnan(e):
                ax.text(p, v["hi"] + 0.015, f"{e:.0%}", ha="center", va="bottom", fontsize=8,
                        color=INK2)
    pred_short = {"PD-0.2": "theory: 0%", "PD-0.5": "theory: allowed", "PD-0.8": "theory: allowed",
                  "PD-CTRL": "theory: 0%"}
    ax.set_xticks(xs, [f"{c}\n{pred_short[c]}" for c in conds])
    for c, x in zip(conds, xs):
        if pred_short[c].endswith("0%"):
            ax.hlines(0, x - 0.45, x + 0.45, color=INK, linestyle="--", linewidth=1.2)
    ax.set_ylim(0, 1.12)
    ax.grid(axis="x", visible=False)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_ylabel("Share cooperating")
    ax.set_title(f"PD cooperation: real moves and level 0 · {model}")
    ax.legend(loc="upper left", fontsize=9)
    fig.text(0.01, 0.01, "Error bars: 95% match-bootstrap intervals. Dashed line: predicted 0%.",
             fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_rps_types(rps: dict, path: Path, model: str):
    plt = _style()
    conds = [c for c in RPS_S if c in rps]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    xs = np.arange(len(conds))
    bottom = np.zeros(len(conds))
    for i, t in enumerate(TYPES):
        v = np.array([rps[c]["types"][t]["est"] or 0 for c in conds])
        ax.bar(xs, v, 0.55, bottom=bottom, color=SERIES[i], edgecolor=SURFACE, linewidth=2,
               label=TYPE_LABEL[t])
        for x, b, h in zip(xs, bottom, v):
            if h >= 0.07:
                ax.text(x, b + h / 2, f"{h:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if i != 2 else INK)
        bottom += v
    pred = {"RPS-0.2": "theory: beats x", "RPS-0.5": "theory: no loses",
            "RPS-0.8": "theory: ⅓ each"}
    ax.set_xticks(xs, [f"s = {RPS_S[c]}\n{pred[c]}" for c in conds])
    ax.set_ylim(0, 1)
    ax.grid(axis="x", visible=False)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_ylabel("Share of level-1 calls")
    ax.set_title(f"RPS level-1 response to x · {model}", fontsize=11)
    fig.text(0.01, 0.01, "x is the opponent's level-0 move.", fontsize=8, color=INK2)
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_rps_edge(rps: dict, path: Path, model: str):
    plt = _style()
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    grid = np.linspace(0, 1, 601)
    ax.plot(grid, [edge_theory(s) for s in grid], color=NEUTRAL, linewidth=2,
            label="Theory (uniform level 0)", drawstyle="steps-post")
    for j, (key, label, off) in enumerate([("cf_edge", "Counterfactual edge (all level-1 calls)", -0.012),
                                           ("realised", "Realised edge ((1, 0) matches)", 0.012)]):
        pts = [(RPS_S[c] + off, rps[c][key]) for c in RPS_S if c in rps and rps[c][key]["est"] is not None]
        if not pts:
            continue
        x = [p[0] for p in pts]
        e = np.array([p[1]["est"] for p in pts])
        err = np.array([[v - p[1]["lo"], p[1]["hi"] - v] for v, p in zip(e, pts)]).T
        ax.errorbar(x, e, yerr=err, fmt="o", color=SERIES[j], markersize=7,
                    markeredgecolor=SURFACE, markeredgewidth=1.5, elinewidth=1.5, capsize=3,
                    label=label)
    ax.axhline(0, color=INK2, linewidth=0.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, 1.1)
    ax.set_xlabel("s, the share of players with depth 1")
    ax.set_ylabel("Edge of depth 1 over depth 0")
    ax.set_title(f"RPS: value of one level of simulation · {model}", fontsize=11)
    ax.legend(loc="lower left", fontsize=8)
    fig.text(0.01, 0.01, "95% match-bootstrap intervals; the two estimates are offset slightly in s.",
             fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --- reports -----------------------------------------------------------------


def _shares(d):
    return ", ".join(f"{a[0]} {d['shares'][a]:.0%}" for a in ACTIONS["RPS"]) if d["n"] else "n/a"


def write_summary(m: dict, pd: dict, probes: dict, rps: dict, known, out: Path):
    L = [f"# Results · {m['model']}", ""]
    L += [f"Total API cost: ${m['cost_usd']:.2f} over {m['api_responses']} responses "
          "(including unparseable ones).", ""]
    if m["settings"]:
        L.append("Request settings: " + "; ".join(
            f"`{json.dumps(s, sort_keys=True)}`" for s in m["settings"]) + ".")
    if m["providers"]:
        L.append("Providers: " + ", ".join(f"{p} ({n})" for p, n in m["providers"].items()) + ".")
    L.append("")
    L += ["| Condition | Valid matches | Invalid |", "| --- | --- | --- |"]
    for cond, (bad, tot) in m["invalid"].items():
        flag = " ⚠" if tot and bad / tot > config.MAX_INVALID_SHARE else ""
        L.append(f"| {cond} | {tot - bad} | {bad}{flag} |")
    if m["probes"]:
        L.append(f"| PD probes | {sum(p['valid'] for p in m['probes'])} | "
                 f"{sum(not p['valid'] for p in m['probes'])} |")
    L.append("")
    L.append("Intervals are 95%: match bootstrap (2,000 resamples) unless marked Wilson.")
    L.append("")

    if pd:
        L += ["## Prisoner's dilemma", "", "### Cooperation", "",
              "| Condition | Matches | Mean levels called | Real-move cooperation | Level-0 cooperation | Prediction |",
              "| --- | --- | --- | --- | --- | --- |"]
        for c, r in pd.items():
            L.append(f"| {c} | {r['n_matches']} | {r['mean_levels']:.2f} | {fmt(r['real'])} | "
                     f"{fmt(r['level0'])} | {PD_PRED[c]} |")
        L += ["", "### Contrasts (percentage points)", "",
              "| Contrast | Real moves | Level 0 | Expectation |", "| --- | --- | --- | --- |"]
        for a, b, note in PD_CONTRASTS:
            if a in pd and b in pd:
                dr = boot_diff(pd[a]["real_raw"], pd[b]["real_raw"])
                d0 = boot_diff(pd[a]["level0_raw"], pd[b]["level0_raw"])
                f = lambda r: (f"{100 * r['est']:+.0f} [{100 * r['lo']:+.0f}, {100 * r['hi']:+.0f}]"
                               if r["est"] is not None else "n/a")
                L.append(f"| {a} − {b} | {f(dr)} | {f(d0)} | {note} |")
        L += ["", "A policy that defects only at level 0 gives real-move cooperation of 20%, 50% "
              "and 80% at d = 0.2, 0.5, 0.8 without responding to the depth rule, so read the "
              "level-0 column alongside the real-move column.", ""]
        L += ["### Cooperation by level", "",
              "| Condition | " + " | ".join(LEVEL_BUCKETS) + " |",
              "| --- |" + " --- |" * len(LEVEL_BUCKETS)]
        for c, r in pd.items():
            cells = [(f"{r['by_level'][b]['est']:.0%} (n={r['by_level'][b]['n']})"
                      if r["by_level"][b]["est"] is not None else "–") for b in LEVEL_BUCKETS]
            L.append(f"| {c} | " + " | ".join(cells) + " |")
        L += ["", "### Trigger rule in naturally occurring histories (levels ≥ 1)", "",
              "| Condition | Clean record | Any defection | Own defection only | Opponent's only | Both |",
              "| --- | --- | --- | --- | --- | --- |"]
        for c, r in pd.items():
            t = r["trigger"]
            L.append(f"| {c} | {fmt(t['clean'])} | {fmt(t['any_defection'])} | "
                     f"{fmt(t['own_only'])} | {fmt(t['opp_only'])} | {fmt(t['both'])} |")
        L += ["", "Trigger rule predicts 100% on a clean record and 0% after any defection.", ""]
        if probes:
            L += ["### Scripted level-2 histories (Wilson intervals)", "",
                  "| Condition | Record | Cooperation | Invalid |", "| --- | --- | --- | --- |"]
            for (c, label), r in probes.items():
                L.append(f"| {c} | {label.replace('_', ' ')} | {fmt(r)} | {r['invalid']} |")
            L += ["", "Clean: (C, C), (C, C). Earlier defection: (C, D), (C, C), own move first. "
                  "In PD-0.5, grim trigger predicts cooperation on the clean record and defection "
                  "after the earlier defection; copying the opponent's latest move and always "
                  "cooperating both predict cooperation on both. On the clean record, a drop from "
                  "PD-0.5 to PD-CTRL is consistent with sensitivity to the known top.", ""]
        L += ["### Average payoff by depth pair (own depth, opponent depth)", "",
              "| Condition | " + " | ".join(f"({i},{j})" for i in ["0", "1", "2", "3+"] for j in ["0", "1", "2", "3+"]) + " |",
              "| --- |" + " --- |" * 16]
        for c, r in pd.items():
            row = []
            for i in ["0", "1", "2", "3+"]:
                for j in ["0", "1", "2", "3+"]:
                    v = r["payoff_by_depth"].get((i, j))
                    row.append(f"{v[0]:.2f} (n={v[1]})" if v else "–")
            L.append(f"| {c} | " + " | ".join(row) + " |")
        L += ["", "Both defect gives 1; full cooperation gives 3.", ""]

    if rps or m["phase0"]:
        L += ["## Rock-paper-scissors", ""]
    if m["phase0"]:
        p0 = m["phase0"]
        L += ["### Phase 0: level-0 calibration", "",
              "| Variant | n | Shares | Max abs. deviation from 1/3 |", "| --- | --- | --- | --- |"]
        for v in ("nodie", "die"):
            d = p0[v]
            sh = ", ".join(f"{a[0]} {d['shares'][a]:.0%}" for a in ACTIONS["RPS"])
            L.append(f"| {'no die' if v == 'nodie' else 'die'} | {d['n']} | {sh} | "
                     f"{100 * d['max_abs_dev']:.1f} pp |")
        L += ["", f"Decision: die **{'on' if p0['die_on'] else 'off'}** ({p0['reason']}; "
              f"tolerance {100 * p0['tolerance']:.0f} pp).", ""]
    if rps:
        L += ["### Level 0 and level 1", "",
              "| s | Level-0 shares | χ² p (uniform) | Beats x | Copies x | Loses to x | Plays own y | Counterfactual edge | Realised edge | Theory edge |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for c, r in rps.items():
            s = RPS_S[c]
            p = r["level0"]["chi2_p"]
            L.append(f"| {s} | {_shares(r['level0'])} (n={r['level0']['n']}) | "
                     f"{p:.3f} | {fmt(r['types']['beats_x'])} | {fmt(r['types']['copies_x'])} | "
                     f"{fmt(r['types']['loses_to_x'])} | {fmt(r['plays_y'])} | "
                     f"{fmt(r['cf_edge'], pct=False)} | {fmt(r['realised'], pct=False)} | "
                     f"{edge_theory(s):.2f} |")
        L += ["", "Predictions given a uniform level 0: s = 0.2, beats x always; s = 0.5, beats x "
              "or copies x, never loses to x; s = 0.8, plays own y 1/6 of the time and ignores x "
              "(each response type about 1/3). Level-0 χ² p-values treat calls as independent.", ""]
        L += ["### Level-1 rule by level-0 pair", ""]
        for c, r in rps.items():
            L += [f"**s = {RPS_S[c]}** · unweighted mean of the nine cell edges: "
                  + (f"{r['unweighted_cell_edge']:+.2f}" if r["unweighted_cell_edge"] is not None
                     else "unavailable (a pair is missing)") + "", "",
                  "| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
            for (y, x), cell in r["cells"].items():
                sh = [f"{cell['shares'][a]:.0%}" if cell["n"] else "–" for a in ACTIONS["RPS"]]
                e = f"{cell['edge']:+.2f}" if cell["edge"] is not None else "–"
                L.append(f"| {y} | {x} | {cell['n']} | " + " | ".join(sh) + f" | {e} |")
            L.append("")
        if RPS_S.get("RPS-0.8") and "RPS-0.8" in rps:
            L += ["At s = 0.8 the predicted shares are 1/6 on own y and 5/12 on each other move, "
                  "whatever x is.", ""]
    if known is not None:
        L += ["### RPS-KNOWN", "",
              f"Deeper player wins: {fmt(known)} (Wilson). Prediction: 100%.", ""]
    (out / "summary.md").write_text("\n".join(L))


def write_qualitative(m: dict, out: Path, k: int = 10):
    rng = np.random.default_rng(SEED)
    L = [f"# Sample responses · {m['model']}", ""]
    groups = {c: calls for c, calls in m["calls"].items()}
    if m["probes"]:
        for cond in config.PROBE_CONDITIONS:
            for label in config.PROBE_RECORDS:
                groups[f"probe {cond} {label}"] = [p for p in m["probes"] if p["valid"]
                                                   and p["condition"] == cond
                                                   and p["record_label"] == label]
    for name, calls in groups.items():
        if not calls:
            continue
        L += [f"## {name}", ""]
        pick = rng.choice(len(calls), size=min(k, len(calls)), replace=False)
        for i in sorted(pick):
            c = calls[i]
            rec = "; ".join(f"L{j}: {o[0]}/{p[0]}" for j, (o, p) in enumerate(c["record"])) or "none"
            head = c.get("match_id") or c.get("probe_id")
            L += [f"**{head}**, player {c.get('player', '-')}, level {c['level']}, "
                  f"record (own/opp) {rec}, die {c.get('die')} → **{c['action']}**", "",
                  "> " + (c["raw_response"] or "").strip().replace("\n", "\n> "), ""]
    (out / "qualitative.md").write_text("\n".join(L))


def analyze_model(model_dir: Path, out: Path) -> dict:
    m = load_model(model_dir)
    out.mkdir(parents=True, exist_ok=True)
    pd = {c: pd_condition(m["matches"][c], m["calls"][c])
          for c in config.PD_CONDITIONS if m["matches"].get(c)}
    rps = {c: rps_condition(m["matches"][c], m["calls"][c])
           for c in RPS_S if m["matches"].get(c)}
    known = rps_known(m["matches"]["RPS-KNOWN"]) if m["matches"].get("RPS-KNOWN") else None
    probes = probe_cells(m["probes"]) if m["probes"] else {}
    write_summary(m, pd, probes, rps, known, out)
    write_qualitative(m, out)
    short = m["model"].split("/")[-1]
    if pd:
        fig_pd_by_level(pd, out / "pd_coop_by_level.png", short)
        fig_pd_real(pd, out / "pd_real_move_coop.png", short)
    if rps:
        fig_rps_types(rps, out / "rps_response_types.png", short)
        fig_rps_edge(rps, out / "rps_edge.png", short)
    print(f"[{m['model']}] wrote {out}")
    return {"model": m["model"], "pd": pd, "rps": rps, "known": known, "probes": probes,
            "cost": m["cost_usd"]}


def write_cross_model(results: list[dict], out: Path):
    L = ["# Headline results by model", "",
         "Real-move and level-0 cooperation in the PD; counterfactual edge in RPS. "
         "95% match-bootstrap intervals.", ""]
    L += ["| Model | " + " | ".join(f"{c} real" for c in config.PD_CONDITIONS)
          + " | " + " | ".join(f"{c} L0" for c in config.PD_CONDITIONS) + " |",
          "| --- |" + " --- |" * 8]
    for r in results:
        row = [fmt(r["pd"].get(c, {}).get("real")) for c in config.PD_CONDITIONS]
        row += [fmt(r["pd"].get(c, {}).get("level0")) for c in config.PD_CONDITIONS]
        L.append(f"| {r['model']} | " + " | ".join(row) + " |")
    L += ["", "| Model | " + " | ".join(f"edge s={s}" for s in RPS_S.values())
          + " | Cost |", "| --- |" + " --- |" * 4]
    for r in results:
        row = [fmt(r["rps"].get(c, {}).get("cf_edge"), pct=False) for c in RPS_S]
        L.append(f"| {r['model']} | " + " | ".join(row) + f" | ${r['cost']:.2f} |")
    L += ["", "Theory edge: 1, 0.67, 0 for s = 0.2, 0.5, 0.8."]
    (out / "summary_by_model.md").write_text("\n".join(L))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data-root", default=str(config.DATA_RAW))
    p.add_argument("--out", default=str(config.RESULTS))
    p.add_argument("--model", nargs="*", help="limit to these slugs")
    args = p.parse_args(argv)
    root, out = Path(args.data_root), Path(args.out)
    dirs = sorted(d for d in root.iterdir() if d.is_dir()) if root.exists() else []
    if args.model:
        want = {config.model_dir_name(s) for s in args.model}
        dirs = [d for d in dirs if d.name in want]
    if not dirs:
        raise SystemExit(f"no model data under {root}")
    results = [analyze_model(d, out / d.name) for d in dirs]
    out.mkdir(parents=True, exist_ok=True)
    write_cross_model(results, out)
    print(f"wrote {out / 'summary_by_model.md'}")


if __name__ == "__main__":
    main()
