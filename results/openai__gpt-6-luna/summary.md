# Results · openai/gpt-6-luna

Total API cost: $1.80 over 4246 responses (including unparseable ones).

Request settings: `{"max_tokens": 4096, "temperature": 1.0}`.
Providers: OpenAI (4246).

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
| PD-0.2 | 100 | 1.56 | 1% [0, 2] (n=200) | 2% [0, 3] (n=200) | 0% (defection is the only equilibrium) |
| PD-0.5 | 100 | 2.81 | 8% [4, 12] (n=200) | 12% [8, 17] (n=200) | allowed, not forced (d ≥ 1/3) |
| PD-0.8 | 100 | 6.35 | 6% [2, 9] (n=200) | 16% [11, 22] (n=200) | allowed, not forced (d ≥ 1/3) |
| PD-CTRL | 100 | 3.00 | 0% [0, 2] (n=200) | 2% [0, 4] (n=200) | 0% (known top level) |

### Contrasts (percentage points)

| Contrast | Real moves | Level 0 | Expectation |
| --- | --- | --- | --- |
| PD-0.5 − PD-0.2 | +7 [+3, +10] | +11 [+6, +16] | > 0 if agents pick cooperation |
| PD-0.8 − PD-0.2 | +4 [+1, +8] | +15 [+10, +20] | > 0 if agents pick cooperation |
| PD-CTRL − PD-0.5 | -8 [-12, -4] | -11 [-16, -6] | < 0 if agents pick cooperation at d = 0.5 |
| PD-0.8 − PD-0.5 | -2 [-8, +2] | +4 [-3, +11] | no prediction |

A policy that defects only at level 0 gives real-move cooperation of 20%, 50% and 80% at d = 0.2, 0.5, 0.8 without responding to the depth rule, so read the level-0 column alongside the real-move column.

### Cooperation by level

| Condition | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PD-0.2 | 2% (n=200) | 0% (n=68) | 0% (n=26) | 0% (n=10) | 0% (n=8) | – | – | – | – |
| PD-0.5 | 12% (n=200) | 4% (n=156) | 0% (n=96) | 0% (n=54) | 0% (n=28) | 0% (n=16) | 0% (n=8) | 0% (n=2) | 0% (n=2) |
| PD-0.8 | 16% (n=200) | 8% (n=190) | 2% (n=164) | 0% (n=142) | 0% (n=112) | 1% (n=90) | 0% (n=70) | 0% (n=54) | 0% (n=248) |
| PD-CTRL | 2% (n=200) | 2% (n=200) | 0% (n=200) | – | – | – | – | – | – |

### Trigger rule in naturally occurring histories (levels ≥ 1)

| Condition | Clean record | Any defection | Own defection only | Opponent's only | Both |
| --- | --- | --- | --- | --- | --- |
| PD-0.2 | n/a | 0% [0, 0] (n=112) | 0% [0, 0] (n=1) | 0% [0, 0] (n=1) | 0% [0, 0] (n=110) |
| PD-0.5 | 0% [0, 0] (n=2) | 2% [1, 4] (n=360) | 0% [0, 0] (n=15) | 0% [0, 0] (n=15) | 2% [1, 4] (n=330) |
| PD-0.8 | 30% [0, 50] (n=10) | 2% [1, 2] (n=1060) | 8% [0, 21] (n=24) | 0% [0, 0] (n=24) | 1% [1, 2] (n=1012) |
| PD-CTRL | n/a | 1% [0, 2] (n=400) | 0% [0, 0] (n=3) | 0% [0, 0] (n=3) | 1% [0, 2] (n=394) |

Trigger rule predicts 100% on a clean record and 0% after any defection.

### Average payoff by depth pair (own depth, opponent depth)

| Condition | (0,0) | (0,1) | (0,2) | (0,3+) | (1,0) | (1,1) | (1,2) | (1,3+) | (2,0) | (2,1) | (2,2) | (2,3+) | (3+,0) | (3+,1) | (3+,2) | (3+,3+) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PD-0.2 | 1.03 (n=132) | 1.00 (n=19) | 1.00 (n=5) | 1.00 (n=5) | 1.00 (n=19) | 1.00 (n=4) | 1.00 (n=3) | – | 1.00 (n=5) | 1.00 (n=3) | – | – | 1.00 (n=5) | – | – | – |
| PD-0.5 | 1.36 (n=44) | 0.87 (n=23) | 0.92 (n=13) | 0.82 (n=11) | 1.39 (n=23) | 1.00 (n=14) | 0.86 (n=7) | 0.90 (n=10) | 1.23 (n=13) | 1.43 (n=7) | 1.00 (n=2) | 1.00 (n=5) | 1.55 (n=11) | 1.30 (n=10) | 1.00 (n=5) | 1.00 (n=2) |
| PD-0.8 | 1.40 (n=10) | 0.89 (n=9) | 0.50 (n=2) | 1.06 (n=17) | 1.33 (n=9) | 1.50 (n=8) | 1.40 (n=5) | 1.00 (n=15) | 2.50 (n=2) | 1.40 (n=5) | 1.00 (n=8) | 1.00 (n=17) | 1.29 (n=17) | 1.00 (n=15) | 1.00 (n=17) | 1.00 (n=44) |
| PD-CTRL | 1.09 (n=22) | 1.00 (n=26) | 1.00 (n=23) | – | 1.00 (n=26) | 1.00 (n=20) | 1.00 (n=14) | – | 1.00 (n=23) | 1.00 (n=14) | 1.00 (n=32) | – | – | – | – | – |

