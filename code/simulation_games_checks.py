"""
Numerical checks for "Generalized simulation equilibria" (executive summary, 2026-11-19).

Run:  python3 simulation_games_checks.py      (needs numpy, scipy; a few seconds, about 400 MB of memory)

Conventions
- RPS payoff matrix M[a, b] for the row player: +1 win, -1 loss, 0 tie. Actions 0=R, 1=P, 2=S.
- "Edge" = expected RPS payoff of the simulating / deeper agent.
- Ladder game (private or known depth, pure-strategy simulation): at rung j both players pick an
  action knowing every lower-rung action of both players. Player i's real action is its rung-L_i
  action, where the cap L_i is drawn from prior p_i and is not known to the rungs themselves.
  Payoff to P1 = sum_{k,m} p1[k] p2[m] u(a1^k, a2^m). Solved by backward induction (a zero-sum
  stochastic game with deterministic transitions), each stage a 3x3 matrix game solved by LP.
- PD: cooperating gives G to the other player, defecting gives 1 to oneself (Oesterheld et al. Table 1).
"""
import functools
import itertools
import math

import numpy as np
from scipy.optimize import linprog

np.set_printoptions(precision=4, suppress=True)
M = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], float)


# ---------------------------------------------------------------- zero-sum matrix games
def _row_lp(A, canon=False, tol=1e-9):
    """Row player maximises. canon=True returns the optimal strategy closest to uniform (L-inf)."""
    A = np.asarray(A, float)
    m, n = A.shape
    c = np.zeros(m + 1); c[-1] = -1
    A_ub = np.hstack([-A.T, np.ones((n, 1))])
    A_eq = np.zeros((1, m + 1)); A_eq[0, :m] = 1
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(n), A_eq=A_eq, b_eq=[1],
                  bounds=[(0, None)] * m + [(None, None)], method="highs")
    v, x = res.x[-1], res.x[:m]
    if canon:
        c2 = np.zeros(m + 1); c2[-1] = 1
        rows, rhs = [], []
        for j in range(n):
            r = np.zeros(m + 1); r[:m] = -A[:, j]; rows.append(r); rhs.append(-(v - tol))
        for i in range(m):
            r = np.zeros(m + 1); r[i] = 1; r[-1] = -1; rows.append(r); rhs.append(1 / m)
            r = np.zeros(m + 1); r[i] = -1; r[-1] = -1; rows.append(r); rhs.append(-1 / m)
        res2 = linprog(c2, A_ub=np.array(rows), b_ub=np.array(rhs), A_eq=A_eq, b_eq=[1],
                       bounds=[(0, None)] * (m + 1), method="highs")
        if res2.status == 0:
            x = res2.x[:m]
    x = np.clip(x, 0, None)
    return v, x / x.sum()


def solve_zs(A, canon=False):
    A = np.asarray(A, float)
    v, x = _row_lp(A, canon)
    _, y = _row_lp(-A.T, canon)
    return v, x, y


def optimal_range(A, cvec, tol=1e-9):
    """Range of cvec.x over all optimal row strategies x (uniqueness check)."""
    v, _ = _row_lp(A)
    m, n = A.shape
    out = []
    for sgn in (1, -1):
        res = linprog(sgn * np.array(cvec), A_ub=-A.T, b_ub=-(v - tol) * np.ones(n),
                      A_eq=np.ones((1, m)), b_eq=[1], bounds=[(0, None)] * m, method="highs")
        out.append(sgn * res.fun)
    return out


# ---------------------------------------------------------------- ladder game
def ladder(p1, p2, U=M, canon=True):
    K, nA = len(p1), U.shape[0]

    @functools.lru_cache(None)
    def V(j, w1, w2):
        if j == K:
            return 0.0, None, None
        w1a, w2a = np.array(w1), np.array(w2)
        G = np.zeros((nA, nA))
        gain1 = p1[j] * (U @ w2a)      # P1 real at rung j against P2's lower rungs
        gain2 = p2[j] * (U @ w1a)      # P2 real at rung j against P1's lower rungs
        for a in range(nA):
            nw1 = list(w1); nw1[a] = round(nw1[a] + p1[j], 12); nw1 = tuple(nw1)
            for b in range(nA):
                nw2 = list(w2); nw2[b] = round(nw2[b] + p2[j], 12); nw2 = tuple(nw2)
                G[a, b] = p1[j] * p2[j] * U[a, b] + gain1[a] - gain2[b] + V(j + 1, nw1, nw2)[0]
        return solve_zs(G, canon)

    z = tuple([0.0] * nA)
    value = V(0, z, z)[0]
    dist = {(z, z): 1.0}
    deeper1, deeper2 = np.zeros(K), np.zeros(K)
    for j in range(K):
        nd = {}
        for (w1, w2), pr in dist.items():
            _, x, y = V(j, w1, w2)
            deeper1[j] += pr * p1[j] * (x @ U @ np.array(w2))
            deeper2[j] += pr * p2[j] * (y @ U @ np.array(w1))
            for a in range(nA):
                if x[a] < 1e-12:
                    continue
                nw1 = list(w1); nw1[a] = round(nw1[a] + p1[j], 12); nw1 = tuple(nw1)
                for b in range(nA):
                    if y[b] < 1e-12:
                        continue
                    nw2 = list(w2); nw2[b] = round(nw2[b] + p2[j], 12); nw2 = tuple(nw2)
                    nd[(nw1, nw2)] = nd.get((nw1, nw2), 0) + pr * x[a] * y[b]
        dist = nd
    P1d = sum(p1[j] * sum(p2[:j]) for j in range(K))
    P2d = sum(p2[j] * sum(p1[:j]) for j in range(K))
    edge1 = deeper1.sum() / P1d if P1d > 0 else float("nan")
    edge2 = deeper2.sum() / P2d if P2d > 0 else float("nan")
    return dict(value=value, edge1=edge1, edge2=edge2)


