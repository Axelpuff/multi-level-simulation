"""
Numerical checks for docs/model-and-results.md (revision of 1 December 2026).

Run:  python3 simulation_games_checks.py      (needs numpy, scipy; under a minute, about 400 MB of memory)

Section numbers match the result numbers in docs/model-and-results.md.

Vocabulary
- level: one step of the nested simulation. A program has one rule per level. The level-k rule sees the
  realised actions of both players at every level below k.
- depth L: the level whose action a player actually plays. Known to both players, or private.
- d: the chance that there is a level above the current one, P(L > k | L >= k).
- q: reliability, the chance that a level's recorded action is the true one.
- B: first-actor bonus, paid to the player with the smaller depth.  c: price per level of depth.
- edge: expected rock-paper-scissors payoff (win +1, loss -1) of the simulating or deeper player.

Games
- RPS: matrix M[a, b] for the row player. Actions 0=R, 1=P, 2=S.
- PD: cooperating gives G to the other player, defecting gives 1 to oneself (Oesterheld et al. 2023, Table 1).
- Trust game (Kovarik et al. 2024, Fig. 1): (Alice, Bobble) = (25, 25) for trust + cooperate,
  (-100, 150) for trust + defect, (0, 0) if Alice walks out.

Levels game (RPS, known or private depth): at level j both players pick an action knowing every lower-level
action of both players. Player i's actual action is its level-L_i action, with L_i drawn from p_i.
Payoff to player 1 = sum_{k,m} p1[k] p2[m] u(a1^k, a2^m). Each player chooses its whole sequence of rules in
advance to maximise this. Solved by backward induction, each stage a 3x3 zero-sum matrix game solved by LP.
"""
import functools
import itertools
import math

import numpy as np
from scipy.optimize import linprog

np.set_printoptions(precision=3, suppress=True)
M = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0]], float)
NAMES = "RPS"
nz = lambda x: round(float(x), 7) + 0.0      # print -0.0 as 0.0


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


# ---------------------------------------------------------------- levels game
def _bump(w, a, x):
    w = list(w); w[a] = round(w[a] + x, 12)
    return tuple(w)


def solve_levels(p1, p2, canon=True):
    """Backward induction. V(j, w1, w2) = (value, P1's mix, P2's mix) at level j, where w_i[a] is the total
    depth-probability of player i's lower levels that played action a. canon picks, among optimal stage
    strategies, the one closest to uniform; otherwise whichever corner the LP returns."""
    K = len(p1)

    @functools.lru_cache(None)
    def V(j, w1, w2):
        if j == K:
            return 0.0, None, None
        gain1 = p1[j] * (M @ np.array(w2))     # P1 actual at level j against P2's lower levels
        gain2 = p2[j] * (M @ np.array(w1))     # P2 actual at level j against P1's lower levels
        G = np.zeros((3, 3))
        for a in range(3):
            for b in range(3):
                G[a, b] = p1[j] * p2[j] * M[a, b] + gain1[a] - gain2[b] + V(j + 1, _bump(w1, a, p1[j]), _bump(w2, b, p2[j]))[0]
        return solve_zs(G, canon)

    return V


def pair_table(p1, p2, V):
    """T[k, m] = expected payoff to P1 when P1's depth is k and P2's depth is m, under the policies in V."""
    K = len(p1); z = (0.0,) * 3
    dist = {((), (), z, z): 1.0}
    for j in range(K):
        nd = {}
        for (h1, h2, w1, w2), pr in dist.items():
            _, x, y = V(j, w1, w2)
            for a in range(3):
                for b in range(3):
                    if x[a] * y[b] < 1e-13:
                        continue
                    key = (h1 + (a,), h2 + (b,), _bump(w1, a, p1[j]), _bump(w2, b, p2[j]))
                    nd[key] = nd.get(key, 0) + pr * x[a] * y[b]
        dist = nd
    T = np.zeros((K, K))
    for (h1, h2, _, _), pr in dist.items():
        for k in range(K):
            for m in range(K):
                T[k, m] += pr * M[h1[k], h2[m]]
    return T


