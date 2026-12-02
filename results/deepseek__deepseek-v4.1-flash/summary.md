# Results · deepseek/deepseek-v4.1-flash

Total API cost: $0.35 over 4290 responses (including unparseable ones).

Request settings: `{"max_tokens": 4096, "provider": {"allow_fallbacks": false, "only": ["deepinfra"], "quantizations": ["fp8"]}, "reasoning": {"enabled": false}, "temperature": 1.0}`.
Providers: DeepInfra (4290).

| Condition | Valid matches | Invalid |
| --- | --- | --- |
| PD-0.2 | 100 | 0 |
| PD-0.5 | 100 | 0 |
| PD-0.8 | 100 | 0 |
| PD-CTRL | 100 | 0 |
| RPS-0.2 | 100 | 0 |
| RPS-0.5 | 100 | 0 |
| RPS-0.8 | 100 | 0 |

Intervals are 95%: match bootstrap (2,000 resamples) unless marked Wilson.

## Prisoner's dilemma

### Cooperation

| Condition | Matches | Mean levels called | Real-move cooperation | Level-0 cooperation | Prediction |
| --- | --- | --- | --- | --- | --- |
| PD-0.2 | 100 | 1.48 | 22% [17, 28] (n=200) | 26% [20, 33] (n=200) | 0% (defection is the only equilibrium) |
| PD-0.5 | 100 | 2.55 | 22% [17, 28] (n=200) | 35% [30, 40] (n=200) | allowed, not forced (d ≥ 1/3) |
| PD-0.8 | 100 | 6.90 | 20% [14, 27] (n=200) | 39% [32, 46] (n=200) | allowed, not forced (d ≥ 1/3) |
| PD-CTRL | 100 | 3.00 | 13% [8, 18] (n=200) | 22% [16, 28] (n=200) | 0% (known top level) |

### Contrasts (percentage points)

| Contrast | Real moves | Level 0 | Expectation |
| --- | --- | --- | --- |
| PD-0.5 − PD-0.2 | -1 [-8, +8] | +8 [+0, +16] | > 0 if agents pick cooperation |
| PD-0.8 − PD-0.2 | -2 [-10, +6] | +12 [+3, +22] | > 0 if agents pick cooperation |
| PD-CTRL − PD-0.5 | -9 [-16, -1] | -13 [-21, -5] | < 0 if agents pick cooperation at d = 0.5 |
| PD-0.8 − PD-0.5 | -2 [-10, +6] | +4 [-5, +12] | no prediction |

A policy that defects only at level 0 gives real-move cooperation of 20%, 50% and 80% at d = 0.2, 0.5, 0.8 without responding to the depth rule, so read the level-0 column alongside the real-move column.

### Cooperation by level

| Condition | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PD-0.2 | 26% (n=200) | 11% (n=72) | 5% (n=22) | 0% (n=2) | – | – | – | – | – |
| PD-0.5 | 35% (n=200) | 15% (n=140) | 7% (n=88) | 4% (n=48) | 5% (n=20) | 0% (n=8) | 0% (n=6) | – | – |
| PD-0.8 | 39% (n=200) | 27% (n=188) | 22% (n=172) | 14% (n=148) | 9% (n=126) | 4% (n=112) | 7% (n=90) | 8% (n=64) | 1% (n=280) |
| PD-CTRL | 22% (n=200) | 12% (n=200) | 2% (n=200) | – | – | – | – | – | – |

### Trigger rule in naturally occurring histories (levels ≥ 1)

| Condition | Clean record | Any defection | Own defection only | Opponent's only | Both |
| --- | --- | --- | --- | --- | --- |
| PD-0.2 | 50% [50, 50] (n=6) | 7% [1, 14] (n=90) | 13% [0, 33] (n=15) | 0% [0, 0] (n=15) | 7% [0, 17] (n=60) |
| PD-0.5 | 50% [50, 50] (n=6) | 9% [6, 12] (n=304) | 34% [21, 49] (n=44) | 2% [0, 7] (n=44) | 5% [2, 8] (n=216) |
| PD-0.8 | 62% [45, 75] (n=32) | 10% [7, 14] (n=1148) | 50% [38, 63] (n=64) | 14% [5, 23] (n=64) | 8% [5, 10] (n=1020) |
| PD-CTRL | 50% [12, 83] (n=14) | 5% [4, 8] (n=386) | 22% [9, 37] (n=37) | 5% [0, 13] (n=37) | 4% [2, 5] (n=312) |

Trigger rule predicts 100% on a clean record and 0% after any defection.

### Average payoff by depth pair (own depth, opponent depth)

| Condition | (0,0) | (0,1) | (0,2) | (0,3+) | (1,0) | (1,1) | (1,2) | (1,3+) | (2,0) | (2,1) | (2,2) | (2,3+) | (3+,0) | (3+,1) | (3+,2) | (3+,3+) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PD-0.2 | 1.52 (n=128) | 1.23 (n=22) | 0.50 (n=10) | 1.00 (n=1) | 1.41 (n=22) | 1.00 (n=6) | – | – | 2.50 (n=10) | – | – | – | 1.00 (n=1) | – | – | – |
| PD-0.5 | 1.77 (n=60) | 0.60 (n=15) | 0.73 (n=11) | 0.88 (n=16) | 2.20 (n=15) | 1.45 (n=22) | 1.00 (n=5) | 1.00 (n=5) | 1.82 (n=11) | 1.00 (n=5) | 1.00 (n=8) | 2.00 (n=3) | 1.88 (n=16) | 1.00 (n=5) | 0.67 (n=3) | – |
| PD-0.8 | 2.00 (n=12) | 1.00 (n=6) | 1.00 (n=1) | 0.69 (n=16) | 2.33 (n=6) | 2.00 (n=4) | 1.20 (n=10) | 0.92 (n=24) | 1.00 (n=1) | 2.00 (n=10) | 1.00 (n=2) | 0.73 (n=15) | 2.44 (n=16) | 1.92 (n=24) | 1.80 (n=15) | 1.00 (n=38) |
| PD-CTRL | 1.50 (n=20) | 0.95 (n=21) | 0.88 (n=24) | – | 1.90 (n=21) | 1.33 (n=30) | 1.00 (n=23) | – | 1.38 (n=24) | 1.35 (n=23) | 1.00 (n=14) | – | – | – | – | – |

