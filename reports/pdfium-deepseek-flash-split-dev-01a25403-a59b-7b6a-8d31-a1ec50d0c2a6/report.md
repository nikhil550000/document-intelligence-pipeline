# pdfium-deepseek-flash-split on dev

- Run `01a25403-a59b-7b6a-8d31-a1ec50d0c2a6` of configuration `pdfium-deepseek-flash-split` on the `dev` list, at commit `867d300494fb7c70dbb5e767ae9d75234eb18d7b`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-08 04:57 UTC, ceiling $0.10.
- Contracts answered: **96 of 96** (2 needs_review, 1 repaired, 93 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.9503, $9.90 per 1,000 contracts. Spent in this run: $0.0000; the rest came from the cache.
- Seconds per contract: mean 0.1, median 0.1, 95th percentile 0.4.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 79.3 (76.5 to 82.0) | 87.9 (85.5 to 89.8) | 83.3 (81.2 to 85.3) |
| Macro (mean of the 41 fields) | 76.9 (73.2 to 80.0) | 84.6 (80.7 to 88.4) | 78.1 (73.3 to 80.4) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 96 | 90.6 (84.4 to 95.8) | 90.6 (84.4 to 95.8) | 90.6 (84.4 to 95.8) |
| entity_list | 273 | 84.7 (75.2 to 91.2) | 91.2 (82.7 to 96.3) | 87.8 (80.2 to 92.9) |
| date | 184 | 89.8 (85.5 to 94.0) | 85.9 (80.9 to 90.3) | 87.8 (84.2 to 91.2) |
| duration | 47 | 83.9 (72.4 to 93.5) | 100.0 (100.0 to 100.0) | 91.3 (84.0 to 96.7) |
| jurisdiction | 85 | 95.2 (90.1 to 100.0) | 94.1 (88.4 to 98.8) | 94.7 (89.6 to 98.9) |
| clause | 659 | 71.4 (67.6 to 74.7) | 85.0 (82.4 to 87.4) | 77.6 (74.9 to 80.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 96 | 87 | 9 | 9 | 90.6 (84.4 to 95.8) | 90.6 (84.4 to 95.8) | 90.6 (84.4 to 95.8) |
| `parties` | 273 | 249 | 45 | 24 | 84.7 (75.2 to 91.2) | 91.2 (82.7 to 96.3) | 87.8 (80.2 to 92.9) |
| `agreement_date` | 74 | 64 | 4 | 10 | 94.1 (88.4 to 98.7) | 86.5 (78.9 to 94.3) | 90.1 (84.6 to 95.4) |
| `effective_date` | 57 | 55 | 11 | 2 | 83.3 (73.8 to 91.9) | 96.5 (90.9 to 100.0) | 89.4 (83.3 to 94.6) |
| `expiration_date` | 53 | 39 | 3 | 14 | 92.9 (84.0 to 100.0) | 73.6 (61.1 to 84.9) | 82.1 (72.9 to 90.3) |
| `renewal_term` | 29 | 29 | 2 | 0 | 93.5 (83.3 to 100.0) | 100.0 (100.0 to 100.0) | 96.7 (90.9 to 100.0) |
| `notice_to_terminate_renewal` | 18 | 18 | 7 | 0 | 72.0 (53.8 to 88.9) | 100.0 (100.0 to 100.0) | 83.7 (70.0 to 94.1) |
| `governing_law` | 85 | 80 | 4 | 5 | 95.2 (90.1 to 100.0) | 94.1 (88.4 to 98.8) | 94.7 (89.6 to 98.9) |
| `most_favored_nation` | 4 (low) | 3 | 0 | 1 | 100.0 (100.0 to 100.0) | 75.0 (0.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `competitive_restriction_exception` | 13 | 12 | 20 | 1 | 37.5 (21.4 to 55.6) | 92.3 (73.3 to 100.0) | 53.3 (34.3 to 70.6) |
| `non_compete` | 23 | 21 | 8 | 2 | 72.4 (55.2 to 87.5) | 91.3 (76.9 to 100.0) | 80.8 (66.7 to 91.2) |
| `exclusivity` | 32 | 31 | 9 | 1 | 77.5 (64.7 to 89.5) | 96.9 (90.2 to 100.0) | 86.1 (76.9 to 93.7) |
| `no_solicit_of_customers` | 8 (low) | 6 | 3 | 2 | 66.7 (33.3 to 100.0) | 75.0 (37.5 to 100.0) | 70.6 (36.4 to 90.9) |
| `no_solicit_of_employees` | 8 (low) | 8 | 2 | 0 | 80.0 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 88.9 (66.7 to 100.0) |
| `non_disparagement` | 3 (low) | 2 | 3 | 1 | 40.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 50.0 (0.0 to 88.9) |
| `termination_for_convenience` | 29 | 26 | 9 | 3 | 74.3 (60.7 to 88.2) | 89.7 (78.6 to 100.0) | 81.2 (70.0 to 90.9) |
| `right_of_first_refusal_offer_or_negotiation` | 12 | 12 | 1 | 0 | 92.3 (75.0 to 100.0) | 100.0 (100.0 to 100.0) | 96.0 (85.7 to 100.0) |
| `change_of_control` | 21 | 17 | 4 | 4 | 81.0 (64.0 to 96.0) | 81.0 (64.0 to 96.0) | 81.0 (66.7 to 92.3) |
| `anti_assignment` | 68 | 67 | 5 | 1 | 93.1 (87.0 to 98.5) | 98.5 (95.3 to 100.0) | 95.7 (92.1 to 98.6) |
| `revenue_or_profit_sharing` | 35 | 26 | 5 | 9 | 83.9 (70.0 to 96.2) | 74.3 (58.1 to 87.8) | 78.8 (65.6 to 88.6) |
| `price_restrictions` | 3 (low) | 3 | 21 | 0 | 12.5 (0.0 to 26.3) | 100.0 (100.0 to 100.0) | 22.2 (0.0 to 41.7) |
| `minimum_commitment` | 31 | 19 | 3 | 12 | 86.4 (70.0 to 100.0) | 61.3 (43.3 to 78.4) | 71.7 (55.6 to 84.1) |
| `volume_restriction` | 18 | 6 | 6 | 12 | 50.0 (18.2 to 80.0) | 33.3 (11.1 to 56.5) | 40.0 (14.3 to 60.5) |
| `ip_ownership_assignment` | 21 | 21 | 11 | 0 | 65.6 (48.6 to 81.1) | 100.0 (100.0 to 100.0) | 79.2 (65.5 to 89.6) |
| `joint_ip_ownership` | 8 (low) | 5 | 1 | 3 | 83.3 (40.0 to 100.0) | 62.5 (25.0 to 100.0) | 71.4 (33.3 to 93.3) |
| `license_grant` | 41 | 39 | 10 | 2 | 79.6 (68.3 to 90.6) | 95.1 (87.8 to 100.0) | 86.7 (78.6 to 93.1) |
| `non_transferable_license` | 24 | 20 | 4 | 4 | 83.3 (66.7 to 96.2) | 83.3 (66.7 to 96.3) | 83.3 (69.6 to 93.9) |
| `affiliate_license_licensor` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `affiliate_license_licensee` | 7 (low) | 6 | 1 | 1 | 85.7 (50.0 to 100.0) | 85.7 (50.0 to 100.0) | 85.7 (60.0 to 100.0) |
| `unlimited_license` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 13 | 11 | 1 | 2 | 91.7 (71.4 to 100.0) | 84.6 (62.5 to 100.0) | 88.0 (70.6 to 100.0) |
| `source_code_escrow` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 35 | 35 | 44 | 0 | 44.3 (33.8 to 55.7) | 100.0 (100.0 to 100.0) | 61.4 (50.5 to 71.6) |
| `audit_rights` | 42 | 41 | 1 | 1 | 97.6 (91.9 to 100.0) | 97.6 (92.0 to 100.0) | 97.6 (93.8 to 100.0) |
| `uncapped_liability` | 12 | 9 | 24 | 3 | 27.3 (12.1 to 42.9) | 75.0 (50.0 to 100.0) | 40.0 (20.5 to 56.6) |
| `cap_on_liability` | 51 | 35 | 3 | 16 | 92.1 (82.5 to 100.0) | 68.6 (56.8 to 80.4) | 78.7 (69.0 to 87.5) |
| `liquidated_damages` | 18 | 14 | 7 | 4 | 66.7 (45.0 to 86.7) | 77.8 (58.3 to 94.7) | 71.8 (53.7 to 85.7) |
| `warranty_duration` | 14 | 11 | 5 | 3 | 68.8 (44.4 to 91.7) | 78.6 (53.8 to 100.0) | 73.3 (52.6 to 88.9) |
| `insurance` | 31 | 28 | 1 | 3 | 96.6 (88.5 to 100.0) | 90.3 (77.4 to 100.0) | 93.3 (84.7 to 98.6) |
| `covenant_not_to_sue` | 20 | 14 | 7 | 6 | 66.7 (47.1 to 88.0) | 70.0 (50.0 to 89.5) | 68.3 (51.3 to 83.3) |
| `third_party_beneficiary` | 5 (low) | 5 | 5 | 0 | 50.0 (18.2 to 83.3) | 100.0 (100.0 to 100.0) | 66.7 (30.8 to 90.9) |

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
| grounding | quote_not_found | error | 4 | 3 |
| consistency | fewer_than_two_parties | warning | 40 | 8 |
| consistency | notice_without_renewal | warning | 4 | 4 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 93 | 96.9 |
| repaired | 1 | 1.0 |
| needs_review | 2 | 2.1 |
| failed | 0 | 0.0 |

**Straight-through rate: 97.9%**. 94 of 96 contracts ended valid or repaired, and need no reviewer.

Split into parts, as too long for one request: 70 contracts, in 323 parts, at most 17 in one. Each part was answered and checked on its own, and the merged record checked again.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 79.3 / 87.9 / 83.3 | 79.3 / 87.9 / 83.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 76.9 / 84.6 / 78.1 | 76.9 / 84.6 / 78.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 90.6 / 90.6 / 90.6 | 90.6 / 90.6 / 90.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 84.7 / 91.2 / 87.8 | 84.7 / 91.2 / 87.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 89.8 / 85.9 / 87.8 | 89.8 / 85.9 / 87.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 83.9 / 100.0 / 91.3 | 83.9 / 100.0 / 91.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 95.2 / 94.1 / 94.7 | 95.2 / 94.1 / 94.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 71.4 / 85.0 / 77.6 | 71.4 / 85.0 / 77.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 66.7 / 89.5 / 76.4 | 66.7 / 89.5 / 76.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 2 | 68.2 (66.7 to 70.0) | 93.8 (93.3 to 94.1) | 78.9 (78.0 to 80.0) |
| valid or repaired | 94 | 79.6 (76.7 to 82.1) | 87.7 (85.5 to 89.8) | 83.5 (81.2 to 85.3) |

Records that need review: 2. That is too few to tell whether they are worse than the others.

### What the repairs took

- 4 repairs answered, 0 by a call in this run and 4 from the cache.
- 44,353 tokens in, 29,332 of them cached by the provider, and 4,347 out.
- $0.0099 at list price, $0.10 per 1,000 contracts of the run.
