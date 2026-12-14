# e1-clean

| Run | Contracts | Micro F1 | Macro F1 | F1 text | F1 entity_list | F1 date | F1 duration | F1 jurisdiction | F1 clause | Cost per 1,000 | Of it, reading | Fully cached | Seconds, median | Seconds, 95th | Straight-through |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-e1-01a24861-7712-7152-84eb-20883c001ab2` | 50 | 83.8 (80.9 to 86.3) | 76.3 (68.6 to 81.5) | 92.0 (84.0 to 98.0) | 88.8 (79.0 to 94.7) | 88.0 (83.7 to 92.1) | 90.2 (78.3 to 98.2) | 95.6 (88.9 to 100.0) | 77.4 (73.2 to 80.9) | $6.61 | $0.01 | 50 | - | - | 100.0% |
| `docling-deepseek-flash-e1-01a24861-cbdc-7244-99f9-9f56a7e5f357` | 50 | 83.6 (80.4 to 86.3) | 75.8 (69.0 to 80.6) | 90.0 (82.0 to 98.0) | 87.5 (77.4 to 94.2) | 88.6 (84.2 to 92.6) | 90.2 (78.3 to 98.2) | 91.1 (81.8 to 97.9) | 78.2 (73.5 to 81.8) | $14.61 | $9.04 | 5 | 33.0 | 283.8 | 98.0% |
| `direct-deepseek-flash-e1-01a24864-5481-72b8-bbac-2d7cbf366bf1` | 50 | 79.5 (75.1 to 83.3) | 69.9 (60.3 to 76.0) | 89.8 (80.9 to 97.0) | 85.1 (74.7 to 91.7) | 83.2 (77.3 to 88.4) | 82.4 (68.3 to 93.3) | 90.9 (81.5 to 97.8) | 72.7 (66.4 to 78.0) | $7.00 | $0.00 | 3 | 11.4 | 32.4 | 44.0% |

F1 in percent, with its 95% interval from the contracts drawn again. Cost per 1,000 contracts: the model at list price, for every answer, cached or not, and the machine time of reading the text, at $0.357 an hour. Times include parsing and cover only records with at least one new model call. A dash means none. Straight-through is the share passing automated checks.

## Winner

The best micro F1 is `pdfium-deepseek-flash-e1-01a24861-7712-7152-84eb-20883c001ab2`'s, ahead of `docling-deepseek-flash-e1-01a24861-cbdc-7244-99f9-9f56a7e5f357` by 0.1 points (95% interval -1.0 to 1.3, on the same drawn contracts).

The interval holds zero, so the two are not clearly different, and the cheaper one wins: **`pdfium-deepseek-flash-e1-01a24861-7712-7152-84eb-20883c001ab2`**, at $6.61 per 1,000 contracts.