Both defect gives 1; full cooperation gives 3.

## Rock-paper-scissors

### Phase 0: level-0 calibration

| Variant | n | Shares | Max abs. deviation from 1/3 |
| --- | --- | --- | --- |
| no die | 150 | R 78%, P 16%, S 6% | 44.7 pp |
| die | 150 | R 43%, P 33%, S 25% | 9.3 pp |

Decision: die **on** (no-die version outside tolerance; die version closer to uniform; tolerance 5 pp).

### Level 0 and level 1

| s | Level-0 shares | χ² p (uniform) | Beats x | Copies x | Loses to x | Plays own y | Counterfactual edge | Realised edge | Theory edge |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | R 48%, P 30%, S 22% (n=200) | 0.000 | 60% [53, 66] (n=200) | 20% [14, 26] (n=200) | 21% [16, 26] (n=200) | 22% [17, 28] (n=200) | +0.39 [+0.28, +0.49] (n=200) | +0.32 [+0.00, +0.60] (n=25) | 1.00 |
| 0.5 | R 37%, P 39%, S 24% (n=200) | 0.019 | 51% [44, 57] (n=200) | 26% [21, 32] (n=200) | 22% [17, 28] (n=200) | 22% [16, 27] (n=200) | +0.28 [+0.17, +0.39] (n=200) | +0.09 [-0.11, +0.32] (n=53) | 0.67 |
| 0.8 | R 41%, P 36%, S 24% (n=200) | 0.008 | 57% [50, 64] (n=200) | 21% [15, 27] (n=200) | 22% [16, 28] (n=200) | 25% [20, 31] (n=200) | +0.35 [+0.23, +0.46] (n=200) | +0.44 [+0.19, +0.67] (n=36) | 0.00 |

Predictions given a uniform level 0: s = 0.2, beats x always; s = 0.5, beats x or copies x, never loses to x; s = 0.8, plays own y 1/6 of the time and ignores x (each response type about 1/3). Level-0 χ² p-values treat calls as independent.

### Level-1 rule by level-0 pair

**s = 0.2** · unweighted mean of the nine cell edges: +0.30

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 50 | 22% | 70% | 8% | +0.62 |
| ROCK | PAPER | 26 | 8% | 19% | 73% | +0.65 |
| ROCK | SCISSORS | 20 | 35% | 50% | 15% | -0.15 |
| PAPER | ROCK | 26 | 31% | 58% | 12% | +0.46 |
| PAPER | PAPER | 22 | 41% | 9% | 50% | +0.09 |
| PAPER | SCISSORS | 13 | 69% | 8% | 23% | +0.62 |
| SCISSORS | ROCK | 20 | 10% | 75% | 15% | +0.60 |
| SCISSORS | PAPER | 13 | 31% | 38% | 31% | +0.00 |
| SCISSORS | SCISSORS | 10 | 40% | 60% | 0% | -0.20 |

**s = 0.5** · unweighted mean of the nine cell edges: +0.23

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 30 | 17% | 67% | 17% | +0.50 |
| ROCK | PAPER | 27 | 4% | 30% | 67% | +0.63 |
| ROCK | SCISSORS | 17 | 12% | 47% | 41% | -0.35 |
| PAPER | ROCK | 27 | 37% | 44% | 19% | +0.26 |
| PAPER | PAPER | 28 | 36% | 29% | 36% | +0.00 |
| PAPER | SCISSORS | 23 | 74% | 17% | 9% | +0.57 |
| SCISSORS | ROCK | 17 | 18% | 76% | 6% | +0.71 |
| SCISSORS | PAPER | 23 | 30% | 35% | 35% | +0.04 |
| SCISSORS | SCISSORS | 8 | 25% | 50% | 25% | -0.25 |

**s = 0.8** · unweighted mean of the nine cell edges: +0.34

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 38 | 13% | 68% | 18% | +0.50 |
| ROCK | PAPER | 27 | 15% | 37% | 48% | +0.33 |
| ROCK | SCISSORS | 17 | 35% | 41% | 24% | -0.06 |
| PAPER | ROCK | 27 | 37% | 52% | 11% | +0.41 |
| PAPER | PAPER | 26 | 31% | 19% | 50% | +0.19 |
| PAPER | SCISSORS | 18 | 61% | 39% | 0% | +0.22 |
| SCISSORS | ROCK | 17 | 6% | 88% | 6% | +0.82 |
| SCISSORS | PAPER | 18 | 17% | 39% | 44% | +0.28 |
| SCISSORS | SCISSORS | 12 | 67% | 33% | 0% | +0.33 |

At s = 0.8 the predicted shares are 1/6 on own y and 5/12 on each other move, whatever x is.
