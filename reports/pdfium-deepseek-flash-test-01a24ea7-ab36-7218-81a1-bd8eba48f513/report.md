# pdfium-deepseek-flash on test

- Run `01a24ea7-ab36-7218-81a1-bd8eba48f513` of configuration `pdfium-deepseek-flash` on the `test` list, at commit `0fff08eb5cd9a38fafccb00ee8eac3cf082885c3`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-07 03:59 UTC, ceiling per worker $2.50.
- Contracts answered: **410 of 410**.
- Micro F1 83.1, precision 79.5, recall 87.1, macro F1 76.8 (percent).
- Matched 5066, extra 1309, missed 748. Skipped field cases: 222.
- Passed automated checks: 403. Of those, 391 differed from CUAD on at least one scored answer.
- Model cost at list price: $2.6592, $6.49 per 1,000 contracts.
- Fully cached: 0. Seconds per record with new calls: median 6.0, 95th percentile 10.9.
- New model calls at list price: $2.6592.

Missing records count as empty answers. Scores are percentages with 95% intervals.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 79.5 (78.0 to 80.7) | 87.1 (86.1 to 88.0) | 83.1 (82.2 to 83.9) |
| Macro (mean of the 41 fields) | 75.4 (73.5 to 77.2) | 82.5 (80.8 to 84.2) | 76.8 (75.1 to 78.1) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 410 | 89.8 (86.8 to 92.7) | 89.8 (86.8 to 92.7) | 89.8 (86.8 to 92.7) |
| entity_list | 986 | 87.0 (81.7 to 91.2) | 92.8 (90.8 to 94.7) | 89.8 (86.7 to 92.5) |
| date | 858 | 87.5 (85.0 to 89.6) | 83.8 (81.2 to 86.2) | 85.6 (83.6 to 87.5) |
| duration | 203 | 79.5 (74.2 to 84.4) | 97.5 (95.0 to 99.5) | 87.6 (84.0 to 90.6) |
| jurisdiction | 344 | 89.7 (86.5 to 92.7) | 89.0 (85.7 to 91.9) | 89.3 (86.3 to 92.3) |
| clause | 3013 | 73.1 (71.3 to 74.8) | 85.0 (83.5 to 86.3) | 78.6 (77.3 to 79.8) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 410 | 368 | 42 | 42 | 89.8 (86.8 to 92.7) | 89.8 (86.8 to 92.7) | 89.8 (86.8 to 92.7) |
| `parties` | 986 | 915 | 137 | 71 | 87.0 (81.7 to 91.2) | 92.8 (90.8 to 94.7) | 89.8 (86.7 to 92.5) |
| `agreement_date` | 340 | 289 | 14 | 51 | 95.4 (92.9 to 97.4) | 85.0 (81.4 to 88.5) | 89.9 (87.3 to 92.4) |
| `effective_date` | 265 | 242 | 63 | 23 | 79.3 (74.6 to 83.7) | 91.3 (87.8 to 94.4) | 84.9 (81.5 to 87.9) |
| `expiration_date` | 253 | 188 | 26 | 65 | 87.9 (83.0 to 92.0) | 74.3 (68.5 to 79.3) | 80.5 (76.1 to 84.2) |
| `renewal_term` | 121 | 117 | 7 | 4 | 94.4 (90.1 to 97.9) | 96.7 (93.2 to 99.2) | 95.5 (92.4 to 97.9) |
| `notice_to_terminate_renewal` | 82 | 81 | 44 | 1 | 64.8 (56.2 to 72.8) | 98.8 (96.2 to 100.0) | 78.3 (71.5 to 83.9) |
| `governing_law` | 344 | 306 | 35 | 38 | 89.7 (86.5 to 92.7) | 89.0 (85.7 to 91.9) | 89.3 (86.3 to 92.3) |
| `most_favored_nation` | 24 | 13 | 3 | 11 | 81.2 (60.0 to 100.0) | 54.2 (33.3 to 73.7) | 65.0 (45.5 to 79.2) |
| `competitive_restriction_exception` | 63 | 56 | 85 | 7 | 39.7 (31.2 to 47.2) | 88.9 (80.0 to 95.7) | 54.9 (45.7 to 62.1) |
| `non_compete` | 96 | 89 | 48 | 7 | 65.0 (56.9 to 72.9) | 92.7 (86.8 to 97.5) | 76.4 (69.8 to 82.2) |
| `exclusivity` | 146 | 137 | 37 | 9 | 78.7 (73.2 to 85.1) | 93.8 (89.7 to 97.7) | 85.6 (81.6 to 89.7) |
| `no_solicit_of_customers` | 26 | 22 | 16 | 4 | 57.9 (41.2 to 73.5) | 84.6 (67.9 to 96.7) | 68.8 (53.8 to 80.6) |
| `no_solicit_of_employees` | 50 | 49 | 3 | 1 | 94.2 (87.0 to 100.0) | 98.0 (93.6 to 100.0) | 96.1 (91.9 to 99.1) |
| `non_disparagement` | 34 | 21 | 15 | 13 | 58.3 (43.8 to 75.0) | 61.8 (45.2 to 78.4) | 60.0 (45.3 to 72.5) |
| `termination_for_convenience` | 153 | 138 | 28 | 15 | 83.1 (77.2 to 88.5) | 90.2 (85.4 to 94.6) | 86.5 (82.2 to 90.3) |
| `right_of_first_refusal_offer_or_negotiation` | 73 | 55 | 6 | 18 | 90.2 (81.5 to 96.9) | 75.3 (65.4 to 85.2) | 82.1 (74.0 to 88.9) |
| `change_of_control` | 100 | 86 | 32 | 14 | 72.9 (65.5 to 81.0) | 86.0 (79.2 to 92.1) | 78.9 (72.9 to 84.5) |
| `anti_assignment` | 304 | 298 | 5 | 6 | 98.3 (96.8 to 99.7) | 98.0 (96.3 to 99.3) | 98.2 (97.0 to 99.2) |
| `revenue_or_profit_sharing` | 131 | 108 | 20 | 23 | 84.4 (78.4 to 90.6) | 82.4 (75.7 to 88.6) | 83.4 (78.4 to 88.1) |
| `price_restrictions` | 12 | 9 | 85 | 3 | 9.6 (4.3 to 16.3) | 75.0 (50.0 to 100.0) | 17.0 (8.0 to 27.5) |
| `minimum_commitment` | 133 | 72 | 9 | 61 | 88.9 (81.7 to 95.8) | 54.1 (45.9 to 62.3) | 67.3 (59.6 to 74.3) |
| `volume_restriction` | 64 | 14 | 17 | 50 | 45.2 (26.7 to 63.2) | 21.9 (11.9 to 32.7) | 29.5 (16.9 to 41.5) |
| `ip_ownership_assignment` | 100 | 92 | 56 | 8 | 62.2 (54.2 to 69.8) | 92.0 (86.3 to 96.8) | 74.2 (67.6 to 79.9) |
| `joint_ip_ownership` | 38 | 35 | 3 | 3 | 92.1 (82.9 to 100.0) | 92.1 (82.2 to 100.0) | 92.1 (85.3 to 97.6) |
| `license_grant` | 213 | 208 | 22 | 5 | 90.4 (86.7 to 94.2) | 97.7 (95.5 to 99.5) | 93.9 (91.7 to 96.0) |
| `non_transferable_license` | 113 | 106 | 60 | 7 | 63.9 (56.6 to 71.3) | 93.8 (89.4 to 97.6) | 76.0 (70.3 to 81.4) |
| `affiliate_license_licensor` | 20 | 12 | 7 | 8 | 63.2 (41.2 to 84.2) | 60.0 (37.5 to 81.8) | 61.5 (41.4 to 77.3) |
| `affiliate_license_licensee` | 51 | 42 | 9 | 9 | 82.4 (71.4 to 92.3) | 82.4 (71.1 to 92.9) | 82.4 (73.6 to 89.6) |
| `unlimited_license` | 14 | 8 | 2 | 6 | 80.0 (50.0 to 100.0) | 57.1 (28.6 to 83.3) | 66.7 (38.1 to 87.5) |
| `irrevocable_or_perpetual_license` | 56 | 54 | 6 | 2 | 90.0 (82.1 to 97.0) | 96.4 (91.0 to 100.0) | 93.1 (88.0 to 97.2) |
| `source_code_escrow` | 10 | 9 | 1 | 1 | 90.0 (66.7 to 100.0) | 90.0 (66.7 to 100.0) | 90.0 (71.0 to 100.0) |
| `post_termination_services` | 147 | 146 | 179 | 1 | 44.9 (39.9 to 50.8) | 99.3 (97.8 to 100.0) | 61.9 (56.9 to 67.2) |
| `audit_rights` | 172 | 165 | 14 | 7 | 92.2 (88.1 to 95.9) | 95.9 (92.8 to 98.7) | 94.0 (91.5 to 96.4) |
| `uncapped_liability` | 99 | 80 | 85 | 19 | 48.5 (40.7 to 55.8) | 80.8 (72.6 to 88.0) | 60.6 (53.1 to 66.9) |
| `cap_on_liability` | 224 | 143 | 7 | 81 | 95.3 (91.5 to 98.5) | 63.8 (56.7 to 69.9) | 76.5 (70.8 to 80.9) |
| `liquidated_damages` | 43 | 37 | 23 | 6 | 61.7 (50.0 to 73.7) | 86.0 (75.6 to 94.4) | 71.8 (61.5 to 80.4) |
| `warranty_duration` | 61 | 42 | 20 | 19 | 67.7 (55.1 to 78.7) | 68.9 (57.4 to 80.0) | 68.3 (58.1 to 76.9) |
| `insurance` | 136 | 128 | 2 | 8 | 98.5 (96.0 to 100.0) | 94.1 (89.9 to 97.8) | 96.2 (93.7 to 98.5) |
| `covenant_not_to_sue` | 79 | 65 | 13 | 14 | 83.3 (74.7 to 91.6) | 82.3 (73.7 to 90.7) | 82.8 (75.6 to 88.8) |
| `third_party_beneficiary` | 28 | 21 | 23 | 7 | 47.7 (32.6 to 62.0) | 75.0 (57.1 to 90.9) | 58.3 (43.5 to 70.6) |