def levels_game(p1, p2, canon=True):
    V = solve_levels(p1, p2, canon)
    T = pair_table(p1, p2, V)
    K = len(p1)
    deeper = [(k, m) for k in range(K) for m in range(k)]
    wsum = sum(p1[k] * p2[m] for k, m in deeper)
    edge = sum(p1[k] * p2[m] * T[k, m] for k, m in deeper) / wsum if wsum > 0 else float("nan")
    return dict(value=V(0, (0.0,) * 3, (0.0,) * 3)[0], edge=edge, T=T, V=V)


def best_reply_value(p1, p2, V, player):
    """Largest expected payoff `player` can reach with ANY sequence of rules against the other's policy in V."""
    K = len(p1)

    @functools.lru_cache(None)
    def B(j, w1, w2):
        if j == K:
            return 0.0
        _, x, y = V(j, w1, w2)
        g1 = p1[j] * (M @ np.array(w2)); g2 = p2[j] * (M @ np.array(w1))
        best = -9.0
        for mine in range(3):
            tot = 0.0
            for other in range(3):
                a, b = (mine, other) if player == 1 else (other, mine)
                pr = y[b] if player == 1 else x[a]
                if pr < 1e-13:
                    continue
                stage = p1[j] * p2[j] * M[a, b] + g1[a] - g2[b]
                cont = B(j + 1, _bump(w1, a, p1[j]), _bump(w2, b, p2[j]))
                tot += pr * ((stage if player == 1 else -stage) + cont)
            best = max(best, tot)
        return best

    return B(0, (0.0,) * 3, (0.0,) * 3)


# ---------------------------------------------------------------- small two-action games
def pure_nash(UA, UB):
    return [(a, b) for a in range(2) for b in range(2)
            if UA[a][b] >= UA[1 - a][b] and UB[a][b] >= UB[a][1 - b]]


def leader_follower(UA, UB, leader):
    """Outcome when the leader's actual action is seen by the follower (ties broken for the leader)."""
    best = None
    for l in range(2):
        if leader == "B":
            f = max(range(2), key=lambda a: (UA[a][l], UB[a][l])); out = (f, l)
        else:
            f = max(range(2), key=lambda b: (UB[l][b], UA[l][b])); out = (l, f)
        mine = UB[out[0]][out[1]] if leader == "B" else UA[out[0]][out[1]]
        if best is None or mine > best[0]:
            best = (mine, out)
    return best[1]


# Trust game: Alice's actions (0 = trust, 1 = walk out), Bobble's actions (0 = cooperate, 1 = defect)
TA = [[25, -100], [0, 0]]; TB = [[25, 150], [0, 0]]
G_PD = 3
PA = [[G_PD, 0], [G_PD + 1, 1]]; PB = [[G_PD, G_PD + 1], [0, 1]]      # PD: 0 = cooperate, 1 = defect


# ================================================================ 1. Known depths
print("1. KNOWN DEPTHS")
print("   RPS, levels game:")
print(f"     equal depth (1 vs 1): value {nz(levels_game([0, 1], [0, 1])['value']):+.4f}")
print(f"     deeper by one (1 vs 0): value {levels_game([0, 1], [1, 0])['value']:+.4f}"
      f" | deeper by two (2 vs 0): value {levels_game([0, 0, 1], [1, 0, 0])['value']:+.4f}")
