# Module E, experiment search_trap49

| size | KMP time (s) | naive search time (s) | KMP ops | naive search ops | slowest / fastest |
|---|---|---|---|---|---|
| 3000 | 0.002780 | 0.001931 | 5985 | 5982 | 1.44 |
| 6000 | 0.002621 | 0.003689 | 11959 | 11956 | 1.41 |
| 12000 | 0.005170 | 0.008231 | 23928 | 23925 | 1.59 |
| 24000 | 0.010570 | 0.014789 | 47862 | 47860 | 1.40 |
| 48000 | 0.024459 | 0.031806 | 95745 | 95747 | 1.30 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
