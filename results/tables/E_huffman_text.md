# Module E, experiment huffman_text

| size | Huffman (own heap) time (s) | fixed-length code time (s) | Huffman (own heap) ops | fixed-length code ops | slowest / fastest |
|---|---|---|---|---|---|
| 2000 | 0.002090 | 0.000690 | 1280 | 0 | 3.03 |
| 4000 | 0.001658 | 0.000592 | 1265 | 0 | 2.80 |
| 8000 | 0.002760 | 0.000728 | 1253 | 0 | 3.79 |
| 16000 | 0.004306 | 0.000886 | 1269 | 0 | 4.86 |
| 32000 | 0.007141 | 0.003156 | 1270 | 0 | 2.26 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
