# pdfium-deepseek-flash-v2 on e1

- Run `01a270cd-56c1-74db-8068-ba3663ed136c` of configuration `pdfium-deepseek-flash-v2` on the `e1` list, at commit `5b7669a81fc8d6f66134d676599f2abff3cca1ba`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 2, parser `pdfium`.
- Started 2026-12-13 19:07 UTC, ceiling per worker $0.65.
- Contracts answered: **50 of 50**.
- Micro F1 84.3, precision 82.3, recall 86.4, macro F1 77.6 (percent).
- Matched 623, extra 134, missed 98. Skipped field cases: 28.
- Passed automated checks: 50. Of those, 47 differed from CUAD on at least one scored answer.
- Model cost at list price: $0.3367, $6.73 per 1,000 contracts.
- Fully cached: 0. Seconds per record with new calls: median 5.8, 95th percentile 9.2.
- New model calls at list price: $0.3367.

Missing records count as empty answers. Scores are percentages with 95% intervals.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 82.3 (79.2 to 85.0) | 86.4 (82.7 to 89.6) | 84.3 (81.5 to 86.8) |
| Macro (mean of the 41 fields) | 81.0 (75.9 to 84.1) | 81.7 (76.8 to 88.6) | 77.6 (70.7 to 82.4) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 94.0 (88.0 to 100.0) | 94.0 (88.0 to 100.0) | 94.0 (88.0 to 100.0) |
| entity_list | 164 | 89.7 (80.9 to 95.4) | 85.4 (71.7 to 94.0) | 87.5 (77.4 to 94.2) |
| date | 101 | 89.0 (83.5 to 94.2) | 88.1 (81.9 to 93.8) | 88.6 (84.2 to 92.1) |
| duration | 23 | 82.1 (64.3 to 96.4) | 100.0 (100.0 to 100.0) | 90.2 (78.3 to 98.2) |
| jurisdiction | 45 | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) |
| clause | 338 | 74.3 (69.1 to 78.2) | 83.1 (77.9 to 87.6) | 78.5 (74.0 to 81.8) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 47 | 3 | 3 | 94.0 (88.0 to 100.0) | 94.0 (88.0 to 100.0) | 94.0 (88.0 to 100.0) |
| `parties` | 164 | 140 | 16 | 24 | 89.7 (80.9 to 95.4) | 85.4 (71.7 to 94.0) | 87.5 (77.4 to 94.2) |
| `agreement_date` | 41 | 36 | 2 | 5 | 94.7 (86.1 to 100.0) | 87.8 (76.9 to 97.4) | 91.1 (83.3 to 97.3) |
| `effective_date` | 31 | 31 | 8 | 0 | 79.5 (65.8 to 91.4) | 100.0 (100.0 to 100.0) | 88.6 (79.4 to 95.5) |
| `expiration_date` | 29 | 22 | 1 | 7 | 95.7 (85.0 to 100.0) | 75.9 (59.4 to 90.0) | 84.6 (72.3 to 93.9) |
| `renewal_term` | 15 | 15 | 2 | 0 | 88.2 (71.4 to 100.0) | 100.0 (100.0 to 100.0) | 93.8 (83.3 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 8 | 3 | 0 | 72.7 (44.4 to 100.0) | 100.0 (100.0 to 100.0) | 84.2 (61.5 to 100.0) |
| `governing_law` | 45 | 43 | 2 | 2 | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) |
| `most_favored_nation` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 7 | 9 | 0 | 43.8 (20.0 to 71.4) | 100.0 (100.0 to 100.0) | 60.9 (33.3 to 83.3) |
| `non_compete` | 12 | 10 | 4 | 2 | 71.4 (46.7 to 92.3) | 83.3 (55.6 to 100.0) | 76.9 (53.3 to 91.7) |
| `exclusivity` | 19 | 16 | 5 | 3 | 76.2 (56.5 to 93.3) | 84.2 (66.7 to 100.0) | 80.0 (62.5 to 92.3) |
| `no_solicit_of_customers` | 4 (low) | 4 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 5 | 1 | 0 | 83.3 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 90.9 (66.7 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 9 | 2 | 2 | 81.8 (53.8 to 100.0) | 81.8 (54.5 to 100.0) | 81.8 (57.1 to 96.3) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 5 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `change_of_control` | 10 | 10 | 1 | 0 | 90.9 (70.0 to 100.0) | 100.0 (100.0 to 100.0) | 95.2 (82.4 to 100.0) |
| `anti_assignment` | 32 | 32 | 4 | 0 | 88.9 (77.8 to 97.4) | 100.0 (100.0 to 100.0) | 94.1 (87.5 to 98.7) |
| `revenue_or_profit_sharing` | 20 | 16 | 3 | 4 | 84.2 (64.7 to 100.0) | 80.0 (60.0 to 95.2) | 82.1 (66.7 to 93.0) |
| `price_restrictions` | 2 (low) | 2 | 12 | 0 | 14.3 (0.0 to 35.3) | 100.0 (100.0 to 100.0) | 25.0 (0.0 to 52.2) |
| `minimum_commitment` | 17 | 11 | 2 | 6 | 84.6 (60.0 to 100.0) | 64.7 (41.7 to 86.7) | 73.3 (51.9 to 88.9) |
| `volume_restriction` | 8 (low) | 3 | 2 | 5 | 60.0 (0.0 to 100.0) | 37.5 (0.0 to 71.4) | 46.2 (0.0 to 75.0) |
| `ip_ownership_assignment` | 8 (low) | 8 | 1 | 0 | 88.9 (66.7 to 100.0) | 100.0 (100.0 to 100.0) | 94.1 (80.0 to 100.0) |
| `joint_ip_ownership` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `license_grant` | 21 | 21 | 2 | 0 | 91.3 (77.8 to 100.0) | 100.0 (100.0 to 100.0) | 95.5 (87.5 to 100.0) |
| `non_transferable_license` | 12 | 11 | 4 | 1 | 73.3 (50.0 to 93.8) | 91.7 (72.7 to 100.0) | 81.5 (63.2 to 95.2) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 5 | 0 | 2 | 100.0 (100.0 to 100.0) | 71.4 (33.3 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 16 | 26 | 0 | 38.1 (23.3 to 52.4) | 100.0 (100.0 to 100.0) | 55.2 (37.7 to 68.8) |
| `audit_rights` | 25 | 23 | 1 | 2 | 95.8 (86.4 to 100.0) | 92.0 (80.0 to 100.0) | 93.9 (85.7 to 100.0) |
| `uncapped_liability` | 6 (low) | 4 | 5 | 2 | 44.4 (12.5 to 80.0) | 66.7 (25.0 to 100.0) | 53.3 (16.7 to 80.0) |
| `cap_on_liability` | 28 | 16 | 2 | 12 | 88.9 (72.0 to 100.0) | 57.1 (40.7 to 76.0) | 69.6 (54.1 to 84.0) |
| `liquidated_damages` | 11 | 9 | 1 | 2 | 90.0 (66.7 to 100.0) | 81.8 (54.5 to 100.0) | 85.7 (66.7 to 100.0) |
| `warranty_duration` | 7 (low) | 4 | 4 | 3 | 50.0 (14.3 to 85.7) | 57.1 (20.0 to 100.0) | 53.3 (18.2 to 78.3) |
| `insurance` | 15 | 13 | 0 | 2 | 100.0 (100.0 to 100.0) | 86.7 (66.7 to 100.0) | 92.9 (80.0 to 100.0) |
| `covenant_not_to_sue` | 12 | 9 | 2 | 3 | 81.8 (54.5 to 100.0) | 75.0 (50.0 to 100.0) | 78.3 (57.1 to 95.2) |
| `third_party_beneficiary` | 4 (low) | 4 | 3 | 0 | 57.1 (20.0 to 100.0) | 100.0 (100.0 to 100.0) | 72.7 (33.3 to 100.0) |

## Cases skipped, by rule

| Field | Rule | Contracts |
|---|---|---|
| `agreement_date` | redacted | 5 |
| `effective_date` | passage only | 4 |
| `effective_date` | redacted | 3 |
| `expiration_date` | passage only | 10 |
| `expiration_date` | redacted | 1 |
| `renewal_term` | passage only | 2 |
| `notice_to_terminate_renewal` | passage only | 3 |

## Contracts without a record

None.

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| consistency | notice_without_renewal | warning | 1 | 1 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 50 | 100.0 |
| repaired | 0 | 0.0 |
| needs_review | 0 | 0.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 100.0%**. 50 of 50 contracts passed automated checks (valid or repaired).

No split inputs recorded.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 82.3 / 86.4 / 84.3 | 82.3 / 86.4 / 84.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 81.0 / 81.7 / 77.6 | 81.0 / 81.7 / 77.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 94.0 / 94.0 / 94.0 | 94.0 / 94.0 / 94.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 89.7 / 85.4 / 87.5 | 89.7 / 85.4 / 87.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 89.0 / 88.1 / 88.6 | 89.0 / 88.1 / 88.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 82.1 / 100.0 / 90.2 | 82.1 / 100.0 / 90.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 95.6 / 95.6 / 95.6 | 95.6 / 95.6 / 95.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 74.3 / 83.1 / 78.5 | 74.3 / 83.1 / 78.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| valid or repaired | 50 | 82.3 (79.2 to 85.0) | 86.4 (82.7 to 89.6) | 84.3 (81.5 to 86.8) |

A review flag identifies a failed check. Both groups can contain errors.

### What the repairs took

No repair was answered.
