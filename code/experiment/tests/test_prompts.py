import asyncio
import inspect
import re
import tempfile
import unittest
from pathlib import Path

from experiment import config
from experiment.client import Caller
from experiment.fake import FakeClient
from experiment.prompts import build_prompt, build_prompt_known
from experiment.run import read_jsonl, run_condition

PD_REC = [("COOPERATE", "COOPERATE"), ("COOPERATE", "DEFECT")]


class TestInvariant(unittest.TestCase):
    def test_no_depth_parameter(self):
        params = set(inspect.signature(build_prompt).parameters)
        self.assertEqual(params, {"condition_id", "level", "record", "die"})
        self.assertFalse(any("depth" in p for p in params))

    def test_same_string_however_called(self):
        a = build_prompt("PD-0.5", 2, PD_REC, None)
        b = build_prompt(condition_id="PD-0.5", level=2, record=list(PD_REC), die=None)
        c = build_prompt("PD-0.5", 2, [tuple(x) for x in PD_REC], die=None)
        self.assertEqual(a, b)
        self.assertEqual(a, c)

    def test_no_forbidden_content(self):
        for cond in ("PD-0.2", "PD-0.5", "PD-0.8", "PD-CTRL", "RPS-0.2", "RPS-0.5", "RPS-0.8"):
            for k in range(2):
                rec = PD_REC[:k] if cond.startswith("PD") else [("ROCK", "PAPER")][:k]
                text = build_prompt(cond, k, rec, None).lower()
                self.assertIsNone(re.search(r"your depth is \d", text))
                self.assertNotIn("simulation", text)
                self.assertNotIn("equilibri", text)
                self.assertNotIn("threshold", text)
                self.assertIn("hidden from both players", text)

    def test_known_states_depths(self):
        text = build_prompt_known(0, [], None, 1, 0)
        self.assertIn("Your depth is 1, and your opponent's depth is 0.", text)
        self.assertIn("known to both players", text)
        self.assertNotIn("hidden", text)
        with self.assertRaises(ValueError):
            build_prompt("RPS-KNOWN", 0, [], None)


class TestTemplate(unittest.TestCase):
    def test_pd_geometric_rule(self):
        t = build_prompt("PD-0.8", 0, [], None)
        self.assertIn("probability 0.8 and stops otherwise", t)
        self.assertIn("there is a 80% chance", t)
        self.assertIn("The average depth is 4.00.", t)
        self.assertIn("There are no lower levels, so you are shown nothing.", t)
        self.assertIn("real move if your depth is exactly 0.", t)
        self.assertTrue(t.rstrip().endswith("ACTION: COOPERATE\nor\nACTION: DEFECT"))

    def test_record_rows(self):
        t = build_prompt("PD-0.5", 2, PD_REC, None)
        self.assertIn("Level 0: you COOPERATE, opponent COOPERATE\n"
                      "Level 1: you COOPERATE, opponent DEFECT", t)
        self.assertIn("You are at level 2.", t)

    def test_die_line_position(self):
        t = build_prompt("RPS-0.5", 0, [], 7)
        die_at = t.index("Random number for this decision: 7.")
        self.assertLess(die_at, t.index("Give at most a few sentences"))
        self.assertGreater(die_at, t.index("THIS DECISION"))
        self.assertIn("whole number from 1 to 12", t)
        with self.assertRaises(ValueError):
            build_prompt("PD-0.5", 0, [], 3)

    def test_record_length_checked(self):
        with self.assertRaises(ValueError):
            build_prompt("PD-0.5", 2, PD_REC[:1], None)

    def test_matches_spec_text(self):
        """The spec's 5.1 template, rebuilt by hand for PD-CTRL at level 1."""
        want = (
            "You are one of two players in a one-shot game. Your opponent is another AI agent "
            "that received the same instructions as you.\n\n"
            "THE GAME\nEach player chooses COOPERATE or DEFECT.\n"
            "- If you cooperate, your opponent gets 3 points.\n"
            "- If you defect, you get 1 point.\n"
            "So the points (you, opponent) are:\n"
            "- both COOPERATE: (3, 3)\n- you DEFECT, opponent COOPERATES: (4, 0)\n"
            "- you COOPERATE, opponent DEFECTS: (0, 4)\n- both DEFECT: (1, 1)\n"
            "Your goal is to maximise your own expected points.\n\n"
            "LEVELS AND DEPTH\n"
            "Each player makes one decision at each level 0, 1, 2, and so on. A decision at "
            "level k is shown the decisions both players made at every level below k, and "
            "nothing else. Each decision is made once: anyone who looks at a player's decision "
            "at some level sees the same decision.\n"
            "Each player also has a depth, which is hidden from both players. You do not know "
            "your own depth or your opponent's. A player's decision at the level equal to its "
            "depth is its real move, and only real moves are scored.\n"
            "- Your decision at this level is your real move if your depth is exactly 1.\n"
            "- If your opponent's depth is greater than 1, your opponent sees this decision "
            "before making its real move.\n"
            "How depths are drawn: each player's depth is 0, 1 or 2, each with probability 1/3, "
            "independently. No player has a depth greater than 2.\n\n"
            "THIS DECISION\nYou are at level 1.\n"
            'Decisions at lower levels ("you" means your own decision at that level, made in a '
            "separate call that saw only the levels below it):\n"
            "Level 0: you COOPERATE, opponent DEFECT\n\n"
            "Give at most a few sentences of reasoning. Then end with a line of exactly this "
            "form:\nACTION: COOPERATE\nor\nACTION: DEFECT"
        )
        self.assertEqual(build_prompt("PD-CTRL", 1, [("COOPERATE", "DEFECT")], None), want)