tn, pn = ["trust", "walk out"], ["cooperate", "defect"]
out = lambda UA, UB, o: f"({UA[o[0]][o[1]]}, {UB[o[0]][o[1]]})"
print("   Trust game (Alice, Bobble):")
show = lambda o: (tn[0] + ", " + pn[o[1]] if o[0] == 0 else tn[1]) + " -> " + out(TA, TB, o)
print(f"     Alice one level deeper (she sees Bobble's actual move): {show(leader_follower(TA, TB, 'B'))}")
print(f"     Bobble one level deeper (he sees Alice's actual move): {show(leader_follower(TA, TB, 'A'))}")
print(f"     equal depth, outcomes of the pure equilibria of the base game: {sorted(set(show((a, b)) for a, b in pure_nash(TA, TB)))}")
cn = ["cooperate", "defect"]
print(f"   Prisoner's Dilemma, G = {G_PD}:")
o = leader_follower(PA, PB, "B"); print(f"     one player a level deeper: {cn[o[0]]}, {cn[o[1]]} -> {out(PA, PB, o)}")
print(f"     equal depth, pure equilibria of the base game: {[(cn[a], cn[b], out(PA, PB, (a, b))) for a, b in pure_nash(PA, PB)]}")


# ================================================================ 2. Private depth in RPS
print("\n2. PRIVATE DEPTH IN RPS")
print("   (a) Uncertain simulation access: share s of agents have depth 1, the rest depth 0")
for s in [0.1, 0.3, 0.34, 0.5, 0.65, 0.68, 0.8, 0.95]:
    lo = hi = 0
    for y in range(3):            # own level-0 action
        for x in range(3):        # opponent's level-0 action (what the simulation shows)
            G = s * s * M + (1 - s) * s * (M[:, [x]] - M[:, y][None, :])
            a, b = optimal_range(G, M[:, x]); lo += a / 9; hi += b / 9
    r = levels_game([1 - s, s], [1 - s, s])
    print(f"     s={s:.2f}: edge of depth-1 over depth-0 agents {nz(r['edge']):.4f}"
          f"   (range over all optimal level-1 rules, given uniform level 0: [{nz(lo):.4f}, {nz(hi):.4f}])")
s = 0.8; r_ = (1 - s) / s
_, x1, _ = solve_zs(s * s * M + (1 - s) * s * (M[:, [1]] - M[:, 0][None, :]), canon=True)
print(f"     s=0.8, own level-0 move R, opponent's level-0 move P: level-1 rule plays (R, P, S) with {x1};"
      f" formula: own move with (3s-2)/(3s) = {(3 * s - 2) / (3 * s):.3f}, each other with {(1 + r_) / 3:.3f}")

print("   (b) One informed side: player 1 is known to be deeper and sees player 2's move at every level, not which is actual")
def best_hidden_sequence(p):
    """Player 2's sequence of moves (one per level) that minimises player 1's best payoff against the p-weighted mix."""
    w = np.zeros((1, 3))
    for m in range(len(p)):
        w = (w[:, None, :] + p[m] * np.eye(3)[None]).reshape(-1, 3)
    vals = (w @ M.T).max(1); i = int(vals.argmin()); seq = []
    for _ in range(len(p)):
        seq.append(i % 3); i //= 3
    seq = seq[::-1]
    seq = [(a - seq[0]) % 3 for a in seq]          # relabel so that level 0 plays R
    return float(vals.min()), "".join(NAMES[a] for a in seq)
for K in range(1, 10):
    p = [1 / K] * K
    v, seq = best_hidden_sequence(p)
    extra = f" (levels-game value {nz(levels_game([0] * K + [1], p + [0], canon=False)['value']):.4f})" if K <= 4 else ""
    print(f"     K={K} equally likely levels: edge {v:.4f}, a best sequence {seq}{extra}")
