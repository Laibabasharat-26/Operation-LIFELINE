# Module G, experiment chain_length

| size | chain DP time (s) | left-to-right time (s) | chain DP ops | left-to-right ops | slowest / fastest |
|---|---|---|---|---|---|
| 25 | 0.001382 | 0.001498 | 2900 | 24 | 1.08 |
| 50 | 0.008580 | 0.001054 | 22050 | 49 | 8.14 |
| 100 | 0.037495 | 0.000467 | 171600 | 99 | 80.29 |
| 200 | 0.282904 | 0.000972 | 1353200 | 199 | 291.05 |
| 400 | 2.361607 | 0.001065 | 10746400 | 399 | 2217.47 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