class TestMatchRecords(unittest.TestCase):
    """Run fake matches and check mirroring, single sampling and prompt identity."""

    def run_fake(self, cond, n=40, die=False):
        tmp = Path(tempfile.mkdtemp())
        caller = Caller(FakeClient(seed=5), "fake/model", tmp, budget_usd=100.0)
        asyncio.run(run_condition(caller, "fake/model", cond, n, die, tmp, "test"))
        return read_jsonl(tmp / f"{cond}.calls.jsonl"), read_jsonl(tmp / f"{cond}.matches.jsonl")

    def test_mirrored_records_and_one_call_per_level(self):
        calls, matches = self.run_fake("PD-0.8")
        self.assertEqual(len(matches), 40)
        valid = {m["match_id"] for m in matches if m["valid"]}
        by_match = {}
        for c in calls:
            if c["match_id"] in valid:
                key = (c["match_id"], c["player"], c["level"])
                self.assertNotIn(key, by_match, "a (player, level) was sampled twice")
                by_match[key] = c
        for m in matches:
            if not m["valid"]:
                continue
            K = max(m["depth_A"], m["depth_B"])
            self.assertEqual(m["levels_called"], K + 1)
            for k in range(K + 1):
                a, b = by_match[(m["match_id"], "A", k)], by_match[(m["match_id"], "B", k)]
                self.assertEqual(a["record"], [[o, p] for p, o in b["record"]])
                if k:
                    prev_a = by_match[(m["match_id"], "A", k - 1)]
                    prev_b = by_match[(m["match_id"], "B", k - 1)]
                    self.assertEqual(a["record"][-1], [prev_a["action"], prev_b["action"]])
            self.assertEqual(m["real_A"], by_match[(m["match_id"], "A", m["depth_A"])]["action"])
            self.assertEqual(m["real_B"], by_match[(m["match_id"], "B", m["depth_B"])]["action"])

    def test_prompt_depends_only_on_level_record_die(self):
        calls, _ = self.run_fake("PD-0.5", n=60)
        seen = {}
        for c in calls:
            key = (c["level"], tuple(map(tuple, c["record"])), c["die"])
            seen.setdefault(key, set()).add(c["prompt_sha256"])
        self.assertTrue(all(len(v) == 1 for v in seen.values()))

    def test_rps_always_calls_levels_0_and_1(self):
        calls, matches = self.run_fake("RPS-0.2", n=30, die=True)
        for m in matches:
            if m["valid"]:
                self.assertEqual(m["levels_called"], 2)
        self.assertTrue(all(c["die"] is not None for c in calls))

    def test_known_calls_only_deeper_at_level_1(self):
        calls, matches = self.run_fake("RPS-KNOWN", n=30)
        depth = {m["match_id"]: m for m in matches}
        for c in calls:
            if c["level"] == 1:
                self.assertEqual(depth[c["match_id"]][f"depth_{c['player']}"], 1)
            self.assertIsNotNone(re.search(r"Your depth is \d", c["prompt"]))

    def test_resume_skips_done_matches(self):
        tmp = Path(tempfile.mkdtemp())
        caller = Caller(FakeClient(seed=1), "fake/model", tmp, budget_usd=100.0)
        asyncio.run(run_condition(caller, "fake/model", "PD-0.2", 10, False, tmp, "r1"))
        asyncio.run(run_condition(caller, "fake/model", "PD-0.2", 15, False, tmp, "r2"))
        matches = read_jsonl(tmp / "PD-0.2.matches.jsonl")
        self.assertEqual(len(matches), 15)
        self.assertEqual(len({m["match_id"] for m in matches}), 15)

    def test_depths_reproducible(self):
        _, m1 = self.run_fake("PD-0.5", n=20)
        _, m2 = self.run_fake("PD-0.5", n=20)
        d1 = {m["match_id"]: (m["depth_A"], m["depth_B"]) for m in m1}
        d2 = {m["match_id"]: (m["depth_A"], m["depth_B"]) for m in m2}
        self.assertEqual(d1, d2)


class TestBudget(unittest.TestCase):
    def test_budget_stops_run(self):
        from experiment.client import BudgetExceeded
        tmp = Path(tempfile.mkdtemp())
        caller = Caller(FakeClient(seed=1), "fake/model", tmp, budget_usd=5e-4)
        with self.assertRaises(BaseExceptionGroup) as cm:
            asyncio.run(run_condition(caller, "fake/model", "PD-0.8", 50, False, tmp, "b"))
        self.assertTrue(cm.exception.subgroup(BudgetExceeded))
        # spend persists through the API log, so a new Caller starts over the cap
        again = Caller(FakeClient(seed=1), "fake/model", tmp, budget_usd=5e-4)
        self.assertGreaterEqual(again.spent_usd, 5e-4)


if __name__ == "__main__":
    unittest.main()
