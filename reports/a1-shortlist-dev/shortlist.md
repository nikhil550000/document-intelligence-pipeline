# a1-shortlist-dev: uncapped liability, change of control or non-compete

- `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` covered 96 contracts (96 fully cached) for $0.65. No new answers to time.

Costs include cached answers at list price. Times include parsing and exclude failures and fully cached records.

| Run | List | Found | Extra | Missed | Cleared | Unresolved | To open | Opened per contract found | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` | The model's answers | 37 | 21 | 4 | 34 | 0 | 58 | 1.57 | 63.8 (50.0 to 76.8) | 90.2 (80.4 to 97.7) | 74.7 (63.6 to 84.2) |
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` | With flagged records added | 37 | 21 | 4 | 34 | 0 | 58 | 1.57 | 63.8 (50.0 to 76.8) | 90.2 (80.4 to 97.7) | 74.7 (63.6 to 84.2) |

A contract is on the list when the model says yes to any of `uncapped_liability`, `change_of_control`, `non_compete`, once however many. Found: CUAD has one of them too. Extra: CUAD has none. Missed: CUAD has one, the list leaves the contract out. Cleared: neither has one. Unresolved: the contract failed, so the model said nothing; it is opened, and one with a clause in CUAD counts as not found. A flagged record is added when an error that decided its status names one of the three fields, or no field. Scores in percent, with their 95% interval from the contracts drawn again.

| Run | Field | Precision | Recall | F1 | Support |
|---|---|---|---|---|---|
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` | `uncapped_liability` | 24.4 (12.1 to 37.8) | 83.3 (60.0 to 100.0) | 37.7 (20.4 to 53.7) | 12 |
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` | `change_of_control` | 73.9 (55.6 to 90.9) | 81.0 (62.5 to 96.0) | 77.3 (61.5 to 89.7) | 21 |
| `pdfium-deepseek-flash-dev-01a24ca3-1144-72e0-9a64-5fef9725a2d1` | `non_compete` | 78.6 (60.7 to 92.3) | 95.7 (84.6 to 100.0) | 86.3 (73.2 to 95.0) | 23 |

Counted on each run's contracts only. On `dev` it is a development result, no claim about new contracts.
