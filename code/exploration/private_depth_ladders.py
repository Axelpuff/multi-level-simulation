"""
Exploratory runs: private recursion depth with three or more depth levels (rock-paper-scissors).

These are NOT clean results. With three or more symmetric private levels the stage games have
several optimal strategies, and how the surplus splits across depth types depends on which one
is selected (see result 2(c) in ../../docs/model-and-results.md). Two selection rules are compared:
  closest-to-uniform   the optimal stage strategy nearest the uniform mixture
  vertex               whichever vertex the LP solver returns

"edge" is player 1's expected RPS payoff (+1 win, -1 loss) conditional on being the deeper
player. "per level" is the same for player 1 at depth k against shallower opponents.

Run:  python3 private_depth_ladders.py [max_K]      (default max_K = 6; about 6 minutes, nearly all of it
      in the geometric-prior section, where few game states coincide)
"""
import sys
import time

import numpy as np

from core import ladder

np.set_printoptions(precision=3, suppress=True)
max_K = int(sys.argv[1]) if len(sys.argv) > 1 else 6

print("Uniform prior over K private depth levels, symmetric players")
for K in range(2, max_K + 1):
    p = [1 / K] * K
    t = time.time()
    rc = ladder(p, p, canon=True)
    rv = ladder(p, p, canon=False)
    print(f"  K={K}: edge {rc['edge1']:.4f} (closest-to-uniform) | {rv['edge1']:.4f} (vertex)"
          f" | per level, closest-to-uniform: {np.array(rc['per_rung1'][1:])}"
          f" | game value {rc['value']:+.6f} | {time.time() - t:.1f}s")

print("\nGeometric prior truncated to 5 levels, p(k) proportional to (1 - eps)^k, closest-to-uniform selection")
for eps in [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]:
    p = np.array([(1 - eps) ** k for k in range(5)])
    p = list(p / p.sum())
    r = ladder(p, p, canon=True)
    print(f"  eps={eps:.1f}: edge {r['edge1']:.4f} | per level: {np.array(r['per_rung1'][1:])} | game value {r['value']:+.6f}")
