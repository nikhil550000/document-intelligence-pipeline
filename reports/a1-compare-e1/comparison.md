# a1-compare-e1

| Run | Contracts | Micro F1 | Macro F1 | F1 text | F1 entity_list | F1 date | F1 duration | F1 jurisdiction | F1 clause | Cost per 1,000 | Of it, reading | Fully cached | Seconds, median | Seconds, 95th | Straight-through |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` | 50 | 83.8 (80.9 to 86.3) | 76.3 (68.6 to 81.5) | 92.0 (84.0 to 98.0) | 88.8 (79.0 to 94.7) | 88.0 (83.7 to 92.1) | 90.2 (78.3 to 98.2) | 95.6 (88.9 to 100.0) | 77.4 (73.2 to 80.9) | $6.61 | $0.01 | 50 | - | - | 100.0% |
| `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` | 50 | 84.3 (81.5 to 86.8) | 77.6 (70.7 to 82.4) | 94.0 (88.0 to 100.0) | 87.5 (77.4 to 94.2) | 88.6 (84.2 to 92.1) | 90.2 (78.3 to 98.2) | 95.6 (88.9 to 100.0) | 78.5 (74.0 to 81.8) | $6.74 | $0.01 | 0 | 5.8 | 9.2 | 100.0% |
| `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` | 50 | 84.7 (81.8 to 87.1) | 76.3 (69.4 to 80.7) | 92.0 (84.0 to 100.0) | 88.4 (78.4 to 94.6) | 88.3 (83.9 to 92.3) | 88.5 (75.7 to 97.4) | 95.6 (88.9 to 100.0) | 79.3 (75.0 to 82.8) | $6.83 | $0.01 | 0 | 5.6 | 9.0 | 100.0% |

F1 in percent, with its 95% interval from the contracts drawn again. Cost per 1,000 contracts: the model at list price, for every answer, cached or not, and the machine time of reading the text, at $0.357 an hour. Times include parsing and cover only records with at least one new model call. A dash means none. Straight-through is the share passing automated checks.

## Winner

The best micro F1 is `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4`'s, ahead of `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` by 0.4 points (95% interval -0.7 to 1.4, on the same drawn contracts).

The interval holds zero, so the two are not clearly different, and the cheaper one wins: **`pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c`**, at $6.74 per 1,000 contracts.
