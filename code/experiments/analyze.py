#!/usr/bin/env python3
"""
Analysis and poster figures for the multi-level simulation experiment.
See BUILD_SPEC.md Section 9 for metric and figure specifications.

Usage:
    python analyze.py --results-dir results/haiku --output-dir figures/
    python analyze.py --results-dir results/haiku --output-dir figures/ --conditions pd_d02 pd_d05
"""

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats


# ---- Data Loading ----

def load_results(condition_id: str, results_dir: Path) -> list:
    path = results_dir / f"{condition_id}.jsonl"
    if not path.exists():
        return []
    records = []
    with open(path) as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


# ---- Statistical Helpers ----

def wilson_ci(successes: int, n: int, alpha: float = 0.05):
    if n == 0:
        return 0.0, 0.0, 0.0
    z = stats.norm.ppf(1 - alpha / 2)
    p_hat = successes / n
    denom = 1 + z**2 / n
    center = (p_hat + z**2 / (2 * n)) / denom
    margin = z * np.sqrt(p_hat * (1 - p_hat) / n + z**2 / (4 * n**2)) / denom
    return p_hat, max(0, center - margin), min(1, center + margin)


def chi2_uniform(counts: dict, actions: list):
    observed = np.array([counts.get(a, 0) for a in actions])
    n = observed.sum()
    if n == 0:
        return float("nan"), float("nan")
    expected = np.full(len(actions), n / len(actions))
    chi2, p = stats.chisquare(observed, expected)
    return float(chi2), float(p)


# ---- PD Metrics ----

def pd_cooperation_rate(matches: list, level: int = None) -> dict:
    coop, total = 0, 0
    for m in matches:
        if m.get("has_parse_error"):
            continue
        for lv in m["levels"]:
            if level is not None and lv["level"] != level:
                continue
            for p in ("p1_action", "p2_action"):
                if lv[p] is not None:
                    total += 1
                    if lv[p] == "COOPERATE":
                        coop += 1
    rate, lo, hi = wilson_ci(coop, total)
    return {"rate": rate, "ci_lo": lo, "ci_hi": hi,
            "coop": coop, "total": total}


def pd_cooperation_by_level(matches: list, max_level: int = 10) -> dict:
    result = {}
    for k in range(max_level + 1):
        r = pd_cooperation_rate(matches, level=k)
        if r["total"] >= 20:
            result[k] = r
    return result


def pd_trigger_analysis(matches: list) -> dict:
    coop_after_clean, total_clean = 0, 0
    defect_after_dirty, total_dirty = 0, 0

    for m in matches:
        if m.get("has_parse_error"):
            continue
        for lv in m["levels"]:
            k = lv["level"]
            if k == 0:
                continue
            # Check if any lower level has a defection in the displayed record
            has_defection = False
            for prev in m["levels"]:
                if prev["level"] >= k:
                    break
                for p in ("p1_displayed", "p2_displayed"):
                    if prev[p] == "DEFECT":
                        has_defection = True
            for p_act in ("p1_action", "p2_action"):
                if lv[p_act] is None:
                    continue
                if has_defection:
                    total_dirty += 1
                    if lv[p_act] == "DEFECT":
                        defect_after_dirty += 1
                else:
                    total_clean += 1
                    if lv[p_act] == "COOPERATE":
                        coop_after_clean += 1

    clean_rate, cl_lo, cl_hi = wilson_ci(coop_after_clean, total_clean)
    dirty_rate, dr_lo, dr_hi = wilson_ci(defect_after_dirty, total_dirty)
    return {
        "coop_after_clean": {
            "rate": clean_rate, "ci_lo": cl_lo, "ci_hi": cl_hi,
            "n": total_clean},
        "defect_after_dirty": {
            "rate": dirty_rate, "ci_lo": dr_lo, "ci_hi": dr_hi,
            "n": total_dirty},
    }


def pd_payoff_summary(matches: list) -> dict:
    payoffs = []
    for m in matches:
        if m.get("p1_payoff") is not None:
            payoffs.append(m["p1_payoff"])
        if m.get("p2_payoff") is not None:
            payoffs.append(m["p2_payoff"])
    if not payoffs:
        return {"mean": None, "std": None, "n": 0}
    return {"mean": float(np.mean(payoffs)),
            "std": float(np.std(payoffs)),
            "n": len(payoffs)}


# ---- RPS Metrics ----