## Cases skipped, by rule

| Field | Rule | Contracts |
|---|---|---|
| `parties` | redacted | 1 |
| `agreement_date` | passage only | 6 |
| `agreement_date` | redacted | 37 |
| `effective_date` | passage only | 26 |
| `effective_date` | redacted | 25 |
| `expiration_date` | passage only | 67 |
| `expiration_date` | redacted | 16 |
| `renewal_term` | date in a duration field | 1 |
| `renewal_term` | passage only | 13 |
| `renewal_term` | perpetual renewal | 10 |
| `renewal_term` | redacted | 2 |
| `notice_to_terminate_renewal` | passage only | 9 |
| `governing_law` | no named place | 1 |
| `governing_law` | passage only | 7 |
| `governing_law` | redacted | 1 |

## Contracts without a record

None.

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| consistency | effective_after_expiration | error | 1 | 1 |
| grounding | quote_not_found | error | 18 | 14 |
| consistency | fewer_than_two_parties | warning | 11 | 11 |
| consistency | notice_without_renewal | warning | 30 | 30 |
| grounding | quote_misread | warning | 4 | 3 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 395 | 96.3 |
| repaired | 8 | 2.0 |
| needs_review | 7 | 1.7 |
| failed | 0 | 0.0 |

**Straight-through rate: 98.3%**. 403 of 410 contracts passed automated checks (valid or repaired).

