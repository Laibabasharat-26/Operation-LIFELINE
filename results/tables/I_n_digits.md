# Module I, experiment n_digits

| size | Karatsuba time (s) | schoolbook time (s) | Karatsuba ops | schoolbook ops | slowest / fastest |
|---|---|---|---|---|---|
| 1000 | 0.024913 | 0.051622 | 20353 | 62500 | 2.07 |
| 2000 | 0.071963 | 0.173452 | 61234 | 250000 | 2.41 |
| 4000 | 0.260244 | 0.718050 | 182837 | 1000000 | 2.76 |
| 8000 | 0.714383 | 3.093347 | 550822 | 4000000 | 4.33 |
| 16000 | 2.314024 | 14.349736 | 1649833 | 16000000 | 6.20 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
