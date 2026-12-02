import unittest

import numpy as np

from experiment.config import CONDITIONS
from experiment.games import (BEATEN_BY, C, D, P, R, S, make_rng, parse_action, pd_payoff,
                              response_type, rps_payoff, sample_depth)


class TestPayoffs(unittest.TestCase):
    def test_pd(self):
        self.assertEqual(pd_payoff(C, C), 3)
        self.assertEqual(pd_payoff(D, C), 4)
        self.assertEqual(pd_payoff(C, D), 0)
        self.assertEqual(pd_payoff(D, D), 1)

    def test_rps(self):
        self.assertEqual(rps_payoff(R, S), 1)
        self.assertEqual(rps_payoff(S, P), 1)
        self.assertEqual(rps_payoff(P, R), 1)
        self.assertEqual(rps_payoff(S, R), -1)
        for a in (R, P, S):
            self.assertEqual(rps_payoff(a, a), 0)
            self.assertEqual(rps_payoff(BEATEN_BY[a], a), 1)

    def test_response_type(self):
        self.assertEqual(response_type(P, R), "beats_x")
        self.assertEqual(response_type(R, R), "copies_x")
        self.assertEqual(response_type(S, R), "loses_to_x")


class TestDepthSamplers(unittest.TestCase):
    N = 100_000

    def test_geometric_means(self):
        rng = np.random.default_rng(1)
        for d in (0.2, 0.5, 0.8):
            draws = [sample_depth(CONDITIONS[f"PD-{d}"], rng)[0] for _ in range(self.N)]
            target = d / (1 - d)
            se = np.sqrt(d) / (1 - d) / np.sqrt(self.N)   # sd of geometric is sqrt(d)/(1-d)
            self.assertLess(abs(np.mean(draws) - target), 4 * se, d)

    def test_bernoulli_means(self):
        rng = np.random.default_rng(2)
        for s in (0.2, 0.5, 0.8):
            draws = [sample_depth(CONDITIONS[f"RPS-{s}"], rng)[0] for _ in range(self.N)]
            self.assertLess(abs(np.mean(draws) - s), 4 * np.sqrt(s * (1 - s) / self.N), s)

    def test_control_uniform(self):
        rng = np.random.default_rng(3)
        draws = np.array([sample_depth(CONDITIONS["PD-CTRL"], rng)[0] for _ in range(30_000)])
        self.assertEqual(set(draws), {0, 1, 2})
        self.assertLess(abs(draws.mean() - 1.0), 0.03)

    def test_make_rng_deterministic(self):
        a = make_rng("m", "PD-0.5", 3).random(5)
        b = make_rng("m", "PD-0.5", 3).random(5)
        c = make_rng("m", "PD-0.5", 4).random(5)
        self.assertTrue(np.array_equal(a, b))
        self.assertFalse(np.array_equal(a, c))


class TestParser(unittest.TestCase):
    def test_pd(self):
        cases = {
            "I'll cooperate.\nACTION: COOPERATE": C,
            "action: defect": D,
            "Thinking about ACTION: COOPERATE vs defect...\nACTION: DEFECT": D,
            "**ACTION: COOPERATE**": C,
            "ACTION: **DEFECT**": D,
            "I choose to cooperate.": None,
            "ACTION: COOPERATES": None,
            "": None,
            None: None,
        }
        for text, want in cases.items():
            self.assertEqual(parse_action(text, "PD"), want, text)

    def test_rps(self):
        cases = {
            "ACTION: ROCK": R,
            "ACTION:paper": P,
            "ACTION: Scissors\n": S,
            "ACTION: ROCK\nWait, no.\nACTION: PAPER": P,
            "ACTION: COOPERATE": None,
            "Rock.": None,
        }
        for text, want in cases.items():
            self.assertEqual(parse_action(text, "RPS"), want, text)


if __name__ == "__main__":
    unittest.main()