No split inputs recorded.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 79.5 / 87.1 / 83.1 | 79.5 / 87.1 / 83.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 75.4 / 82.5 / 76.8 | 75.4 / 82.5 / 76.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 89.8 / 89.8 / 89.8 | 89.8 / 89.8 / 89.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 87.0 / 92.8 / 89.8 | 87.0 / 92.8 / 89.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 87.5 / 83.8 / 85.6 | 87.5 / 83.8 / 85.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 79.5 / 97.5 / 87.6 | 79.5 / 97.5 / 87.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 89.7 / 89.0 / 89.3 | 89.7 / 89.0 / 89.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 73.1 / 85.0 / 78.6 | 73.1 / 85.0 / 78.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 82.0 / 84.9 / 83.4 | 82.0 / 84.9 / 83.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 7 | 83.9 (79.7 to 88.9) | 86.1 (80.4 to 91.1) | 85.0 (81.1 to 88.6) |
| valid or repaired | 403 | 79.4 (78.0 to 80.7) | 87.2 (86.2 to 88.1) | 83.1 (82.2 to 84.0) |

A review flag identifies a failed check. Both groups can contain errors.

### What the repairs took

- 15 repairs answered, 15 by a call in this run and 0 from the cache.
- 552,235 tokens in, 513,876 of them cached by the provider, and 26,457 out.
- $0.0463 at list price, $0.11 per 1,000 contracts of the run.
- 6.6 seconds for each call.
