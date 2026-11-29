# Module A, experiment n_crates

| size | greedy by ratio time (s) | knapsack DP time (s) | greedy by ratio ops | knapsack DP ops | slowest / fastest |
|---|---|---|---|---|---|
| 100 | 0.002520 | 0.007185 | 1306 | 41097 | 2.85 |
| 200 | 0.003053 | 0.023920 | 3023 | 151608 | 7.83 |
| 400 | 0.010183 | 0.123248 | 6841 | 604058 | 12.10 |
| 800 | 0.008885 | 0.408166 | 15292 | 2448827 | 45.94 |
| 1600 | 0.027136 | 1.445419 | 33766 | 9584459 | 53.27 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
