# Module I, experiment n_sites

| size | brute force time (s) | divide and conquer time (s) | brute force ops | divide and conquer ops | slowest / fastest |
|---|---|---|---|---|---|
| 100 | 0.011889 | 0.003327 | 4950 | 1451 | 3.57 |
| 200 | 0.042536 | 0.006193 | 19900 | 3276 | 6.87 |
| 400 | 0.171418 | 0.013695 | 79800 | 8179 | 12.52 |
| 800 | 0.706897 | 0.045036 | 319600 | 20507 | 15.70 |
| 1600 | 2.867820 | 0.068360 | 1279200 | 45868 | 41.95 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
