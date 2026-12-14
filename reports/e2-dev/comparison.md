# e2-dev

| Run | Contracts | Micro F1 | Macro F1 | F1 text | F1 entity_list | F1 date | F1 duration | F1 jurisdiction | F1 clause | Cost per 1,000 | Of it, reading | Fully cached | Seconds, median | Seconds, 95th | Straight-through |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` | 96 | 84.0 (81.9 to 85.8) | 78.3 (73.4 to 81.0) | 89.6 (83.3 to 94.8) | 90.1 (83.2 to 94.3) | 88.9 (85.4 to 92.0) | 92.2 (84.9 to 97.4) | 95.9 (91.2 to 99.4) | 77.8 (74.8 to 80.4) | $6.75 | $0.01 | 96 | - | - | 99.0% |
| `pdfium-glm-5p3-dev-01a24ca3-5969-7818-bb1c-b66234980987` | 96 | 80.7 (77.9 to 83.0) | 74.5 (70.1 to 77.1) | 80.6 (72.6 to 88.5) | 86.9 (74.6 to 94.5) | 89.1 (85.1 to 92.3) | 90.4 (82.5 to 96.4) | 92.3 (86.0 to 97.4) | 74.5 (71.5 to 77.3) | $31.68 | $0.01 | 5 | 12.2 | 30.7 | 97.9% |
| `pdfium-kimi-k3-dev-01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4` | 96 | 83.7 (80.9 to 85.8) | 77.4 (72.4 to 80.1) | 88.5 (81.2 to 94.8) | 88.2 (77.0 to 95.1) | 89.2 (85.3 to 92.6) | 92.2 (85.2 to 97.5) | 92.3 (86.0 to 97.6) | 78.4 (75.1 to 81.0) | $84.53 | $0.01 | 5 | 18.6 | 36.0 | 96.9% |

F1 in percent, with its 95% interval from the contracts drawn again. Cost per 1,000 contracts: the model at list price, for every answer, cached or not, and the machine time of reading the text, at $0.357 an hour. Times include parsing and cover only records with at least one new model call. A dash means none. Straight-through is the share passing automated checks.

## Winner

The best micro F1 is `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1`'s, ahead of `pdfium-kimi-k3-dev-01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4` by 0.4 points (95% interval -1.2 to 2.6, on the same drawn contracts).

The interval holds zero, so the two are not clearly different, and the cheaper one wins: **`pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1`**, at $6.75 per 1,000 contracts.
