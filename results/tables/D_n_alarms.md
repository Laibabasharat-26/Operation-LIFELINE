# Module D, experiment n_alarms

| size | binary heap time (s) | linear scan time (s) | binary heap ops | linear scan ops | slowest / fastest |
|---|---|---|---|---|---|
| 250 | 0.003283 | 0.005179 | 10175 | 19708 | 1.58 |
| 500 | 0.006801 | 0.014552 | 23602 | 73775 | 2.14 |
| 1000 | 0.013874 | 0.052572 | 54134 | 280665 | 3.79 |
| 2000 | 0.034886 | 0.337487 | 122152 | 1014089 | 9.67 |
| 4000 | 0.071263 | 1.068071 | 270997 | 3601938 | 14.99 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