# ================================================================ 1. value of resolution
print("1. Value of resolution, one-sided simulation of a zero-sum game")
def V_q(U, q):
    """Simulator (row) resolves the opponent's realised action with prob q, else sees only its mixed strategy."""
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

print("\n2. Hidden context as a stock: 8 bits of persistent context, temperature 0, T rounds of RPS")
print("   simulator's average edge per round:", {T: round(vexW(8 / T), 3) for T in [5, 10, 20, 50]})

# ================================================================ 3. known depth
print("\n3. Common-knowledge depth (pure-strategy simulation, RPS)")
print(f"   equal depth 1 vs 1: value {ladder([0, 1], [0, 1])['value']:.4f}")
print(f"   deeper by one: value {ladder([0, 1], [1, 0])['value']:.4f} | deeper by two: value {ladder([0, 0, 1], [1, 0, 0])['value']:.4f}")

# ================================================================ 4. decoy ladder
print("\n4. Hidden depth as a decoy ladder: a known-deeper simulator vs an opponent whose depth ~ p")
def decoy_value(p):
    best = 9
    for s in itertools.product(range(3), repeat=len(p)):
        w = np.zeros(3)
        for m, a in enumerate(s):
            w[a] += p[m]
        best = min(best, (M @ w).max())
    return best
for K in range(1, 10):
    p = [1 / K] * K
    extra = f" (ladder-game value {ladder([0] * K + [1], p + [0], canon=False)['value']:.4f})" if K <= 4 else ""
    print(f"   uniform over K={K} levels: {decoy_value(p):.4f}{extra}")
for eps in [.9, .8, 2 / 3, .6, .5, .4, 1 / 3, .2]:
    K = 14
    p = np.array([eps * (1 - eps) ** k for k in range(K)]); tail = 1 - p.sum(); p /= p.sum()
    w = np.zeros((1, 3))
    for m in range(K):
        w = (w[:, None, :] + p[m] * np.eye(3)[None]).reshape(-1, 3)
    cf = max(0, eps - 1 / 3) if eps <= 2 / 3 else 2 * eps - 1
    print(f"   geometric hazard {eps:.3f}: {(w @ M.T).max(1).min():.4f} (14 rungs, truncated mass {tail:.3f}) | closed form {cf:.4f}")

# ================================================================ 5. two private types
print("\n5. Two private types: share s can simulate one level, 1-s cannot (symmetric equilibrium, RPS)")
for s in [0.1, 0.3, 0.34, 0.5, 0.65, 0.68, 0.8, 0.95]:
    p = [1 - s, s]
    lo = hi = 0
    for y in range(3):            # own rung-0 action
        for x in range(3):        # opponent's rung-0 action (what the simulation shows)
            G = s * s * M + (1 - s) * s * (M[:, [x]] - M[:, y][None, :])
            a, b = optimal_range(G, M[:, x]); lo += a / 9; hi += b / 9
    r = ladder(p, p)
    print(f"   s={s:.2f}: simulators' edge over non-simulators {r['edge1']:.4f}  (range over optimal rung-1 strategies [{lo:.4f}, {hi:.4f}])")
s = 0.8; r_ = (1 - s) / s
_, x1, _ = solve_zs(s * s * M + (1 - s) * s * (M[:, [1]] - M[:, 0][None, :]), canon=True)
print(f"   s=0.8, own rung-0 = R, opponent's rung-0 = P: rung-1 strategy {x1}; closed form {[(1 - 2 * r_) / 3, (1 + r_) / 3, (1 + r_) / 3]}")
p3 = [1 / 3] * 3
print(f"   three equally likely private levels: deeper-agent edge {ladder(p3, p3, canon=True)['edge1']:.3f} (closest-to-uniform selection) "
      f"vs {ladder(p3, p3, canon=False)['edge1']:.3f} (vertex selection): not pinned down")

