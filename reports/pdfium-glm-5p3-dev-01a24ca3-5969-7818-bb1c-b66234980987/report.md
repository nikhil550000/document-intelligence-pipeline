# pdfium-glm-5p3 on dev

- Run `01a24ca3-5969-7818-bb1c-b66234980987` of configuration `pdfium-glm-5p3` on the `dev` list, at commit `b97f8a8774d9a158e140c84a058653e9793f96d1`.
- Model `accounts/fireworks/models/glm-5p3`, prompt version 1, parser `pdfium`.
- Started 2026-12-06 18:35 UTC, ceiling $2.50.
- Contracts answered: **96 of 96** (2 needs_review, 6 repaired, 88 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $3.0407, $31.67 per 1,000 contracts. Spent in this run: $2.8947; the rest came from the cache.
- Seconds per contract: mean 14.7, median 11.9, 95th percentile 28.8.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 73.1 (69.3 to 76.2) | 90.0 (87.3 to 92.1) | 80.7 (77.9 to 83.0) |
| Macro (mean of the 41 fields) | 68.9 (65.2 to 72.6) | 87.6 (83.8 to 91.5) | 74.5 (70.1 to 77.1) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 96 | 81.1 (73.1 to 88.5) | 80.2 (71.9 to 88.5) | 80.6 (72.6 to 88.5) |
| entity_list | 273 | 84.0 (65.8 to 95.0) | 90.1 (81.0 to 95.7) | 86.9 (74.6 to 94.5) |
| date | 184 | 87.0 (82.2 to 91.8) | 91.3 (87.0 to 95.0) | 89.1 (85.1 to 92.3) |
| duration | 47 | 82.5 (70.2 to 93.1) | 100.0 (100.0 to 100.0) | 90.4 (82.5 to 96.4) |
| jurisdiction | 85 | 92.9 (86.7 to 97.6) | 91.8 (85.4 to 97.4) | 92.3 (86.0 to 97.4) |
| clause | 659 | 63.6 (59.8 to 67.2) | 90.0 (87.2 to 92.3) | 74.5 (71.5 to 77.3) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 96 | 77 | 18 | 19 | 81.1 (73.1 to 88.5) | 80.2 (71.9 to 88.5) | 80.6 (72.6 to 88.5) |
| `parties` | 273 | 246 | 47 | 27 | 84.0 (65.8 to 95.0) | 90.1 (81.0 to 95.7) | 86.9 (74.6 to 94.5) |
| `agreement_date` | 74 | 68 | 5 | 6 | 93.2 (86.8 to 98.5) | 91.9 (85.5 to 97.3) | 92.5 (87.3 to 96.5) |
| `effective_date` | 57 | 56 | 12 | 1 | 82.4 (72.3 to 91.2) | 98.2 (94.3 to 100.0) | 89.6 (83.2 to 94.8) |
| `expiration_date` | 53 | 44 | 8 | 9 | 84.6 (74.1 to 94.1) | 83.0 (72.7 to 92.3) | 83.8 (75.0 to 91.6) |
| `renewal_term` | 29 | 29 | 2 | 0 | 93.5 (83.3 to 100.0) | 100.0 (100.0 to 100.0) | 96.7 (90.9 to 100.0) |
| `notice_to_terminate_renewal` | 18 | 18 | 8 | 0 | 69.2 (50.0 to 86.4) | 100.0 (100.0 to 100.0) | 81.8 (66.7 to 92.7) |
| `governing_law` | 85 | 78 | 6 | 7 | 92.9 (86.7 to 97.6) | 91.8 (85.4 to 97.4) | 92.3 (86.0 to 97.4) |
| `most_favored_nation` | 4 (low) | 3 | 2 | 1 | 60.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `competitive_restriction_exception` | 13 | 13 | 28 | 0 | 31.7 (18.2 to 46.7) | 100.0 (100.0 to 100.0) | 48.1 (30.8 to 63.6) |
| `non_compete` | 23 | 21 | 11 | 2 | 65.6 (48.0 to 81.2) | 91.3 (77.8 to 100.0) | 76.4 (60.9 to 87.7) |
| `exclusivity` | 32 | 30 | 14 | 2 | 68.2 (54.9 to 80.9) | 93.8 (84.6 to 100.0) | 78.9 (67.6 to 88.3) |
| `no_solicit_of_customers` | 8 (low) | 5 | 4 | 3 | 55.6 (20.0 to 88.9) | 62.5 (25.0 to 100.0) | 58.8 (25.0 to 83.3) |
| `no_solicit_of_employees` | 8 (low) | 8 | 2 | 0 | 80.0 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 88.9 (66.7 to 100.0) |
| `non_disparagement` | 3 (low) | 2 | 4 | 1 | 33.3 (0.0 to 80.0) | 66.7 (0.0 to 100.0) | 44.4 (0.0 to 80.0) |
| `termination_for_convenience` | 29 | 26 | 17 | 3 | 60.5 (46.5 to 74.5) | 89.7 (77.8 to 100.0) | 72.2 (60.6 to 83.1) |
| `right_of_first_refusal_offer_or_negotiation` | 12 | 12 | 2 | 0 | 85.7 (64.7 to 100.0) | 100.0 (100.0 to 100.0) | 92.3 (78.6 to 100.0) |
| `change_of_control` | 21 | 21 | 6 | 0 | 77.8 (62.1 to 92.9) | 100.0 (100.0 to 100.0) | 87.5 (76.6 to 96.3) |
| `anti_assignment` | 68 | 66 | 8 | 2 | 89.2 (81.9 to 95.8) | 97.1 (92.8 to 100.0) | 93.0 (88.4 to 96.7) |
| `revenue_or_profit_sharing` | 35 | 28 | 3 | 7 | 90.3 (78.8 to 100.0) | 80.0 (64.1 to 91.7) | 84.8 (74.5 to 93.0) |
| `price_restrictions` | 3 (low) | 3 | 26 | 0 | 10.3 (0.0 to 22.6) | 100.0 (100.0 to 100.0) | 18.8 (0.0 to 36.8) |
| `minimum_commitment` | 31 | 26 | 7 | 5 | 78.8 (63.0 to 91.7) | 83.9 (70.0 to 96.2) | 81.2 (68.2 to 90.6) |
| `volume_restriction` | 18 | 5 | 8 | 13 | 38.5 (10.0 to 66.7) | 27.8 (6.2 to 50.0) | 32.3 (7.7 to 52.2) |
| `ip_ownership_assignment` | 21 | 21 | 9 | 0 | 70.0 (53.8 to 85.7) | 100.0 (100.0 to 100.0) | 82.4 (70.0 to 92.3) |
| `joint_ip_ownership` | 8 (low) | 7 | 0 | 1 | 100.0 (100.0 to 100.0) | 87.5 (60.0 to 100.0) | 93.3 (75.0 to 100.0) |
| `license_grant` | 41 | 40 | 11 | 1 | 78.4 (66.7 to 89.7) | 97.6 (91.9 to 100.0) | 87.0 (79.0 to 94.0) |
| `non_transferable_license` | 24 | 23 | 16 | 1 | 59.0 (42.9 to 74.4) | 95.8 (84.6 to 100.0) | 73.0 (59.0 to 83.9) |
| `affiliate_license_licensor` | 3 (low) | 2 | 5 | 1 | 28.6 (0.0 to 66.7) | 66.7 (0.0 to 100.0) | 40.0 (0.0 to 75.0) |
| `affiliate_license_licensee` | 7 (low) | 7 | 2 | 0 | 77.8 (43.8 to 100.0) | 100.0 (100.0 to 100.0) | 87.5 (60.9 to 100.0) |
| `unlimited_license` | 3 (low) | 2 | 1 | 1 | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 13 | 11 | 2 | 2 | 84.6 (61.5 to 100.0) | 84.6 (62.5 to 100.0) | 84.6 (66.7 to 96.6) |
| `source_code_escrow` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 35 | 35 | 49 | 0 | 41.7 (31.4 to 52.3) | 100.0 (100.0 to 100.0) | 58.8 (47.8 to 68.7) |
| `audit_rights` | 42 | 41 | 4 | 1 | 91.1 (82.1 to 98.0) | 97.6 (92.0 to 100.0) | 94.3 (88.6 to 98.9) |
| `uncapped_liability` | 12 | 11 | 51 | 1 | 17.7 (8.8 to 27.6) | 91.7 (71.4 to 100.0) | 29.7 (15.6 to 42.9) |
| `cap_on_liability` | 51 | 47 | 7 | 4 | 87.0 (77.6 to 95.0) | 92.2 (83.3 to 98.2) | 89.5 (83.2 to 95.2) |
| `liquidated_damages` | 18 | 16 | 5 | 2 | 76.2 (57.1 to 94.4) | 88.9 (73.1 to 100.0) | 82.1 (66.7 to 93.6) |
| `warranty_duration` | 14 | 9 | 5 | 5 | 64.3 (37.5 to 90.0) | 64.3 (36.4 to 90.0) | 64.3 (40.0 to 82.8) |
| `insurance` | 31 | 27 | 3 | 4 | 90.0 (78.6 to 100.0) | 87.1 (73.7 to 97.0) | 88.5 (78.3 to 95.9) |
| `covenant_not_to_sue` | 20 | 18 | 9 | 2 | 66.7 (48.1 to 85.7) | 90.0 (75.0 to 100.0) | 76.6 (61.5 to 89.7) |
| `third_party_beneficiary` | 5 (low) | 4 | 18 | 1 | 18.2 (4.2 to 35.3) | 80.0 (33.3 to 100.0) | 29.6 (7.7 to 51.4) |

## Cases skipped, by rule

| Field | Rule | Contracts |
|---|---|---|
| `agreement_date` | passage only | 1 |
| `agreement_date` | redacted | 11 |
| `effective_date` | passage only | 8 |
| `effective_date` | redacted | 9 |
| `expiration_date` | passage only | 19 |
| `expiration_date` | redacted | 5 |
| `renewal_term` | passage only | 3 |
| `notice_to_terminate_renewal` | passage only | 3 |

## Contracts without a record

None.

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| grounding | quote_not_found | error | 8 | 8 |
| consistency | fewer_than_two_parties | warning | 5 | 5 |
| consistency | notice_without_renewal | warning | 3 | 3 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 88 | 91.7 |
| repaired | 6 | 6.2 |
| needs_review | 2 | 2.1 |
| failed | 0 | 0.0 |

**Straight-through rate: 97.9%**. 94 of 96 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 73.1 / 90.0 / 80.7 | 73.1 / 90.0 / 80.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 68.9 / 87.6 / 74.5 | 68.9 / 87.6 / 74.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 81.1 / 80.2 / 80.6 | 81.1 / 80.2 / 80.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 84.0 / 90.1 / 86.9 | 84.0 / 90.1 / 86.9 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 87.0 / 91.3 / 89.1 | 87.0 / 91.3 / 89.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 82.5 / 100.0 / 90.4 | 82.5 / 100.0 / 90.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 92.9 / 91.8 / 92.3 | 92.9 / 91.8 / 92.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 63.6 / 90.0 / 74.5 | 63.6 / 90.0 / 74.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 72.8 / 89.4 / 80.3 | 72.8 / 89.4 / 80.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 2 | 70.5 (66.7 to 73.9) | 96.9 (93.3 to 100.0) | 81.6 (77.8 to 85.0) |
| valid or repaired | 94 | 73.2 (69.4 to 76.2) | 89.8 (87.4 to 92.1) | 80.6 (77.8 to 83.0) |

Records that need review: 2. That is too few to tell whether they are worse than the others.

### What the repairs took

- 8 repairs answered, 7 by a call in this run and 1 from the cache.
- 272,577 tokens in, 255,630 of them cached by the provider, and 29,340 out.
- $0.2193 at list price, $2.28 per 1,000 contracts of the run.
- 25.5 seconds for each call.