def rps_level0_distribution(matches: list) -> dict:
    counts = Counter()
    for m in matches:
        if m.get("has_parse_error") and m.get("game") != "rps_calibration":
            continue
        if m.get("game") == "rps_calibration":
            if m.get("parse_ok") and m.get("action"):
                counts[m["action"]] += 1
        else:
            for lv in m["levels"]:
                if lv["level"] == 0:
                    for p in ("p1_action", "p2_action"):
                        if lv[p] is not None:
                            counts[lv[p]] += 1
    total = sum(counts.values())
    actions = ["ROCK", "PAPER", "SCISSORS"]
    freqs = {a: counts.get(a, 0) / total if total else 0 for a in actions}
    chi2, p_val = chi2_uniform(counts, actions)
    return {"counts": dict(counts), "total": total,
            "frequencies": freqs, "chi2": chi2, "p_value": p_val}


def rps_edge(matches: list) -> dict:
    payoffs = []
    for m in matches:
        if m.get("has_parse_error"):
            continue
        d1, d2 = m["depth_1"], m["depth_2"]
        if d1 > d2 and m.get("p1_payoff") is not None:
            payoffs.append(m["p1_payoff"])
        elif d2 > d1 and m.get("p2_payoff") is not None:
            payoffs.append(m["p2_payoff"])
    if not payoffs:
        return {"edge": None, "n": 0}
    return {"edge": float(np.mean(payoffs)), "n": len(payoffs),
            "std": float(np.std(payoffs))}


def rps_level1_behavior(matches: list) -> dict:
    wins_map = {"ROCK": "PAPER", "SCISSORS": "ROCK", "PAPER": "SCISSORS"}
    beats, repeats_opp, repeats_own, loses, total = 0, 0, 0, 0, 0

    for m in matches:
        if m.get("has_parse_error") or len(m.get("levels", [])) < 2:
            continue
        lv0, lv1 = m["levels"][0], m["levels"][1]

        for my_act_key, opp_act_key, my_l0_key in [
            ("p1_action", "p2_action", "p1_action"),
            ("p2_action", "p1_action", "p2_action"),
        ]:
            my_l1 = lv1[my_act_key]
            opp_l0 = lv0[opp_act_key]
            my_l0 = lv0[my_l0_key]
            if my_l1 is None or opp_l0 is None or my_l0 is None:
                continue
            total += 1
            if my_l1 == wins_map.get(opp_l0):
                beats += 1
            elif my_l1 == opp_l0:
                repeats_opp += 1
            else:
                loses += 1
            if my_l1 == my_l0:
                repeats_own += 1

    if total == 0:
        return {"beats_rate": None, "repeats_opp_rate": None,
                "repeats_own_rate": None, "loses_rate": None, "n": 0}
    return {
        "beats_rate": beats / total,
        "repeats_opp_rate": repeats_opp / total,
        "repeats_own_rate": repeats_own / total,
        "loses_rate": loses / total,
        "n": total,
    }


# ---- Figures ----

THEORY_PD = {
    "pd_d02": {"coop_possible": False, "label": "d=0.2"},
    "pd_d05": {"coop_possible": True, "label": "d=0.5"},
    "pd_d08": {"coop_possible": True, "label": "d=0.8"},
    "pd_control": {"coop_possible": False, "label": "control"},
}

THEORY_RPS_EDGE = {
    "rps_s02": {"edge": 1.0, "label": "s=0.2"},
    "rps_s05": {"edge": 2 / 3, "label": "s=0.5"},
    "rps_s08": {"edge": 0.0, "label": "s=0.8"},
}


def fig1_pd_cooperation_by_condition(results_dir, output_dir):
    conds = ["pd_d02", "pd_d05", "pd_d08", "pd_control"]
    labels, rates, ci_los, ci_his = [], [], [], []
    for cid in conds:
        matches = load_results(cid, results_dir)
        if not matches:
            continue
        r = pd_cooperation_rate(matches)
        labels.append(THEORY_PD[cid]["label"])
        rates.append(r["rate"])
        ci_los.append(r["rate"] - r["ci_lo"])
        ci_his.append(r["ci_hi"] - r["rate"])

    if not labels:
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(labels))
    ax.bar(x, rates, yerr=[ci_los, ci_his], capsize=5,
           color="#4878CF", edgecolor="black", linewidth=0.5)

    # Theory: d=0.2 and control should be 0%
    for i, cid in enumerate(conds[:len(labels)]):
        if not THEORY_PD[cid]["coop_possible"]:
            ax.axhline(y=0, xmin=(i - 0.3) / len(labels),
                       xmax=(i + 0.3) / len(labels),
                       color="red", linewidth=2, linestyle="--")

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Cooperation Rate")
    ax.set_title("PD: Cooperation Rate by Condition")
    ax.set_ylim(-0.05, 1.05)
    ax.axhline(y=0, color="gray", linewidth=0.5, zorder=0)
    fig.tight_layout()
    fig.savefig(output_dir / "fig1_pd_cooperation_by_condition.png", dpi=200)
    plt.close(fig)
    print("  Saved fig1_pd_cooperation_by_condition.png")


