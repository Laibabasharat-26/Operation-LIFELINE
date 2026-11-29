# Module C, experiment n_windows_small

| size | brute force time (s) | greedy finish + weighted DP time (s) | brute force ops | greedy finish + weighted DP ops | slowest / fastest |
|---|---|---|---|---|---|
| 8 | 0.002203 | 0.001143 | 399 | 108 | 1.93 |
| 10 | 0.005640 | 0.001058 | 1263 | 153 | 5.33 |
| 12 | 0.011462 | 0.001240 | 2927 | 199 | 9.24 |
| 14 | 0.028758 | 0.001424 | 6767 | 240 | 20.20 |
| 16 | 0.069681 | 0.001477 | 17519 | 290 | 47.18 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
