# a1-shortlist-e1: uncapped liability, change of control or non-compete

- `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` covered 50 contracts (50 fully cached) for $0.33. No new answers to time.
- `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` covered 50 contracts (0 fully cached) for $0.34. Median per fresh record was 5.76 s.
- `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` covered 50 contracts (0 fully cached) for $0.34. Median per fresh record was 5.58 s.

Costs include cached answers at list price. Times include parsing and exclude failures and fully cached records.

| Run | List | Found | Extra | Missed | Cleared | Unresolved | To open | Opened per contract found | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` | The model's answers | 18 | 9 | 3 | 20 | 0 | 27 | 1.50 | 66.7 (47.8 to 83.3) | 85.7 (68.4 to 100.0) | 75.0 (59.5 to 86.3) |
| `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` | With flagged records added | 18 | 9 | 3 | 20 | 0 | 27 | 1.50 | 66.7 (47.8 to 83.3) | 85.7 (68.4 to 100.0) | 75.0 (59.5 to 86.3) |
| `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` | The model's answers | 18 | 5 | 3 | 24 | 0 | 23 | 1.28 | 78.3 (61.9 to 94.7) | 85.7 (68.8 to 100.0) | 81.8 (66.7 to 91.7) |
| `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` | With flagged records added | 18 | 5 | 3 | 24 | 0 | 23 | 1.28 | 78.3 (61.9 to 94.7) | 85.7 (68.8 to 100.0) | 81.8 (66.7 to 91.7) |
| `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` | The model's answers | 19 | 4 | 2 | 25 | 0 | 23 | 1.21 | 82.6 (66.7 to 95.8) | 90.5 (76.2 to 100.0) | 86.4 (74.3 to 95.0) |
| `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` | With flagged records added | 19 | 4 | 2 | 25 | 0 | 23 | 1.21 | 82.6 (66.7 to 95.8) | 90.5 (76.2 to 100.0) | 86.4 (74.3 to 95.0) |

A contract is on the list when the model says yes to any of `uncapped_liability`, `change_of_control`, `non_compete`, once however many. Found: CUAD has one of them too. Extra: CUAD has none. Missed: CUAD has one, the list leaves the contract out. Cleared: neither has one. Unresolved: the contract failed, so the model said nothing; it is opened, and one with a clause in CUAD counts as not found. A flagged record is added when an error that decided its status names one of the three fields, or no field. Scores in percent, with their 95% interval from the contracts drawn again.

| Run | Field | Precision | Recall | F1 | Support |
|---|---|---|---|---|---|
| `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` | `uncapped_liability` | 26.3 (8.3 to 46.7) | 83.3 (50.0 to 100.0) | 40.0 (14.3 to 61.5) | 6 |
| `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` | `change_of_control` | 90.0 (66.7 to 100.0) | 90.0 (66.7 to 100.0) | 90.0 (72.7 to 100.0) | 10 |
| `pdfium-deepseek-flash-e1-01a270dd-a8af-7f10-bf35-d3a7a4efb864` | `non_compete` | 78.6 (56.2 to 100.0) | 91.7 (71.4 to 100.0) | 84.6 (66.7 to 96.3) | 12 |
| `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` | `uncapped_liability` | 44.4 (12.5 to 80.0) | 66.7 (25.0 to 100.0) | 53.3 (16.7 to 80.0) | 6 |
| `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` | `change_of_control` | 90.9 (70.0 to 100.0) | 100.0 (100.0 to 100.0) | 95.2 (82.4 to 100.0) | 10 |
| `pdfium-deepseek-flash-v2-e1-01a270cd-56c1-74db-8068-ba3663ed136c` | `non_compete` | 71.4 (46.7 to 92.3) | 83.3 (55.6 to 100.0) | 76.9 (53.3 to 91.7) | 12 |
| `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` | `uncapped_liability` | 62.5 (25.0 to 100.0) | 83.3 (50.0 to 100.0) | 71.4 (36.4 to 93.3) | 6 |
| `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` | `change_of_control` | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 10 |
| `pdfium-deepseek-flash-v3-e1-01a270e2-750d-7924-b23d-f2add0b02fd4` | `non_compete` | 76.9 (53.8 to 100.0) | 83.3 (55.6 to 100.0) | 80.0 (57.1 to 94.1) | 12 |

Counted on each run's contracts only. On `dev` it is a development result, no claim about new contracts.
