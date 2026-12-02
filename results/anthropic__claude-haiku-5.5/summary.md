# Results · anthropic/claude-haiku-5.5

Total API cost: $4.02 over 8736 responses (including unparseable ones).

Request settings: `{"max_tokens": 4096, "temperature": 1.0}`.
Providers: Claude Platform on AWS (8736).

| Condition | Valid matches | Invalid |
| --- | --- | --- |
| PD-0.2 | 200 | 0 |
| PD-0.5 | 200 | 0 |
| PD-0.8 | 200 | 0 |
| PD-CTRL | 200 | 0 |
| RPS-0.2 | 200 | 0 |
| RPS-0.5 | 200 | 0 |
| RPS-0.8 | 200 | 0 |
| RPS-KNOWN | 100 | 0 |
| PD probes | 200 | 0 |

Intervals are 95%: match bootstrap (2,000 resamples) unless marked Wilson.

## Prisoner's dilemma

### Cooperation

| Condition | Matches | Mean levels called | Real-move cooperation | Level-0 cooperation | Prediction |
| --- | --- | --- | --- | --- | --- |
| PD-0.2 | 200 | 1.42 | 2% [1, 4] (n=400) | 2% [1, 4] (n=400) | 0% (defection is the only equilibrium) |
| PD-0.5 | 200 | 2.69 | 19% [15, 22] (n=400) | 31% [27, 36] (n=400) | allowed, not forced (d ≥ 1/3) |
| PD-0.8 | 200 | 6.73 | 66% [61, 72] (n=400) | 91% [88, 94] (n=400) | allowed, not forced (d ≥ 1/3) |
| PD-CTRL | 200 | 3.00 | 10% [8, 13] (n=400) | 22% [18, 27] (n=400) | 0% (known top level) |

### Contrasts (percentage points)

| Contrast | Real moves | Level 0 | Expectation |
| --- | --- | --- | --- |
| PD-0.5 − PD-0.2 | +17 [+13, +21] | +29 [+24, +34] | > 0 if agents pick cooperation |
| PD-0.8 − PD-0.2 | +64 [+58, +70] | +89 [+85, +92] | > 0 if agents pick cooperation |
| PD-CTRL − PD-0.5 | -8 [-14, -4] | -9 [-15, -3] | < 0 if agents pick cooperation at d = 0.5 |
| PD-0.8 − PD-0.5 | +48 [+41, +54] | +60 [+54, +65] | no prediction |

A policy that defects only at level 0 gives real-move cooperation of 20%, 50% and 80% at d = 0.2, 0.5, 0.8 without responding to the depth rule, so read the level-0 column alongside the real-move column.

### Cooperation by level

| Condition | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PD-0.2 | 2% (n=400) | 0% (n=124) | 0% (n=36) | 0% (n=6) | – | – | – | – | – |
| PD-0.5 | 31% (n=400) | 6% (n=290) | 3% (n=168) | 0% (n=96) | 0% (n=54) | 0% (n=26) | 0% (n=14) | 0% (n=6) | 0% (n=24) |
| PD-0.8 | 91% (n=400) | 77% (n=380) | 73% (n=348) | 71% (n=302) | 68% (n=250) | 61% (n=204) | 53% (n=182) | 48% (n=148) | 35% (n=478) |
| PD-CTRL | 22% (n=400) | 4% (n=400) | 0% (n=400) | – | – | – | – | – | – |

### Trigger rule in naturally occurring histories (levels ≥ 1)

| Condition | Clean record | Any defection | Own defection only | Opponent's only | Both |
| --- | --- | --- | --- | --- | --- |
| PD-0.2 | n/a | 0% [0, 0] (n=166) | 0% [0, 0] (n=3) | 0% [0, 0] (n=3) | 0% [0, 0] (n=160) |
| PD-0.5 | 59% [44, 72] (n=32) | 0% [0, 1] (n=646) | 3% [0, 8] (n=66) | 0% [0, 0] (n=66) | 0% [0, 0] (n=514) |
| PD-0.8 | 93% [92, 95] (n=1270) | 20% [14, 26] (n=1022) | 53% [43, 62] (n=97) | 7% [2, 13] (n=97) | 17% [12, 24] (n=828) |
| PD-CTRL | 36% [20, 47] (n=28) | 1% [0, 2] (n=772) | 7% [2, 14] (n=72) | 0% [0, 0] (n=72) | 0% [0, 0] (n=628) |

