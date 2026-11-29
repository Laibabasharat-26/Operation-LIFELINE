# Module E, experiment text_length

| size | KMP time (s) | naive search time (s) | KMP ops | naive search ops | slowest / fastest |
|---|---|---|---|---|---|
| 5000 | 0.008066 | 0.008116 | 31318 | 31318 | 1.01 |
| 10000 | 0.014333 | 0.018548 | 62469 | 62714 | 1.29 |
| 20000 | 0.053134 | 0.058074 | 124797 | 125525 | 1.09 |
| 40000 | 0.082670 | 0.123377 | 250225 | 251856 | 1.49 |
| 80000 | 0.199912 | 0.239405 | 500636 | 504054 | 1.20 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
