# e1-scanned

| Run | Contracts | Micro F1 | Macro F1 | F1 text | F1 entity_list | F1 date | F1 duration | F1 jurisdiction | F1 clause | Cost per 1,000 | Of it, reading | Fully cached | Seconds, median | Seconds, 95th | Straight-through |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `docling-deepseek-flash-e1-scanned-01a24b62-f898-796e-94da-40d2a9721030` | 50 | 80.4 (76.9 to 83.2) | 72.7 (65.6 to 77.3) | 83.3 (71.7 to 92.8) | 85.3 (75.1 to 91.9) | 76.4 (67.5 to 84.2) | 83.3 (71.1 to 92.6) | 92.0 (83.9 to 98.8) | 77.0 (72.3 to 80.7) | $35.52 | $29.82 | 5 | 181.0 | 1155.9 | 96.0% |
| `pdfium-deepseek-flash-e1-scanned-01a24b83-6163-7095-b60b-c5fd3e536a9c` | 50 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | $0.00 | $0.00 | 0 | - | - | 0.0% |
| `direct-deepseek-flash-e1-scanned-01a24b67-8564-7834-a204-2b0fbe31d9cd` | 50 | 80.1 (75.3 to 83.9) | 69.8 (60.1 to 76.2) | 89.8 (80.8 to 97.0) | 85.0 (75.1 to 91.1) | 85.3 (78.3 to 90.5) | 82.4 (66.7 to 92.9) | 93.2 (85.4 to 98.9) | 73.0 (66.4 to 78.4) | $6.86 | $0.00 | 4 | 13.0 | 31.5 | 38.0% |

F1 in percent, with its 95% interval from the contracts drawn again. Cost per 1,000 contracts: the model at list price, for every answer, cached or not, and the machine time of reading the text, at $0.357 an hour. Times include parsing and cover only records with at least one new model call. A dash means none. Straight-through is the share passing automated checks.

## Winner

The best micro F1 is `docling-deepseek-flash-e1-scanned-01a24b62-f898-796e-94da-40d2a9721030`'s, ahead of `direct-deepseek-flash-e1-scanned-01a24b67-8564-7834-a204-2b0fbe31d9cd` by 0.3 points (95% interval -3.4 to 4.9, on the same drawn contracts).

The interval holds zero, so the two are not clearly different, and the cheaper one wins: **`direct-deepseek-flash-e1-scanned-01a24b67-8564-7834-a204-2b0fbe31d9cd`**, at $6.86 per 1,000 contracts.
