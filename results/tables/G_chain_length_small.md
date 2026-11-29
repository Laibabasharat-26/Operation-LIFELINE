# Module G, experiment chain_length_small

| size | chain DP time (s) | recursion time (s) | chain DP ops | recursion ops | slowest / fastest |
|---|---|---|---|---|---|
| 4 | 0.000557 | 0.000308 | 16 | 27 | 1.81 |
| 6 | 0.000412 | 0.001006 | 50 | 243 | 2.44 |
| 8 | 0.000334 | 0.001663 | 112 | 2187 | 4.98 |
| 10 | 0.001138 | 0.011185 | 210 | 19683 | 9.83 |
| 12 | 0.001160 | 0.093675 | 352 | 177147 | 80.75 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
