# m8-split-dev

| Run | Contracts | Micro F1 | Macro F1 | F1 text | F1 entity_list | F1 date | F1 duration | F1 jurisdiction | F1 clause | Cost per 1,000 | Of it, reading | Fully cached | Seconds, median | Seconds, 95th | Straight-through |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-long-01a25403-3733-7fb2-ae3c-5a0bef22c371` | 70 | 84.0 (81.7 to 86.0) | 78.3 (72.6 to 81.2) | 87.1 (78.6 to 94.3) | 89.7 (82.1 to 94.6) | 89.1 (84.8 to 92.6) | 91.4 (83.3 to 97.1) | 97.1 (92.8 to 100.0) | 78.8 (76.1 to 81.5) | $8.28 | $0.01 | 70 | - | - | 98.6% |
| `pdfium-deepseek-flash-split-dev-long-01a253f5-f769-790a-884e-9bdfca8b8330` | 70 | 83.2 (80.9 to 85.3) | 78.1 (72.4 to 80.8) | 88.6 (81.4 to 95.7) | 86.7 (77.2 to 92.8) | 87.6 (83.2 to 91.5) | 90.2 (81.6 to 96.6) | 95.7 (90.0 to 100.0) | 78.6 (75.8 to 81.0) | $12.61 | $0.01 | 0 | 18.0 | 65.9 | 97.1% |

F1 in percent, with its 95% interval from the contracts drawn again. Cost per 1,000 contracts: the model at list price, for every answer, cached or not, and the machine time of reading the text, at $0.357 an hour. Times include parsing and cover only records with at least one new model call. A dash means none. Straight-through is the share passing automated checks.

## Winner

The best micro F1 is `pdfium-deepseek-flash-dev-long-01a25403-3733-7fb2-ae3c-5a0bef22c371`'s, ahead of `pdfium-deepseek-flash-split-dev-long-01a253f5-f769-790a-884e-9bdfca8b8330` by 0.8 points (95% interval -0.3 to 2.0, on the same drawn contracts).

The interval holds zero, so the two are not clearly different, and the cheaper one wins: **`pdfium-deepseek-flash-dev-long-01a25403-3733-7fb2-ae3c-5a0bef22c371`**, at $8.28 per 1,000 contracts.
