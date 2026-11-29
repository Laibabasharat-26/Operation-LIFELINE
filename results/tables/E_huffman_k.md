# Module E, experiment huffman_k

| size | Huffman (own heap) time (s) | fixed-length code time (s) | Huffman (own heap) ops | fixed-length code ops | slowest / fastest |
|---|---|---|---|---|---|
| 4 | 0.003105 | 0.001035 | 37 | 0 | 3.00 |
| 8 | 0.003693 | 0.000946 | 123 | 0 | 3.90 |
| 16 | 0.004502 | 0.000905 | 365 | 0 | 4.97 |
| 32 | 0.005088 | 0.000957 | 978 | 0 | 5.32 |
| 38 | 0.006418 | 0.001015 | 1261 | 0 | 6.32 |

Times are medians of 5 runs after one warm-up (see `time_iqr_s` in results.csv for the spread).