print("     geometric: player 2's depth is k with probability eps (1 - eps)^k, cut off at 14 levels")
for eps in [.2, .25, 1 / 3, .4, .5, .6, 2 / 3, .8, .9]:
    K = 14
    p = np.array([eps * (1 - eps) ** k for k in range(K)]); tail = 1 - p.sum(); p /= p.sum()
    v, seq = best_hidden_sequence(p)
    cf = "about 0" if eps < 1 / 3 - 1e-9 else (f"eps - 1/3 = {eps - 1 / 3:.4f}" if eps <= .5 + 1e-9 else (f"2 eps - 1 = {2 * eps - 1:.4f}" if eps >= 2 / 3 - 1e-9 else "no formula"))
    print(f"     eps={eps:.3f}: edge {v:.4f} ({cf}); a best sequence {seq[:8]}...; mass cut off {tail:.3f}")

print("   (c) Three equally likely private levels on both sides: two equilibria with different splits")
p3 = [1 / 3] * 3; z = (0.0,) * 3; third = round(1 / 3, 12)
for canon, name in [(True, "A (stage strategy closest to uniform)"), (False, "B (whichever corner the LP returns)")]:
    r = levels_game(p3, p3, canon); V, T = r["V"], r["T"]
    print(f"     Equilibrium {name}")
    print("       payoff to the row depth against the column depth (depths 0, 1, 2):")
    for row in T:
        print("         " + "  ".join(f"{nz(v):+.3f}" for v in row))
    print(f"       value {nz(r['value']):+.6f}; best any other sequence of rules can do against it:"
          f" player 1 {nz(best_reply_value(p3, p3, V, 1)):+.6f}, player 2 {nz(best_reply_value(p3, p3, V, 2)):+.6f}")
    print(f"       level-0 rule (R, P, S): {V(0, z, z)[1]}")
    wR = (third, 0.0, 0.0)
    print(f"       level-1 rule after both played R at level 0: {V(1, wR, wR)[1]}")
    if not canon:
        wRP = (third, third, 0.0)
        print(f"       level-2 rule after both played R then P: {V(2, wRP, wRP)[1]}")
        G0 = np.array([[p3[0] * p3[0] * M[a, b] + V(1, _bump(z, a, p3[0]), _bump(z, b, p3[0]))[0] for b in range(3)] for a in range(3)])
        print(f"       level-0 stage game including later play: largest absolute entry {abs(G0).max():.1e} (all zero = any level-0 rule is optimal)")
        y1 = V(1, (0.0, third, 0.0), wR)[2]            # opponent's level-1 rule after seeing my level 0 = P, its own = R
        bound = (M[1, 0] + y1 @ M[1] - 1) / 3          # vs depth 0 (R), vs depth 1 (y1), vs depth 2 (at worst -1)
        print(f"       a depth-0 agent choosing for itself would switch to P: opponent's level-1 rule then plays {y1},"
              f" so it earns at least {nz(bound):+.3f} instead of {T[0].mean():+.3f}")


# ================================================================ 3. Private depth in the trust game
print("\n3. PRIVATE DEPTH IN THE TRUST GAME")
print("   (a) Share s of Alices can simulate Bobble (private). t = blind Alice's trust probability, g = Bobble's cooperation probability")
def check_trust_access(s, t, g, tol=1e-9):
    uC = 25 * (s + (1 - s) * t); uD = 150 * (1 - s) * t           # Bobble
    uT = 25 * g - 100 * (1 - g)                                   # blind Alice, trust (walk out = 0)
    okB = (g == 1 and uC >= uD - tol) or (g == 0 and uD >= uC - tol) or (0 < g < 1 and abs(uC - uD) < 1e-7)
    okA = (t == 1 and uT >= -tol) or (t == 0 and uT <= tol) or (0 < t < 1 and abs(uT) < 1e-7)
    return okA and okB, 25 * g, t * uT, g * uC + (1 - g) * uD
