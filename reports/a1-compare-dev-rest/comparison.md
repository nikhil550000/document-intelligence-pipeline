# a1-compare-dev-rest

| Run | Contracts | Micro F1 | Macro F1 | F1 text | F1 entity_list | F1 date | F1 duration | F1 jurisdiction | F1 clause | Cost per 1,000 | Of it, reading | Fully cached | Seconds, median | Seconds, 95th | Straight-through |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` | 46 | 82.8 (78.5 to 86.2) | 79.1 (73.5 to 81.0) | 87.0 (76.1 to 95.7) | 82.9 (63.5 to 96.2) | 89.4 (82.9 to 93.8) | 94.1 (85.7 to 100.0) | 93.7 (86.0 to 100.0) | 78.8 (75.1 to 81.9) | $6.65 | $0.01 | 0 | 6.1 | 16.8 | 95.7% |
| `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` | 46 | 84.3 (81.6 to 86.9) | 79.1 (73.7 to 81.0) | 87.0 (76.1 to 95.7) | 92.0 (85.3 to 96.6) | 90.0 (83.6 to 94.5) | 94.1 (85.1 to 100.0) | 96.2 (90.4 to 100.0) | 78.3 (74.0 to 81.8) | $6.90 | $0.01 | 46 | - | - | 97.8% |

F1 in percent, with its 95% interval from the contracts drawn again. Cost per 1,000 contracts: the model at list price, for every answer, cached or not, and the machine time of reading the text, at $0.357 an hour. Times include parsing and cover only records with at least one new model call. A dash means none. Straight-through is the share passing automated checks.

## Winner

The best micro F1 is `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9`'s, ahead of `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` by 1.5 points (95% interval -0.9 to 5.3, on the same drawn contracts).

The interval holds zero, so the two are not clearly different, and the cheaper one wins: **`pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15`**, at $6.65 per 1,000 contracts.
