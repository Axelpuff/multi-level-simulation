"""
Checks for material that the 1 December 2026 revision moved out of scope.

Run:  python3 out_of_scope_checks.py      (needs numpy, scipy; a few seconds)

The current write-up (docs/model-and-results.md) covers simulation that reveals the realised action, with
rational players and equilibrium. These checks belong to the 19 November 2026 version (docs/archive/) and
cover three things it no longer develops:
  1. Simulation that reveals only the opponent's mixed strategy, or the realised action with probability q
     ("value of resolution"). Note that q here is NOT the reliability q of the current write-up.
  2. A hidden private input ("context") that is learned over repeated play.
  3. Building a sequence of levels by repeated best response ("level-averaging"), a bounded-reasoning idea.
"""
import math

import numpy as np
from scipy.optimize import linprog

np.set_printoptions(precision=4, suppress=True)
M = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], float)      # rock-paper-scissors, row player


def row_strategy(A):
    """Optimal mixed strategy of the maximising row player in a zero-sum matrix game."""
    A = np.asarray(A, float); m, n = A.shape
    c = np.zeros(m + 1); c[-1] = -1
    A_eq = np.zeros((1, m + 1)); A_eq[0, :m] = 1
    res = linprog(c, A_ub=np.hstack([-A.T, np.ones((n, 1))]), b_ub=np.zeros(n), A_eq=A_eq, b_eq=[1],
                  bounds=[(0, None)] * m + [(None, None)], method="highs")
    x = np.clip(res.x[:m], 0, None)
    return x / x.sum()


print("1. Value of resolution, one-sided simulation of a zero-sum game")
def V_q(U, q):
    """Simulator (row) learns the opponent's realised action with prob q, else sees only its mixed strategy."""
    m, n = U.shape
    c = np.concatenate([q * U.max(axis=0), [1 - q]])
    A_ub = np.hstack([U, -np.ones((m, 1))])
    A_eq = np.zeros((1, n + 1)); A_eq[0, :n] = 1
    return linprog(c, A_ub=A_ub, b_ub=np.zeros(m), A_eq=A_eq, b_eq=[1],
                   bounds=[(0, None)] * n + [(None, None)], method="highs").fun
MPO = np.array([[1, -1, .5], [-1, 1, .5]])   # matching pennies, column player may opt out and pay 0.5
for q in [0, .25, .5, .75, 1]:
    print(f"   q={q:4}: RPS {V_q(M, q):.3f} | matching pennies with outside option {V_q(MPO, q):.3f}")

print("\n   Entropy budget h (bits): W(h) = min over pi with H(pi)<=h of max_a u(a, pi), RPS")
N = 600
P = np.array([(i / N, j / N, (N - i - j) / N) for i in range(N + 1) for j in range(N + 1 - i)])
H = -(np.where(P > 0, P * np.log2(np.where(P > 0, P, 1)), 0)).sum(1)
E = (P @ M.T).max(1)
order = np.argsort(H); Hs = H[order]; Es = np.minimum.accumulate(E[order])
W = lambda h: Es[np.searchsorted(Hs, h + 1e-12, side="right") - 1]
hs = np.linspace(0, math.log2(3), 400); Wh = [W(h) for h in hs]
hull = []
for p in zip(hs, Wh):                       # lower convex envelope
    while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (p[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (p[0] - hull[-2][0]) <= 0:
        hull.pop()
    hull.append(p)
vexW = lambda h: float(np.interp(h, [a for a, _ in hull], [b for _, b in hull]))
for h in [0, .5, .918, 1.25, math.log2(3)]:
    print(f"   h={h:5.3f}: one-shot edge {W(h):.3f} | repeated-play rate (convexified, Neyman-Okada) {vexW(h):.3f}")
print("   convex-hull vertices:", [(round(float(a), 3), round(float(b), 3)) for a, b in hull])

print("\n   Trust game (Kovarik et al. 2024, Fig. 1), free simulation that shows only Bobble's mixed strategy")
d = 25 / 125
print(f"   Bobble defects w.p. {d:.2f}; (Alice, Bobble) = ({25 * (1 - d) - 100 * d:.0f}, {25 * (1 - d) + 150 * d:.0f})")

print("\n2. Hidden context as a stock: 8 bits of persistent context, temperature 0, T rounds of RPS")
print("   simulator's average edge per round:", {T: round(vexW(8 / T), 3) for T in [5, 10, 20, 50]})

A = np.array([[0, -1, 2], [1, 0, -1], [-2, 1, 0]], float)
print("\n3. Level-averaging in biased RPS (rock beating scissors pays 2); equilibrium =", row_strategy(A))
def level_mixture(scheme, K):
    acts = [0]
    for k in range(1, K):
        w = np.eye(3)[acts[-1]] if scheme == "below" else np.bincount(acts, minlength=3) / len(acts)
        acts.append(int(np.argmax(A @ w)))
    return np.bincount(acts, minlength=3) / K
for K in [3, 30, 300, 3000]:
    lk, fp = level_mixture("below", K), level_mixture("average", K)
    print(f"   K={K:5d}: what a best reply earns against the average of the levels: each level beats the level below {(A @ lk).max():.3f}"
          f" | each level beats the average of all lower levels (fictitious play) {(A @ fp).max():.3f}")
