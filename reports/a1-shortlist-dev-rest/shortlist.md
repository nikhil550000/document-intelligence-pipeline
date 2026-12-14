# a1-shortlist-dev-rest: uncapped liability, change of control or non-compete

- `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` covered 46 contracts (46 fully cached) for $0.32. No new answers to time.
- `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` covered 46 contracts (0 fully cached) for $0.31. Median per fresh record was 6.06 s.

Costs include cached answers at list price. Times include parsing and exclude failures and fully cached records.

| Run | List | Found | Extra | Missed | Cleared | Unresolved | To open | Opened per contract found | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` | The model's answers | 19 | 12 | 1 | 14 | 0 | 31 | 1.63 | 61.3 (44.8 to 78.3) | 95.0 (82.6 to 100.0) | 74.5 (60.5 to 86.2) |
| `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` | With flagged records added | 19 | 12 | 1 | 14 | 0 | 31 | 1.63 | 61.3 (44.8 to 78.3) | 95.0 (82.6 to 100.0) | 74.5 (60.5 to 86.2) |
| `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` | The model's answers | 18 | 10 | 2 | 16 | 0 | 28 | 1.56 | 64.3 (48.3 to 82.1) | 90.0 (76.5 to 100.0) | 75.0 (61.5 to 87.0) |
| `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` | With flagged records added | 18 | 10 | 2 | 16 | 0 | 28 | 1.56 | 64.3 (48.3 to 82.1) | 90.0 (76.5 to 100.0) | 75.0 (61.5 to 87.0) |

A contract is on the list when the model says yes to any of `uncapped_liability`, `change_of_control`, `non_compete`, once however many. Found: CUAD has one of them too. Extra: CUAD has none. Missed: CUAD has one, the list leaves the contract out. Cleared: neither has one. Unresolved: the contract failed, so the model said nothing; it is opened, and one with a clause in CUAD counts as not found. A flagged record is added when an error that decided its status names one of the three fields, or no field. Scores in percent, with their 95% interval from the contracts drawn again.

| Run | Field | Precision | Recall | F1 | Support |
|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` | `uncapped_liability` | 22.7 (5.0 to 42.1) | 83.3 (45.5 to 100.0) | 35.7 (9.5 to 56.2) | 6 |
| `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` | `change_of_control` | 61.5 (35.7 to 90.0) | 72.7 (44.4 to 100.0) | 66.7 (40.0 to 85.7) | 11 |
| `pdfium-deepseek-flash-dev-rest-01a270e5-ccad-7d02-a40b-f6ff81e432c9` | `non_compete` | 78.6 (56.2 to 100.0) | 100.0 (100.0 to 100.0) | 88.0 (72.0 to 100.0) | 11 |
| `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` | `uncapped_liability` | 54.5 (22.2 to 83.3) | 100.0 (100.0 to 100.0) | 70.6 (36.4 to 90.9) | 6 |
| `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` | `change_of_control` | 58.3 (30.0 to 87.5) | 63.6 (33.3 to 91.7) | 60.9 (33.3 to 81.5) | 11 |
| `pdfium-deepseek-flash-v3-dev-rest-01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` | `non_compete` | 68.8 (46.2 to 90.9) | 100.0 (100.0 to 100.0) | 81.5 (63.2 to 95.2) | 11 |

Counted on each run's contracts only. On `dev` it is a development result, no claim about new contracts.
