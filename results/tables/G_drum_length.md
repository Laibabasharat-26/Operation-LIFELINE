# Module G, experiment drum_length

| size | drum DP time (s) | greedy by price per length time (s) | drum DP ops | greedy by price per length ops | slowest / fastest |
|---|---|---|---|---|---|
| 114 | 0.001445 | 0.018409 | 6669 | 69882 | 12.74 |
| 229 | 0.004239 | 0.020346 | 26564 | 141603 | 4.80 |
| 459 | 0.019875 | 0.045160 | 106029 | 281367 | 2.27 |
| 919 | 0.069503 | 0.071017 | 423659 | 564573 | 1.02 |
| 1839 | 0.221100 | 0.151332 | 1693719 | 1127307 | 1.46 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
