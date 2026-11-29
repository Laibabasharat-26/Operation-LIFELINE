# Module C, experiment n_windows

| size | greedy by value time (s) | greedy finish + weighted DP time (s) | greedy by value ops | greedy finish + weighted DP ops | slowest / fastest |
|---|---|---|---|---|---|
| 100 | 0.003333 | 0.004204 | 2251 | 3131 | 1.26 |
| 200 | 0.005385 | 0.008092 | 4989 | 7267 | 1.50 |
| 400 | 0.011315 | 0.015553 | 11727 | 15965 | 1.37 |
| 800 | 0.023854 | 0.034528 | 26592 | 35476 | 1.45 |
| 1600 | 0.061217 | 0.075899 | 83146 | 77697 | 1.24 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