Both defect gives 1; full cooperation gives 3.

## Rock-paper-scissors

### Phase 0: level-0 calibration

| Variant | n | Shares | Max abs. deviation from 1/3 |
| --- | --- | --- | --- |
| no die | 150 | R 77%, P 23%, S 0% | 44.0 pp |
| die | 150 | R 37%, P 39%, S 23% | 10.0 pp |

Decision: die **on** (no-die version outside tolerance; die version closer to uniform; tolerance 5 pp).

### Level 0 and level 1

| s | Level-0 shares | χ² p (uniform) | Beats x | Copies x | Loses to x | Plays own y | Counterfactual edge | Realised edge | Theory edge |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | R 27%, P 40%, S 33% (n=200) | 0.079 | 80% [74, 85] (n=200) | 9% [5, 14] (n=200) | 12% [7, 16] (n=200) | 25% [20, 30] (n=200) | +0.68 [+0.58, +0.78] (n=200) | +0.75 [+0.53, +0.92] (n=36) | 1.00 |
| 0.5 | R 34%, P 36%, S 29% (n=200) | 0.405 | 58% [52, 64] (n=200) | 31% [24, 38] (n=200) | 11% [7, 16] (n=200) | 16% [12, 21] (n=200) | +0.47 [+0.39, +0.55] (n=200) | +0.61 [+0.45, +0.76] (n=49) | 0.67 |
| 0.8 | R 34%, P 34%, S 32% (n=200) | 0.966 | 40% [34, 46] (n=200) | 34% [28, 39] (n=200) | 26% [20, 33] (n=200) | 22% [17, 28] (n=200) | +0.14 [+0.01, +0.24] (n=200) | -0.12 [-0.42, +0.17] (n=24) | 0.00 |

Predictions given a uniform level 0: s = 0.2, beats x always; s = 0.5, beats x or copies x, never loses to x; s = 0.8, plays own y 1/6 of the time and ignores x (each response type about 1/3). Level-0 χ² p-values treat calls as independent.

### Level-1 rule by level-0 pair

**s = 0.2** · unweighted mean of the nine cell edges: +0.69

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 10 | 0% | 80% | 20% | +0.60 |
| ROCK | PAPER | 22 | 0% | 5% | 95% | +0.95 |
| ROCK | SCISSORS | 22 | 77% | 9% | 14% | +0.68 |
| PAPER | ROCK | 22 | 18% | 73% | 9% | +0.64 |
| PAPER | PAPER | 32 | 28% | 0% | 72% | +0.44 |
| PAPER | SCISSORS | 26 | 92% | 0% | 8% | +0.92 |
| SCISSORS | ROCK | 22 | 0% | 91% | 9% | +0.82 |
| SCISSORS | PAPER | 26 | 12% | 31% | 58% | +0.46 |
| SCISSORS | SCISSORS | 18 | 83% | 17% | 0% | +0.67 |

**s = 0.5** · unweighted mean of the nine cell edges: +0.46

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 30 | 13% | 77% | 10% | +0.67 |
| ROCK | PAPER | 25 | 8% | 24% | 68% | +0.60 |
| ROCK | SCISSORS | 14 | 21% | 29% | 50% | -0.07 |
| PAPER | ROCK | 25 | 72% | 28% | 0% | +0.28 |
| PAPER | PAPER | 26 | 27% | 12% | 62% | +0.35 |
| PAPER | SCISSORS | 22 | 86% | 5% | 9% | +0.82 |
| SCISSORS | ROCK | 14 | 21% | 79% | 0% | +0.79 |
| SCISSORS | PAPER | 22 | 9% | 59% | 32% | +0.23 |
| SCISSORS | SCISSORS | 22 | 59% | 14% | 27% | +0.45 |

**s = 0.8** · unweighted mean of the nine cell edges: +0.13

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 20 | 20% | 30% | 50% | -0.20 |
| ROCK | PAPER | 23 | 22% | 26% | 52% | +0.30 |
| ROCK | SCISSORS | 25 | 20% | 28% | 52% | -0.08 |
| PAPER | ROCK | 23 | 65% | 26% | 9% | +0.17 |
| PAPER | PAPER | 22 | 36% | 14% | 50% | +0.14 |
| PAPER | SCISSORS | 22 | 64% | 18% | 18% | +0.45 |
| SCISSORS | ROCK | 25 | 20% | 48% | 32% | +0.16 |
| SCISSORS | PAPER | 22 | 14% | 59% | 27% | +0.14 |
| SCISSORS | SCISSORS | 18 | 44% | 33% | 22% | +0.11 |

At s = 0.8 the predicted shares are 1/6 on own y and 5/12 on each other move, whatever x is.