for s in [0.2, 0.5, 0.8, 5 / 6, 0.9]:
    t, g = (1.0, 1.0) if s >= 5 / 6 - 1e-12 else (s / (5 * (1 - s)), 0.8)
    ok, simA, blindA, bob = check_trust_access(s, t, g)
    pure = [(tt, gg) for tt in (0.0, 1.0) for gg in (0.0, 1.0) if check_trust_access(s, tt, gg)[0]]
    print(f"     s={s:.3f}: t={t:.3f}, g={g:.2f}, equilibrium: {ok}; payoffs: simulating Alice {simA:.1f}, blind Alice {blindA:.1f}, Bobble {bob:.1f};"
          f" pure equilibria (t, g): {pure}")
print("   (b) With probability a the actual Bobble is deeper than Alice's simulation: his shallow copy cooperates, he defects")
for a in [0.0, 0.1, 0.2, 0.21, 0.5]:
    uT = 25 * (1 - a) - 100 * a
    print(f"     a={a:.2f}: Alice's payoff from trusting after seeing 'cooperate' {uT:+.2f} -> {'trust' if uT >= 0 else 'walk out, payoffs (0, 0)'}")


# ================================================================ 4. Cooperation in the PD with private depth
print(f"\n4. COOPERATION IN THE PD WITH PRIVATE DEPTH (G = {G_PD})")
print("   Copy rule (cooperate at level 0, then copy the opponent's level below): best reply by brute force over 10 levels")
def best_reply_to_copy_rule(p, G):
    best = None
    for s in itertools.product([0, 1], repeat=len(p)):      # 1 = defect at that level
        opp = (0,) + s[:-1]                                  # opponent's level k copies my level k-1
        u = sum(pk * sk for pk, sk in zip(p, s)) + G * sum(pm * (1 - om) for pm, om in zip(p, opp))
        if best is None or u > best[0] + 1e-12:
            best = (u, s)
    return best[1]
for d in [.5, 1 / 3 + .01, 1 / 3 - .01, .2]:
    p = [(1 - d) * d ** k for k in range(10)]
    s = best_reply_to_copy_rule(p, G_PD)
    print(f"     d={d:.3f} (needs d >= 1/G = {1 / G_PD:.3f}): best reply defects at levels {[k for k in range(10) if s[k]]}")
print("     (level 9 always defects: cutting off at 10 levels creates a known top level)")
print("   Trigger rule (cooperate until any lower level shows a defection): gain from defecting at level k and above,")
print("   per unit of the chance of reaching level k: [P(L>=k) - G P(L>k)] / P(L>=k)")
for d in [.4, .3]:
    p = np.array([(1 - d) * d ** k for k in range(400)])
    gains = [(p[k:].sum() - G_PD * p[k + 1:].sum()) / p[k:].sum() for k in range(20)]
    print(f"     d={d:.1f}: between {nz(min(gains)):+.4f} and {nz(max(gains)):+.4f} over levels 0..19  (1 - G d = {1 - G_PD * d:+.4f})")
coop = lambda t1, t2: (np.clip(t1 - abs(t1 - t2), 0, 1), np.clip(t2 - abs(t1 - t2), 0, 1))   # Oesterheld et al. 2023, Example 1, noise U[0,1]
h_ = 1e-4; (a1, a2), (b1, b2) = coop(1, 1), coop(1 - h_, 1)
print(f"   Similarity-based example (heuristic link): my defection lowers the opponent's cooperation at rate {(a2 - b2) / (a1 - b1):.3f}, so G x 0.5 >= 1 <=> G >= 2")


# ================================================================ 5. Unreliable simulation in the PD
print(f"\n5. UNRELIABLE SIMULATION IN THE PD (G = {G_PD}; trigger rule; both players see the same record of each level)")
def trigger_payoff(policy, d, G, fC, fD):
    """My expected payoff against the trigger rule. policy(k) = my action (0 = C, 1 = D) while the record is clean.
    fC, fD = chance that a true C, D is recorded as D. Returns (payoff, chance that I actually cooperate)."""
    h = 1 - d; good = 1.0; W = 0.0; coop_me = 0.0
    K = 60 if d <= 0 else min(60000, int(math.log(1e-13) / math.log(d)) + 2)
    for k in range(K):
        w = h * d ** k
        a = policy(k)
        W += w * (good * (a + G) + (1 - good) * 1.0)       # clean record: I get a + G; otherwise both defect
        coop_me += w * good * (1 - a)
        good *= (1 - (fD if a else fC)) * (1 - fC)
    return W, coop_me