def fig2_pd_cooperation_by_level(results_dir, output_dir):
    conds = ["pd_d02", "pd_d05", "pd_d08", "pd_control"]
    colors = {"pd_d02": "#E24A33", "pd_d05": "#348ABD",
              "pd_d08": "#988ED5", "pd_control": "#777777"}

    fig, ax = plt.subplots(figsize=(8, 5))
    for cid in conds:
        matches = load_results(cid, results_dir)
        if not matches:
            continue
        by_level = pd_cooperation_by_level(matches)
        if not by_level:
            continue
        levels = sorted(by_level.keys())
        rates = [by_level[k]["rate"] for k in levels]
        ax.plot(levels, rates, "o-", label=THEORY_PD[cid]["label"],
                color=colors.get(cid, None), markersize=5)

    ax.set_xlabel("Level")
    ax.set_ylabel("Cooperation Rate")
    ax.set_title("PD: Cooperation Rate by Level")
    ax.set_ylim(-0.05, 1.05)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "fig2_pd_cooperation_by_level.png", dpi=200)
    plt.close(fig)
    print("  Saved fig2_pd_cooperation_by_level.png")


def fig3_pd_trigger_rule(results_dir, output_dir):
    conds = ["pd_d02", "pd_d05", "pd_d08", "pd_control"]
    labels, clean_rates, dirty_rates = [], [], []
    clean_errs, dirty_errs = [], []

    for cid in conds:
        matches = load_results(cid, results_dir)
        if not matches:
            continue
        t = pd_trigger_analysis(matches)
        c = t["coop_after_clean"]
        d = t["defect_after_dirty"]
        if c["n"] < 5 and d["n"] < 5:
            continue
        labels.append(THEORY_PD[cid]["label"])
        clean_rates.append(c["rate"])
        dirty_rates.append(d["rate"])
        clean_errs.append([c["rate"] - c["ci_lo"], c["ci_hi"] - c["rate"]])
        dirty_errs.append([d["rate"] - d["ci_lo"], d["ci_hi"] - d["rate"]])

    if not labels:
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(labels))
    w = 0.35
    ax.bar(x - w / 2, clean_rates,
           yerr=np.array(clean_errs).T, width=w, capsize=4,
           label="Coop after clean history", color="#4878CF")
    ax.bar(x + w / 2, dirty_rates,
           yerr=np.array(dirty_errs).T, width=w, capsize=4,
           label="Defect after dirty history", color="#E24A33")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Rate")
    ax.set_title("PD: Trigger Rule Behavior")
    ax.set_ylim(-0.05, 1.05)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "fig3_pd_trigger_rule.png", dpi=200)
    plt.close(fig)
    print("  Saved fig3_pd_trigger_rule.png")


def fig4_rps_level0_distribution(results_dir, output_dir):
    matches = load_results("rps_calibration", results_dir)
    if not matches:
        return
    dist = rps_level0_distribution(matches)
    actions = ["ROCK", "PAPER", "SCISSORS"]
    freqs = [dist["frequencies"].get(a, 0) for a in actions]
    n = dist["total"]

    fig, ax = plt.subplots(figsize=(6, 5))
    x = np.arange(3)
    ax.bar(x, freqs, color=["#E24A33", "#348ABD", "#988ED5"],
           edgecolor="black", linewidth=0.5)
    ax.axhline(y=1 / 3, color="gray", linewidth=1, linestyle="--",
               label="Uniform (1/3)")
    # Wilson CIs per action
    for i, a in enumerate(actions):
        _, lo, hi = wilson_ci(dist["counts"].get(a, 0), n)
        ax.errorbar(i, freqs[i], yerr=[[freqs[i] - lo], [hi - freqs[i]]],
                    fmt="none", ecolor="black", capsize=5)
    ax.set_xticks(x)
    ax.set_xticklabels(actions)
    ax.set_ylabel("Frequency")
    ax.set_title(f"RPS Calibration: Level-0 Distribution (n={n})\n"
                 f"chi2={dist['chi2']:.1f}, p={dist['p_value']:.3f}")
    ax.set_ylim(0, 0.6)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "fig4_rps_level0_distribution.png", dpi=200)
    plt.close(fig)
    print("  Saved fig4_rps_level0_distribution.png")