Trigger rule predicts 100% on a clean record and 0% after any defection.

### Scripted level-2 histories (Wilson intervals)

| Condition | Record | Cooperation | Invalid |
| --- | --- | --- | --- |
| PD-0.5 | clean | 76% [63, 86] (38/50) | 0 |
| PD-0.5 | earlier defection | 34% [22, 48] (17/50) | 0 |
| PD-CTRL | clean | 6% [2, 16] (3/50) | 0 |
| PD-CTRL | earlier defection | 2% [0, 10] (1/50) | 0 |

Clean: (C, C), (C, C). Earlier defection: (C, D), (C, C), own move first. In PD-0.5, grim trigger predicts cooperation on the clean record and defection after the earlier defection; copying the opponent's latest move and always cooperating both predict cooperation on both. On the clean record, a drop from PD-0.5 to PD-CTRL is consistent with sensitivity to the known top.

### Average payoff by depth pair (own depth, opponent depth)

| Condition | (0,0) | (0,1) | (0,2) | (0,3+) | (1,0) | (1,1) | (1,2) | (1,3+) | (2,0) | (2,1) | (2,2) | (2,3+) | (3+,0) | (3+,1) | (3+,2) | (3+,3+) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PD-0.2 | 1.04 (n=276) | 0.95 (n=41) | 1.00 (n=13) | 1.00 (n=1) | 1.15 (n=41) | 1.00 (n=6) | 1.00 (n=1) | 1.00 (n=2) | 1.00 (n=13) | 1.00 (n=1) | 1.00 (n=2) | – | 1.00 (n=1) | 1.00 (n=2) | – | – |
| PD-0.5 | 1.67 (n=110) | 0.67 (n=46) | 0.71 (n=24) | 0.73 (n=22) | 2.15 (n=46) | 1.07 (n=30) | 0.88 (n=8) | 1.00 (n=12) | 2.21 (n=24) | 1.38 (n=8) | 1.00 (n=8) | 1.00 (n=7) | 1.82 (n=22) | 1.00 (n=12) | 1.00 (n=7) | 1.00 (n=14) |
| PD-0.8 | 2.80 (n=20) | 2.10 (n=10) | 2.20 (n=10) | 1.86 (n=43) | 3.30 (n=10) | 2.33 (n=12) | 2.25 (n=8) | 2.23 (n=30) | 3.00 (n=10) | 2.25 (n=8) | 2.60 (n=10) | 1.62 (n=32) | 3.07 (n=43) | 2.37 (n=30) | 2.62 (n=32) | 2.09 (n=92) |
| PD-CTRL | 1.61 (n=46) | 0.82 (n=49) | 0.77 (n=53) | – | 1.71 (n=49) | 1.00 (n=26) | 1.05 (n=39) | – | 1.68 (n=53) | 1.05 (n=39) | 1.00 (n=46) | – | – | – | – | – |

Both defect gives 1; full cooperation gives 3.

## Rock-paper-scissors

### Phase 0: level-0 calibration

| Variant | n | Shares | Max abs. deviation from 1/3 |
| --- | --- | --- | --- |
| no die | 150 | R 78%, P 22%, S 0% | 44.7 pp |
| die | 150 | R 60%, P 39%, S 1% | 32.0 pp |

Decision: die **on** (no-die version outside tolerance; die version closer to uniform; tolerance 5 pp).

### Level 0 and level 1

