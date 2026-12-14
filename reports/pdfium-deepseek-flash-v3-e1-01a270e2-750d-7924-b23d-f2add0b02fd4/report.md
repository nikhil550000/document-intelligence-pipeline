# pdfium-deepseek-flash-v3 on e1

- Run `01a270e2-750d-7924-b23d-f2add0b02fd4` of configuration `pdfium-deepseek-flash-v3` on the `e1` list, at commit `cc2bc4240b1a8f560d9c4a52ce289e76ca0edf9b`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 3, parser `pdfium`.
- Started 2026-12-13 19:30 UTC, ceiling per worker $0.30.
- Contracts answered: **50 of 50**.
- Micro F1 84.7, precision 83.2, recall 86.3, macro F1 76.3 (percent).
- Matched 622, extra 126, missed 99. Skipped field cases: 28.
- Passed automated checks: 50. Of those, 47 differed from CUAD on at least one scored answer.
- Model cost at list price: $0.3410, $6.82 per 1,000 contracts.
- Fully cached: 0. Seconds per record with new calls: median 5.6, 95th percentile 9.0.
- New model calls at list price: $0.3410.

Missing records count as empty answers. Scores are percentages with 95% intervals.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 83.2 (80.1 to 85.8) | 86.3 (82.5 to 89.5) | 84.7 (81.8 to 87.1) |
| Macro (mean of the 41 fields) | 79.9 (74.1 to 84.3) | 79.7 (75.1 to 86.2) | 76.3 (69.4 to 80.7) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 92.0 (84.0 to 100.0) | 92.0 (84.0 to 100.0) | 92.0 (84.0 to 100.0) |
| entity_list | 164 | 91.0 (82.8 to 96.0) | 86.0 (71.8 to 94.5) | 88.4 (78.4 to 94.6) |
| date | 101 | 90.6 (84.8 to 95.6) | 86.1 (79.8 to 92.0) | 88.3 (83.9 to 92.3) |
| duration | 23 | 79.3 (60.9 to 94.9) | 100.0 (100.0 to 100.0) | 88.5 (75.7 to 97.4) |
| jurisdiction | 45 | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) |
| clause | 338 | 75.6 (70.4 to 80.1) | 83.4 (78.9 to 87.7) | 79.3 (75.0 to 82.8) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 46 | 4 | 4 | 92.0 (84.0 to 100.0) | 92.0 (84.0 to 100.0) | 92.0 (84.0 to 100.0) |
| `parties` | 164 | 141 | 14 | 23 | 91.0 (82.8 to 96.0) | 86.0 (71.8 to 94.5) | 88.4 (78.4 to 94.6) |
| `agreement_date` | 41 | 36 | 1 | 5 | 97.3 (91.2 to 100.0) | 87.8 (76.9 to 97.3) | 92.3 (85.3 to 97.6) |
| `effective_date` | 31 | 28 | 7 | 3 | 80.0 (65.8 to 91.9) | 90.3 (78.8 to 100.0) | 84.8 (74.1 to 93.2) |
| `expiration_date` | 29 | 23 | 1 | 6 | 95.8 (85.7 to 100.0) | 79.3 (63.2 to 93.3) | 86.8 (74.5 to 96.2) |
| `renewal_term` | 15 | 15 | 2 | 0 | 88.2 (71.4 to 100.0) | 100.0 (100.0 to 100.0) | 93.8 (83.3 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 8 | 4 | 0 | 66.7 (38.5 to 90.9) | 100.0 (100.0 to 100.0) | 80.0 (55.6 to 95.2) |
| `governing_law` | 45 | 43 | 2 | 2 | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) |
| `most_favored_nation` | 3 (low) | 2 | 1 | 1 | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 7 | 7 | 0 | 50.0 (25.0 to 78.6) | 100.0 (100.0 to 100.0) | 66.7 (40.0 to 88.0) |
| `non_compete` | 12 | 10 | 3 | 2 | 76.9 (53.8 to 100.0) | 83.3 (55.6 to 100.0) | 80.0 (57.1 to 94.1) |
| `exclusivity` | 19 | 17 | 4 | 2 | 81.0 (61.1 to 95.7) | 89.5 (73.7 to 100.0) | 85.0 (71.0 to 95.0) |
| `no_solicit_of_customers` | 4 (low) | 3 | 0 | 1 | 100.0 (100.0 to 100.0) | 75.0 (0.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 5 | 1 | 0 | 83.3 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 90.9 (66.7 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 9 | 4 | 2 | 69.2 (41.2 to 91.7) | 81.8 (54.5 to 100.0) | 75.0 (50.0 to 90.3) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 5 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `change_of_control` | 10 | 10 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `anti_assignment` | 32 | 32 | 3 | 0 | 91.4 (81.2 to 100.0) | 100.0 (100.0 to 100.0) | 95.5 (89.7 to 100.0) |
| `revenue_or_profit_sharing` | 20 | 16 | 3 | 4 | 84.2 (64.7 to 100.0) | 80.0 (60.0 to 95.2) | 82.1 (66.7 to 93.0) |
| `price_restrictions` | 2 (low) | 2 | 11 | 0 | 15.4 (0.0 to 38.5) | 100.0 (100.0 to 100.0) | 26.7 (0.0 to 55.6) |
| `minimum_commitment` | 17 | 11 | 3 | 6 | 78.6 (52.6 to 100.0) | 64.7 (40.0 to 87.5) | 71.0 (46.7 to 86.5) |
| `volume_restriction` | 8 (low) | 3 | 2 | 5 | 60.0 (0.0 to 100.0) | 37.5 (0.0 to 71.4) | 46.2 (0.0 to 75.0) |
| `ip_ownership_assignment` | 8 (low) | 8 | 1 | 0 | 88.9 (66.7 to 100.0) | 100.0 (100.0 to 100.0) | 94.1 (80.0 to 100.0) |
| `joint_ip_ownership` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `license_grant` | 21 | 21 | 3 | 0 | 87.5 (72.7 to 100.0) | 100.0 (100.0 to 100.0) | 93.3 (84.2 to 100.0) |
| `non_transferable_license` | 12 | 11 | 4 | 1 | 73.3 (50.0 to 93.8) | 91.7 (72.7 to 100.0) | 81.5 (63.2 to 95.2) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 5 | 0 | 2 | 100.0 (100.0 to 100.0) | 71.4 (33.3 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 16 | 27 | 0 | 37.2 (22.7 to 51.1) | 100.0 (100.0 to 100.0) | 54.2 (37.0 to 67.6) |
| `audit_rights` | 25 | 24 | 1 | 1 | 96.0 (87.0 to 100.0) | 96.0 (87.0 to 100.0) | 96.0 (89.4 to 100.0) |
| `uncapped_liability` | 6 (low) | 5 | 3 | 1 | 62.5 (25.0 to 100.0) | 83.3 (50.0 to 100.0) | 71.4 (36.4 to 93.3) |
| `cap_on_liability` | 28 | 17 | 1 | 11 | 94.4 (82.4 to 100.0) | 60.7 (44.0 to 79.3) | 73.9 (59.5 to 87.3) |
| `liquidated_damages` | 11 | 10 | 1 | 1 | 90.9 (70.0 to 100.0) | 90.9 (66.7 to 100.0) | 90.9 (75.0 to 100.0) |
| `warranty_duration` | 7 (low) | 3 | 2 | 4 | 60.0 (0.0 to 100.0) | 42.9 (0.0 to 80.0) | 50.0 (0.0 to 80.0) |
| `insurance` | 15 | 13 | 0 | 2 | 100.0 (100.0 to 100.0) | 86.7 (66.7 to 100.0) | 92.9 (80.0 to 100.0) |
| `covenant_not_to_sue` | 12 | 9 | 2 | 3 | 81.8 (54.5 to 100.0) | 75.0 (50.0 to 100.0) | 78.3 (57.1 to 95.2) |
| `third_party_beneficiary` | 4 (low) | 3 | 2 | 1 | 60.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |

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
| consistency | fewer_than_two_parties | warning | 1 | 1 |
| consistency | notice_without_renewal | warning | 2 | 2 |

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
| Micro | 83.2 / 86.3 / 84.7 | 83.2 / 86.3 / 84.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 79.9 / 79.7 / 76.3 | 79.9 / 79.7 / 76.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 91.0 / 86.0 / 88.4 | 91.0 / 86.0 / 88.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 90.6 / 86.1 / 88.3 | 90.6 / 86.1 / 88.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 79.3 / 100.0 / 88.5 | 79.3 / 100.0 / 88.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 95.6 / 95.6 / 95.6 | 95.6 / 95.6 / 95.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 75.6 / 83.4 / 79.3 | 75.6 / 83.4 / 79.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| valid or repaired | 50 | 83.2 (80.1 to 85.8) | 86.3 (82.5 to 89.5) | 84.7 (81.8 to 87.1) |

A review flag identifies a failed check. Both groups can contain errors.

### What the repairs took

No repair was answered.