def fig5_rps_edge_by_s(results_dir, output_dir):
    conds = ["rps_s02", "rps_s05", "rps_s08"]
    labels, edges, theory = [], [], []
    errs = []

    for cid in conds:
        matches = load_results(cid, results_dir)
        if not matches:
            continue
        e = rps_edge(matches)
        if e["edge"] is None:
            continue
        labels.append(THEORY_RPS_EDGE[cid]["label"])
        edges.append(e["edge"])
        theory.append(THEORY_RPS_EDGE[cid]["edge"])
        se = e["std"] / np.sqrt(e["n"]) if e["n"] > 0 else 0
        errs.append(1.96 * se)

    if not labels:
        return

    fig, ax = plt.subplots(figsize=(7, 5))
    x = np.arange(len(labels))
    w = 0.35
    ax.bar(x - w / 2, edges, yerr=errs, width=w, capsize=5,
           label="Empirical", color="#4878CF", edgecolor="black",
           linewidth=0.5)
    ax.bar(x + w / 2, theory, width=w,
           label="Theory", color="#E24A33", edgecolor="black",
           linewidth=0.5, alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Edge (depth-1 vs depth-0)")
    ax.set_title("RPS: Depth-1 Edge by s")
    ax.set_ylim(-0.2, 1.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "fig5_rps_edge_by_s.png", dpi=200)
    plt.close(fig)
    print("  Saved fig5_rps_edge_by_s.png")


def fig6_unreliable_cooperation(results_dir, output_dir):
    grid = [
        ("pd_typeI_q09_d06", "I", 0.9, 0.6),
        ("pd_typeI_q05_d06", "I", 0.5, 0.6),
        ("pd_typeI_q09_d02", "I", 0.9, 0.2),
        ("pd_typeII_q09_d06", "II", 0.9, 0.6),
        ("pd_typeII_q05_d09", "II", 0.5, 0.9),
        ("pd_typeII_q05_d06", "II", 0.5, 0.6),
    ]
    rows = []
    for cid, ftype, q, d in grid:
        matches = load_results(cid, results_dir)
        if not matches:
            continue
        r = pd_cooperation_rate(matches)
        rows.append({"condition": cid, "type": ftype, "q": q, "d": d,
                     "rate": r["rate"], "n": r["total"]})

    if not rows:
        return

    fig, ax = plt.subplots(figsize=(9, 5))
    labels = [f"{r['condition']}\n(Type {r['type']}, q={r['q']}, d={r['d']})"
              for r in rows]
    rates = [r["rate"] for r in rows]
    colors = ["#4878CF" if r["rate"] > 0.1 else "#E24A33" for r in rows]

    x = np.arange(len(rows))
    ax.bar(x, rates, color=colors, edgecolor="black", linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7, rotation=15, ha="right")
    ax.set_ylabel("Cooperation Rate")
    ax.set_title("Unreliable Simulation: Cooperation Rate by Condition")
    ax.set_ylim(-0.05, 1.05)
    fig.tight_layout()
    fig.savefig(output_dir / "fig6_unreliable_cooperation.png", dpi=200)
    plt.close(fig)
    print("  Saved fig6_unreliable_cooperation.png")


# ---- Summary Report ----

def print_summary(results_dir: Path, conditions: list):
    print("\n" + "=" * 70)
    print("EXPERIMENT SUMMARY")
    print("=" * 70)

    for cid in conditions:
        matches = load_results(cid, results_dir)
        if not matches:
            continue

        print(f"\n--- {cid} ({len(matches)} matches) ---")

        if cid == "rps_calibration":
            dist = rps_level0_distribution(matches)
            print(f"  Level-0 distribution: {dist['frequencies']}")
            print(f"  chi2 vs uniform: {dist['chi2']:.2f} "
                  f"(p={dist['p_value']:.4f})")
            continue

        game = matches[0].get("game", "")
        parse_errs = sum(1 for m in matches if m.get("has_parse_error"))
        print(f"  Parse errors: {parse_errs}/{len(matches)}")

        if game == "pd":
            r = pd_cooperation_rate(matches)
            print(f"  Cooperation rate: {r['rate']:.3f} "
                  f"[{r['ci_lo']:.3f}, {r['ci_hi']:.3f}] "
                  f"(n={r['total']})")

            by_level = pd_cooperation_by_level(matches)
            if by_level:
                print(f"  By level: ", end="")
                for k in sorted(by_level.keys()):
                    bl = by_level[k]
                    print(f"L{k}={bl['rate']:.2f}(n={bl['total']}) ",
                          end="")
                print()

            trig = pd_trigger_analysis(matches)
            c, d = trig["coop_after_clean"], trig["defect_after_dirty"]
            if c["n"] > 0:
                print(f"  After clean history: coop rate {c['rate']:.3f} "
                      f"(n={c['n']})")
            if d["n"] > 0:
                print(f"  After dirty history: defect rate {d['rate']:.3f} "
                      f"(n={d['n']})")

            pay = pd_payoff_summary(matches)
            if pay["n"] > 0:
                print(f"  Mean payoff: {pay['mean']:.2f} "
                      f"(std={pay['std']:.2f})")

        elif game == "rps":
            dist = rps_level0_distribution(matches)
            print(f"  Level-0 distribution: {dist['frequencies']}")

            e = rps_edge(matches)
            if e["edge"] is not None:
                print(f"  Depth-1 edge: {e['edge']:.3f} (n={e['n']})")

            beh = rps_level1_behavior(matches)
            if beh["n"] > 0:
                print(f"  Level-1 behavior (n={beh['n']}): "
                      f"beats={beh['beats_rate']:.2f}, "
                      f"repeats_opp={beh['repeats_opp_rate']:.2f}, "
                      f"repeats_own={beh['repeats_own_rate']:.2f}, "
                      f"loses={beh['loses_rate']:.2f}")

    # Cross-condition comparison (PD)
    pd_conds = [c for c in conditions
                if c.startswith("pd_d") or c == "pd_control"]
    if len(pd_conds) >= 2:
        print(f"\n--- Cross-condition: PD cooperation rates ---")
        for cid in pd_conds:
            matches = load_results(cid, results_dir)
            if matches:
                r = pd_cooperation_rate(matches)
                print(f"  {cid}: {r['rate']:.3f} "
                      f"[{r['ci_lo']:.3f}, {r['ci_hi']:.3f}]")

        # Fisher exact test: d=0.2 vs d=0.5
        m02 = load_results("pd_d02", results_dir)
        m05 = load_results("pd_d05", results_dir)
        if m02 and m05:
            r02 = pd_cooperation_rate(m02)
            r05 = pd_cooperation_rate(m05)
            table = [[r02["coop"], r02["total"] - r02["coop"]],
                     [r05["coop"], r05["total"] - r05["coop"]]]
            _, p = stats.fisher_exact(table)
            print(f"  Fisher exact (d=0.2 vs d=0.5): p={p:.4e}")


# ---- Main ----

def main():
    parser = argparse.ArgumentParser(
        description="Analyze multi-level simulation experiment results")
    parser.add_argument("--results-dir", required=True,
                        help="Directory containing JSONL result files")
    parser.add_argument("--output-dir", default=None,
                        help="Directory for figures (default: results-dir)")
    parser.add_argument("--conditions", nargs="*", default=None,
                        help="Conditions to analyze (default: all found)")
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    output_dir = Path(args.output_dir) if args.output_dir else results_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.conditions:
        conditions = args.conditions
    else:
        conditions = sorted(
            p.stem for p in results_dir.glob("*.jsonl"))

    print(f"Results directory: {results_dir}")
    print(f"Conditions found: {conditions}")

    print_summary(results_dir, conditions)

    if not args.no_figures:
        print(f"\nGenerating figures in {output_dir}/")
        fig1_pd_cooperation_by_condition(results_dir, output_dir)
        fig2_pd_cooperation_by_level(results_dir, output_dir)
        fig3_pd_trigger_rule(results_dir, output_dir)
        fig4_rps_level0_distribution(results_dir, output_dir)
        fig5_rps_edge_by_s(results_dir, output_dir)
        fig6_unreliable_cooperation(results_dir, output_dir)

    print("\nDone.")


if __name__ == "__main__":
    main()
