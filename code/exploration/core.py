"""
Solver for the zero-sum "ladder game" used in the private-depth analysis.

Rung j: both players pick an action knowing every lower-rung action of both players.
Player i's real action is its rung-L_i action, with L_i drawn from prior p_i.
ladder(p1, p2) solves the game by backward induction and reports the value and the
deeper player's edge. Same algorithm as in ../simulation_games_checks.py, with extra outputs.
"""
import numpy as np, functools, itertools, math
from scipy.optimize import linprog

M = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], float)  # RPS, row vs col; a beats a-1 (mod 3)


def _row_lp(A, canon=False, tol=1e-9):
    """Row player maximises. Returns (value, x). canon: pick optimal x closest to uniform (L-inf)."""
    A = np.asarray(A, float)
    m, n = A.shape
    c = np.zeros(m + 1); c[-1] = -1
    A_ub = np.hstack([-A.T, np.ones((n, 1))])
    A_eq = np.zeros((1, m + 1)); A_eq[0, :m] = 1
    res = linprog(c, A_ub=A_ub, b_ub=np.zeros(n), A_eq=A_eq, b_eq=[1],
                  bounds=[(0, None)] * m + [(None, None)], method="highs")
    v = res.x[-1]; x = res.x[:m]
    if canon:
        # min t s.t. |x_i - 1/m| <= t, A^T x >= v - tol
        c2 = np.zeros(m + 1); c2[-1] = 1
        rows = []; rhs = []
        for j in range(n):
            r = np.zeros(m + 1); r[:m] = -A[:, j]; rows.append(r); rhs.append(-(v - tol))
        for i in range(m):
            r = np.zeros(m + 1); r[i] = 1; r[-1] = -1; rows.append(r); rhs.append(1 / m)
            r = np.zeros(m + 1); r[i] = -1; r[-1] = -1; rows.append(r); rhs.append(-1 / m)
        res2 = linprog(c2, A_ub=np.array(rows), b_ub=np.array(rhs), A_eq=A_eq, b_eq=[1],
                       bounds=[(0, None)] * m + [(0, None)], method="highs")
        if res2.status == 0:
            x = res2.x[:m]
    x = np.clip(x, 0, None); x /= x.sum()
    return v, x


def solve_zs(A, canon=False):
    A = np.asarray(A, float)
    v, x = _row_lp(A, canon)
    v2, y = _row_lp(-A.T, canon)
    return v, x, y


def ladder(p1, p2, U=M, canon=True, full_history=False):
    """Zero-sum ladder game. Rung j: both pick actions knowing all lower rungs.
    Payoff to P1: sum_{k,m} p1[k] p2[m] U[a1^k, a2^m]. U must be antisymmetric (symmetric zero-sum game).
    Returns dict with value, edge stats."""
    K = len(p1); nA = U.shape[0]

    @functools.lru_cache(None)
    def V(j, w1, w2):
        if j == K:
            return 0.0, None, None
        w1a = np.array(w1); w2a = np.array(w2)
        G = np.zeros((nA, nA))
        base1 = p1[j] * (U @ w2a)          # P1 real at j vs P2's shallower rungs
        base2 = p2[j] * (U @ w1a)          # P2 real at j vs P1's shallower rungs (P2's gain)
        for a in range(nA):
            nw1 = list(w1); nw1[a] = round(nw1[a] + p1[j], 12); nw1 = tuple(nw1)
            for b in range(nA):
                nw2 = list(w2); nw2[b] = round(nw2[b] + p2[j], 12); nw2 = tuple(nw2)
                G[a, b] = p1[j] * p2[j] * U[a, b] + base1[a] - base2[b] + V(j + 1, nw1, nw2)[0]
        v, x, y = solve_zs(G, canon)
        return v, x, y

    z = tuple([0.0] * nA)
    val = V(0, z, z)[0]
    # forward pass
    dist = {(z, z): 1.0}
    deeper1 = np.zeros(K); deeper2 = np.zeros(K); same = np.zeros(K)
    strategies = []
    for j in range(K):
        nd = {}
        for (w1, w2), pr in dist.items():
            v, x, y = V(j, w1, w2)
            w1a = np.array(w1); w2a = np.array(w2)
            deeper1[j] += pr * p1[j] * (x @ U @ w2a)
            deeper2[j] += pr * p2[j] * (y @ U @ w1a)
            same[j] += pr * p1[j] * p2[j] * (x @ U @ y)
            if j == 0:
                strategies.append((x, y))
            for a in range(nA):
                if x[a] < 1e-12: continue
                nw1 = list(w1); nw1[a] = round(nw1[a] + p1[j], 12); nw1 = tuple(nw1)
                for b in range(nA):
                    if y[b] < 1e-12: continue
                    nw2 = list(w2); nw2[b] = round(nw2[b] + p2[j], 12); nw2 = tuple(nw2)
                    nd[(nw1, nw2)] = nd.get((nw1, nw2), 0) + pr * x[a] * y[b]
        dist = nd
    P1deeper = sum(p1[j] * sum(p2[:j]) for j in range(K))
    P2deeper = sum(p2[j] * sum(p1[:j]) for j in range(K))
    out = dict(value=val, deeper1=deeper1, deeper2=deeper2, same=same,
               edge1=(deeper1.sum() / P1deeper if P1deeper > 0 else float("nan")),
               edge2=(deeper2.sum() / P2deeper if P2deeper > 0 else float("nan")),
               per_rung1=[deeper1[j] / (p1[j] * sum(p2[:j])) if p1[j] * sum(p2[:j]) > 0 else float("nan") for j in range(K)],
               states=V.cache_info().currsize, rung0=strategies[0], V=V)
    return out