# ================================================================ 6. PD
print("\n6. PD ladder, G=3: best reply to a ladder that copies the opponent's level below (FairBot)")
def best_reply_to_fairbot(p, G):
    best = None
    for s in itertools.product([0, 1], repeat=len(p)):      # 1 = defect at that rung
        opp = (0,) + s[:-1]                                  # opponent's rung k copies my rung k-1
        u = sum(pk * sk for pk, sk in zip(p, s)) + G * sum(pm * (1 - om) for pm, om in zip(p, opp))
        if best is None or u > best[0] + 1e-12:
            best = (u, s)
    return best[1]
for eps in [.5, 2 / 3 - .01, 2 / 3 + .01, .8]:
    p = [eps * (1 - eps) ** k for k in range(10)]
    s = best_reply_to_fairbot(p, 3)
    print(f"   hazard {eps:.3f} (threshold 1-1/G = 0.667): defect at rungs {[k for k in range(10) if s[k]]}")
print("   (the last rung always defects: truncation is a known ceiling)")
print("   trigger strategies (defect at every higher rung after any defection): first defection at rung k gains P(cap>=k) - G*P(cap>k)")
for eps in [.6, .7]:
    p = np.array([eps * (1 - eps) ** k for k in range(60)])
    gains = [p[k:].sum() - 3 * p[k + 1:].sum() for k in range(20)]
    print(f"   hazard {eps:.1f}: largest deviation gain over rungs 0..19 = {max(gains):+.4f}  (cooperation holds iff hazard <= 1-1/G = 0.667)")
coop = lambda t1, t2: (np.clip(t1 - abs(t1 - t2), 0, 1), np.clip(t2 - abs(t1 - t2), 0, 1))   # Oesterheld et al. Ex. 1, noise U[0,1]
h = 1e-4; (a1, a2), (b1, b2) = coop(1, 1), coop(1 - h, 1)
print(f"   similarity-based example: responsiveness d(P2 coop)/d(P1 coop) = {(a2 - b2) / (a1 - b1):.3f}  ->  G x 0.5 >= 1  <=>  G >= 2")

# ================================================================ 7. depth race
print("\n7. Costly depth race (deeper wins +1/-1, tie 0, cost c per level, pure-strategy simulation)")
def race(c):
    for K in range(0, int(2 / c) + 3, 2):
        a = 1 - K * c / 2
        if -1e-12 <= a <= c + 1e-12:
            p = np.array([a if k % 2 == 0 else c - a for k in range(K + 1)])
            break
    F = np.cumsum(p)
    U = lambda k: (F[k - 1] if 1 <= k <= len(p) else float(k > 0)) - (1 - (F[k] if k < len(p) else 1)) - c * k
    return p, [U(k) for k in range(len(p) + 3)]
for c in [0.8, 0.5, 0.3, 0.1, 0.03]:
    p, us = race(c)
    Ed = sum(k * pk for k, pk in enumerate(p))
    print(f"   c={c}: depths 0..{len(p) - 1}, mean depth {Ed:.1f}, payoff on support {us[0]:.3f}, best deviation {max(us):.3f}, expected spend {c * Ed:.3f}")
print("   c >= 1: depth 0 is an equilibrium (deviation gains 1 - c <= 0)")

# ================================================================ 8. level averaging
print("\n8. Level-averaging in biased RPS (rock beats scissors pays 2); Nash =", solve_zs(np.array([[0, -1, 2], [1, 0, -1], [-2, 1, 0]], float))[1])
A = np.array([[0, -1, 2], [1, 0, -1], [-2, 1, 0]], float)
def level_mixture(scheme, K):
    acts = [0]
    for k in range(1, K):
        w = np.eye(3)[acts[-1]] if scheme == "level-k" else np.bincount(acts, minlength=3) / len(acts)
        acts.append(int(np.argmax(A @ w)))
    return np.bincount(acts, minlength=3) / K
for K in [3, 30, 300, 3000]:
    lk, fp = level_mixture("level-k", K), level_mixture("fp", K)
    print(f"   K={K:5d}: exploitability of level mixture: level-k {(A @ lk).max():.3f} | best-respond to all lower levels (fictitious play) {(A @ fp).max():.3f}")

print("\n9. Trust game (Kovarik et al. Fig. 1), free simulation of Bobble")
d = 25 / 125
print("   pure-strategy simulation: (Alice, Bobble) = (25, 25)")
print(f"   mixed-strategy simulation: Bobble defects w.p. {d:.2f}; (Alice, Bobble) = ({25 * (1 - d) - 100 * d:.0f}, {25 * (1 - d) + 150 * d:.0f})")