def threshold(G, fC, fD, top=0.999):
    def ok(d):
        eq = trigger_payoff(lambda k: 0, d, G, fC, fD)[0]
        devs = [trigger_payoff(lambda k: 1, d, G, fC, fD)[0]] + [trigger_payoff(lambda k, j=j: int(k == j), d, G, fC, fD)[0] for j in (0, 3)]
        return max(devs) <= eq + 1e-10
    if not ok(top):
        return None
    lo, hi = 0.0, top
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if ok(mid) else (mid, hi)
    return hi
print("   Failure type I: a failed simulation shows nothing incriminating (the record reads 'cooperate' or is blank)")
for q in [1, .9, .75, .5, .25, .1]:
    t = threshold(G_PD, 0.0, q)
    print(f"     q={q:<4}: cooperation needs d >= {t:.4f}; formula 1/(1+q(G-1)) = {1 / (1 + q * (G_PD - 1)):.4f};"
          f" share of agents who actually cooperate at d=0.9: {trigger_payoff(lambda k: 0, .9, G_PD, 0.0, q)[1]:.3f}")
print("   Failure type II: a failed simulation records a random action, so false 'defect' readings occur")
for q in [1, .9, .75, .5, .4, .3]:
    fC, fD = (1 - q) / 2, (1 + q) / 2
    t = threshold(G_PD, fC, fD); f = 1 / (((1 + q) / 2) * (G_PD * q + (1 - q) / 2))
    rate = lambda d: trigger_payoff(lambda k: 0, d, G_PD, fC, fD)[1]
    need = f"cooperation needs d >= {t:.4f}" if t else "no d up to 0.999 supports cooperation"
    print(f"     q={q:<4}: {need}; formula {f:.4f}{'' if f <= 1 else ' (above 1: impossible)'};"
          f" share who actually cooperate: d=0.5 {rate(.5):.3f}, d=0.9 {rate(.9):.3f} (formula {0.1 / (1 - 0.9 * ((1 + q) / 2) ** 2):.3f})")
print("   Failure type II: smallest q for which any d works (from the formula):")
for G2 in [2, 3, 5, 10]:
    qs = np.linspace(0, 1, 100001); val = ((1 + qs) / 2) * (G2 * qs + (1 - qs) / 2)
    print(f"     G={G2}: q > {qs[np.argmax(val >= 1)]:.3f}")
print("   Copy rule with reliability q: net gain from one extra defection, per unit of weight, is 1 - G d q")
for q, d in [(1, .5), (.75, .5), (.5, .5), (.5, .9)]:
    print(f"     q={q}, d={d}: {1 - G_PD * d * q:+.3f}")


# ================================================================ 6. Price per level and first-actor bonus
print("\n6. PRICE PER LEVEL AND FIRST-ACTOR BONUS")
print("   RPS depth game: each player privately picks a depth. The deeper one wins the base game (+e against -e, e = 1 unless stated),")
print("   the shallower one acted first and gets the bonus B (split at equal depth), and each pays c per level.")
def U_depth(k, p, B, c, e=1.0):
    p = np.asarray(p); n = len(p)
    below = p[:min(k, n)].sum(); same = p[k] if k < n else 0.0; above = 1 - below - same
    return below * e + above * (B - e) + same * (B / 2) - c * k