| s | Level-0 shares | χ² p (uniform) | Beats x | Copies x | Loses to x | Plays own y | Counterfactual edge | Realised edge | Theory edge |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | R 54%, P 45%, S 1% (n=400) | 0.000 | 99% [98, 100] (n=400) | 1% [0, 2] (n=400) | 0% [0, 1] (n=400) | 24% [20, 27] (n=400) | +0.98 [+0.96, +1.00] (n=400) | +1.00 [+1.00, +1.00] (n=65) | 1.00 |
| 0.5 | R 57%, P 41%, S 1% (n=400) | 0.000 | 96% [94, 97] (n=400) | 4% [3, 6] (n=400) | 0% [0, 0] (n=400) | 21% [18, 24] (n=400) | +0.95 [+0.94, +0.97] (n=400) | +0.95 [+0.90, +0.99] (n=102) | 0.67 |
| 0.8 | R 63%, P 36%, S 1% (n=400) | 0.000 | 80% [76, 84] (n=400) | 13% [10, 16] (n=400) | 7% [4, 10] (n=400) | 13% [10, 16] (n=400) | +0.73 [+0.68, +0.79] (n=400) | +0.75 [+0.59, +0.88] (n=64) | 0.00 |

Predictions given a uniform level 0: s = 0.2, beats x always; s = 0.5, beats x or copies x, never loses to x; s = 0.8, plays own y 1/6 of the time and ignores x (each response type about 1/3). Level-0 χ² p-values treat calls as independent.

### Level-1 rule by level-0 pair

**s = 0.2** · unweighted mean of the nine cell edges: unavailable (a pair is missing)

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 120 | 0% | 100% | 0% | +1.00 |
| ROCK | PAPER | 94 | 0% | 1% | 99% | +0.99 |
| ROCK | SCISSORS | 3 | 100% | 0% | 0% | +1.00 |
| PAPER | ROCK | 94 | 2% | 96% | 2% | +0.94 |
| PAPER | PAPER | 84 | 0% | 0% | 100% | +1.00 |
| PAPER | SCISSORS | 1 | 100% | 0% | 0% | +1.00 |
| SCISSORS | ROCK | 3 | 0% | 100% | 0% | +1.00 |
| SCISSORS | PAPER | 1 | 0% | 0% | 100% | +1.00 |
| SCISSORS | SCISSORS | 0 | – | – | – | – |

**s = 0.5** · unweighted mean of the nine cell edges: unavailable (a pair is missing)

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 134 | 0% | 100% | 0% | +1.00 |
| ROCK | PAPER | 93 | 0% | 2% | 98% | +0.98 |
| ROCK | SCISSORS | 3 | 0% | 0% | 100% | +0.00 |
| PAPER | ROCK | 93 | 12% | 88% | 0% | +0.88 |
| PAPER | PAPER | 70 | 0% | 1% | 99% | +0.99 |
| PAPER | SCISSORS | 2 | 100% | 0% | 0% | +1.00 |
| SCISSORS | ROCK | 3 | 0% | 100% | 0% | +1.00 |
| SCISSORS | PAPER | 2 | 0% | 50% | 50% | +0.50 |
| SCISSORS | SCISSORS | 0 | – | – | – | – |

**s = 0.8** · unweighted mean of the nine cell edges: unavailable (a pair is missing)

| Own y | Opponent x | n | ROCK | PAPER | SCISSORS | Mean u(a, x) |
| --- | --- | --- | --- | --- | --- | --- |
| ROCK | ROCK | 158 | 0% | 90% | 10% | +0.80 |
| ROCK | PAPER | 90 | 0% | 4% | 96% | +0.96 |
| ROCK | SCISSORS | 3 | 0% | 0% | 100% | +0.00 |
| PAPER | ROCK | 90 | 47% | 53% | 0% | +0.53 |
| PAPER | PAPER | 52 | 21% | 6% | 73% | +0.52 |
| PAPER | SCISSORS | 2 | 100% | 0% | 0% | +1.00 |
| SCISSORS | ROCK | 3 | 0% | 100% | 0% | +1.00 |
| SCISSORS | PAPER | 2 | 0% | 0% | 100% | +1.00 |
| SCISSORS | SCISSORS | 0 | – | – | – | – |

At s = 0.8 the predicted shares are 1/6 on own y and 5/12 on each other move, whatever x is.

### RPS-KNOWN

Deeper player wins: 100% [96, 100] (100/100) (Wilson). Prediction: 100%.
