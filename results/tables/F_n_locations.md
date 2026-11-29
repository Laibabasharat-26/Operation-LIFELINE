# Module F, experiment n_locations

| size | Kruskal time (s) | Prim (own heap) time (s) | Kruskal ops | Prim (own heap) ops | slowest / fastest |
|---|---|---|---|---|---|
| 250 | 0.017301 | 0.022431 | 5532 | 9344 | 1.30 |
| 500 | 0.060353 | 0.054824 | 12305 | 22049 | 1.10 |
| 1000 | 0.164332 | 0.130878 | 27025 | 50853 | 1.26 |
| 2000 | 0.303973 | 0.215283 | 58966 | 115181 | 1.41 |
| 4000 | 0.718036 | 0.531540 | 127725 | 257038 | 1.35 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