print("   (a) No price, depth capped at 6: symmetric pure equilibria")
for B in [0.5, 1.0, 1.9, 2.1, 3.0]:
    eqs = []
    for dd in range(7):
        p = np.zeros(7); p[dd] = 1
        if all(U_depth(k, p, B, 0) <= U_depth(dd, p, B, 0) + 1e-12 for k in range(7)):
            eqs.append(dd)
    pmax = np.zeros(7); pmax[6] = 1
    print(f"     B={B}: everyone at depth {eqs}; with everyone at depth 6, a depth-0 agent gets {U_depth(0, pmax, B, 0):+.2f} and a depth-6 agent {U_depth(6, pmax, B, 0):+.2f}")
print("   (b) With a price: mixed equilibrium in which neighbouring depths have total probability 2c/(2-B)")
def depth_equilibrium(B, c, e=1.0):
    s = 2 * c / (2 * e - B)
    if s >= 1:
        return np.array([1.0])
    for K in range(0, int(2 / s) + 4, 2):
        a = 1 - K * s / 2
        if -1e-12 <= a <= s + 1e-12:
            return np.array([a if k % 2 == 0 else s - a for k in range(K + 1)])
for B, c in [(0, .8), (0, .5), (0, .3), (0, .1), (0, .03), (0.5, .1), (1.0, .1), (1.5, .1), (1.9, .1), (1.0, .02), (1.0, .3), (0, 1.0)]:
    p = depth_equilibrium(B, c); us = np.array([U_depth(k, p, B, c) for k in range(len(p) + 4)])
    on = us[:len(p)][p > 1e-12]; mean = sum(k * x for k, x in enumerate(p))
    print(f"     B={B}, c={c}: depths 0..{len(p) - 1}, mean depth {mean:.2f}, payoff at every depth used {on.min():+.3f} to {on.max():+.3f},"
          f" best deviation {us.max():+.3f}, expected spend on depth {c * mean:.3f}, depth-0 condition c + B/2 >= 1: {c + B / 2 >= 1 - 1e-12}")
print("     example distributions:", {c: [round(float(x), 3) for x in depth_equilibrium(0, c)] for c in (0.8, 0.5, 0.4, 0.3)})
print("   (c) If the deeper player's edge is e: smallest bonus at which everyone staying at depth 0 is an equilibrium (no price, cap 6)")
for e in [1.0, 0.5, 1 / 3, 0.2]:
    for B in np.arange(0, 2.51, 0.01):
        p = np.zeros(7); p[0] = 1
        if all(U_depth(k, p, B, 0, e) <= U_depth(0, p, B, 0, e) + 1e-12 for k in range(7)):
            break
    print(f"     e={e:.2f}: B = {B:.2f}  (2e = {2 * e:.2f})")
print("   Trust game with a price c on Alice's simulation (Kovarik et al.'s model). g = Bobble's cooperation, sig = Alice's simulation probability")
for c in [0, 7, 15, 20, 21]:
    g, sig = 1 - c / 100, 5 / 6
    uSim, uBlind = 25 * g - c, 25 * g - 100 * (1 - g)
    ok = abs(uSim - uBlind) < 1e-9 and uSim >= -1e-9 and abs(25 - 150 * (1 - sig)) < 1e-9
    print(f"     c={c:>2}: Bobble defects {1 - g:.2f}, Alice simulates {sig:.3f}, Alice gets {uSim:+.2f}, Bobble +25.00, equilibrium: {ok}")
print("   Trust game with a first-actor bonus B instead (Alice gives up her half by waiting to simulate)")
for B in [0, 14, 30, 40, 42]:
    g, sig = 1 - B / 200, 5 / 6
    uSim, uBlind, uWalk = 25 * g, 25 * g - 100 * (1 - g) + B / 2, B / 2
    ok = abs(uSim - uBlind) < 1e-9 and uSim >= uWalk - 1e-9
    print(f"     B={B:>2}: Bobble defects {1 - g:.3f} (same as price c = B/2 = {B / 2:g}), Alice's net gain over walking out {uSim - uWalk:+.2f}, equilibrium: {ok}")
