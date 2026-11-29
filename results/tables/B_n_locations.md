# Module B, experiment n_locations

| size | BFS only time (s) | Bellman-Ford time (s) | Dijkstra + BFS (own heap) time (s) | BFS only ops | Bellman-Ford ops | Dijkstra + BFS (own heap) ops | slowest / fastest |
|---|---|---|---|---|---|---|---|
| 250 | 0.002606 | 0.006073 | 0.007204 | 1348 | 2452 | 7985 | 2.76 |
| 500 | 0.004554 | 0.013996 | 0.016936 | 2696 | 12050 | 18336 | 3.72 |
| 1000 | 0.012423 | 0.020594 | 0.024370 | 5392 | 17938 | 40395 | 1.96 |
| 2000 | 0.015244 | 0.031447 | 0.053595 | 10798 | 33281 | 89550 | 3.52 |
| 4000 | 0.053938 | 0.091823 | 0.111120 | 21596 | 89843 | 196452 | 2.06 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
