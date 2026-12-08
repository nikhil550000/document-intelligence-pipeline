# pdfium-deepseek-flash-split on dev-long

- Run `01a253f5-f769-790a-884e-9bdfca8b8330` of configuration `pdfium-deepseek-flash-split` on the `dev-long` list, at commit `867d300494fb7c70dbb5e767ae9d75234eb18d7b`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-08 04:42 UTC, ceiling $1.50.
- Contracts answered: **70 of 70** (2 needs_review, 68 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.8823, $12.60 per 1,000 contracts. Spent in this run: $0.8823; the rest came from the cache.
- Seconds per contract: mean 23.9, median 18.0, 95th percentile 65.9.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 79.5 (76.4 to 82.3) | 87.2 (84.7 to 89.5) | 83.2 (80.9 to 85.3) |
| Macro (mean of the 41 fields) | 77.5 (73.6 to 80.4) | 83.8 (79.3 to 87.7) | 78.1 (72.4 to 80.8) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 70 | 88.6 (81.4 to 95.7) | 88.6 (81.4 to 95.7) | 88.6 (81.4 to 95.7) |
| entity_list | 201 | 83.1 (70.7 to 91.4) | 90.5 (80.2 to 97.0) | 86.7 (77.2 to 92.8) |
| date | 140 | 89.6 (84.4 to 94.1) | 85.7 (79.7 to 91.2) | 87.6 (83.2 to 91.5) |
| duration | 37 | 82.2 (69.0 to 93.5) | 100.0 (100.0 to 100.0) | 90.2 (81.6 to 96.6) |
| jurisdiction | 69 | 95.7 (90.0 to 100.0) | 95.7 (90.0 to 100.0) | 95.7 (90.0 to 100.0) |
| clause | 584 | 73.5 (69.9 to 76.7) | 84.4 (81.3 to 87.0) | 78.6 (75.8 to 81.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 70 | 62 | 8 | 8 | 88.6 (81.4 to 95.7) | 88.6 (81.4 to 95.7) | 88.6 (81.4 to 95.7) |
| `parties` | 201 | 182 | 37 | 19 | 83.1 (70.7 to 91.4) | 90.5 (80.2 to 97.0) | 86.7 (77.2 to 92.8) |
| `agreement_date` | 52 | 47 | 4 | 5 | 92.2 (83.7 to 98.1) | 90.4 (81.8 to 98.0) | 91.3 (83.6 to 97.2) |
| `effective_date` | 45 | 43 | 7 | 2 | 86.0 (75.6 to 94.4) | 95.6 (89.1 to 100.0) | 90.5 (83.9 to 95.9) |
| `expiration_date` | 43 | 30 | 3 | 13 | 90.9 (79.3 to 100.0) | 69.8 (54.1 to 82.9) | 78.9 (66.7 to 88.6) |
| `renewal_term` | 23 | 23 | 1 | 0 | 95.8 (85.7 to 100.0) | 100.0 (100.0 to 100.0) | 97.9 (92.3 to 100.0) |
| `notice_to_terminate_renewal` | 14 | 14 | 7 | 0 | 66.7 (46.2 to 85.7) | 100.0 (100.0 to 100.0) | 80.0 (63.2 to 92.3) |
| `governing_law` | 69 | 66 | 3 | 3 | 95.7 (90.0 to 100.0) | 95.7 (90.0 to 100.0) | 95.7 (90.0 to 100.0) |
| `most_favored_nation` | 4 (low) | 3 | 0 | 1 | 100.0 (100.0 to 100.0) | 75.0 (0.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `competitive_restriction_exception` | 12 | 11 | 16 | 1 | 40.7 (21.4 to 60.0) | 91.7 (72.7 to 100.0) | 56.4 (33.3 to 73.7) |
| `non_compete` | 19 | 17 | 4 | 2 | 81.0 (63.2 to 95.7) | 89.5 (75.0 to 100.0) | 85.0 (70.6 to 95.5) |
| `exclusivity` | 27 | 26 | 7 | 1 | 78.8 (63.6 to 93.3) | 96.3 (88.0 to 100.0) | 86.7 (75.6 to 95.2) |
| `no_solicit_of_customers` | 7 (low) | 5 | 2 | 2 | 71.4 (33.3 to 100.0) | 71.4 (30.0 to 100.0) | 71.4 (33.3 to 94.1) |
| `no_solicit_of_employees` | 7 (low) | 7 | 2 | 0 | 77.8 (42.9 to 100.0) | 100.0 (100.0 to 100.0) | 87.5 (60.0 to 100.0) |
| `non_disparagement` | 3 (low) | 2 | 3 | 1 | 40.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 50.0 (0.0 to 85.7) |
| `termination_for_convenience` | 24 | 21 | 8 | 3 | 72.4 (55.6 to 88.6) | 87.5 (73.1 to 100.0) | 79.2 (65.3 to 90.6) |
| `right_of_first_refusal_offer_or_negotiation` | 11 | 11 | 1 | 0 | 91.7 (72.7 to 100.0) | 100.0 (100.0 to 100.0) | 95.7 (84.2 to 100.0) |
| `change_of_control` | 20 | 16 | 4 | 4 | 80.0 (61.9 to 95.7) | 80.0 (60.0 to 95.0) | 80.0 (63.8 to 91.9) |
| `anti_assignment` | 57 | 56 | 5 | 1 | 91.8 (84.5 to 98.3) | 98.2 (94.4 to 100.0) | 94.9 (90.3 to 98.4) |
| `revenue_or_profit_sharing` | 30 | 22 | 4 | 8 | 84.6 (70.4 to 96.3) | 73.3 (56.7 to 88.5) | 78.6 (65.5 to 88.9) |
| `price_restrictions` | 3 (low) | 3 | 17 | 0 | 15.0 (0.0 to 33.3) | 100.0 (100.0 to 100.0) | 26.1 (0.0 to 50.0) |
| `minimum_commitment` | 28 | 18 | 2 | 10 | 90.0 (75.0 to 100.0) | 64.3 (45.8 to 82.6) | 75.0 (59.3 to 87.0) |
| `volume_restriction` | 14 | 4 | 5 | 10 | 44.4 (11.1 to 80.0) | 28.6 (7.1 to 53.8) | 34.8 (9.1 to 58.3) |
| `ip_ownership_assignment` | 18 | 18 | 8 | 0 | 69.2 (51.9 to 88.0) | 100.0 (100.0 to 100.0) | 81.8 (68.3 to 93.6) |
| `joint_ip_ownership` | 8 (low) | 5 | 1 | 3 | 83.3 (44.4 to 100.0) | 62.5 (25.0 to 100.0) | 71.4 (33.3 to 93.3) |
| `license_grant` | 36 | 34 | 9 | 2 | 79.1 (67.4 to 91.1) | 94.4 (86.1 to 100.0) | 86.1 (77.9 to 94.0) |
| `non_transferable_license` | 22 | 18 | 4 | 4 | 81.8 (64.5 to 95.8) | 81.8 (65.0 to 95.5) | 81.8 (66.7 to 92.6) |
| `affiliate_license_licensor` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `affiliate_license_licensee` | 6 (low) | 5 | 1 | 1 | 83.3 (50.0 to 100.0) | 83.3 (50.0 to 100.0) | 83.3 (50.0 to 100.0) |
| `unlimited_license` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 11 | 9 | 1 | 2 | 90.0 (66.7 to 100.0) | 81.8 (55.6 to 100.0) | 85.7 (63.2 to 100.0) |
| `source_code_escrow` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 33 | 33 | 32 | 0 | 50.8 (38.5 to 63.1) | 100.0 (100.0 to 100.0) | 67.3 (55.6 to 77.4) |
| `audit_rights` | 38 | 37 | 1 | 1 | 97.4 (91.7 to 100.0) | 97.4 (90.9 to 100.0) | 97.4 (93.0 to 100.0) |
| `uncapped_liability` | 12 | 9 | 18 | 3 | 33.3 (16.7 to 50.0) | 75.0 (45.5 to 100.0) | 46.2 (25.0 to 63.4) |
| `cap_on_liability` | 47 | 32 | 3 | 15 | 91.4 (80.6 to 100.0) | 68.1 (54.9 to 80.9) | 78.0 (66.7 to 87.0) |
| `liquidated_damages` | 16 | 12 | 6 | 4 | 66.7 (43.8 to 86.7) | 75.0 (53.8 to 94.1) | 70.6 (50.0 to 86.7) |
| `warranty_duration` | 12 | 10 | 3 | 2 | 76.9 (50.0 to 100.0) | 83.3 (58.3 to 100.0) | 80.0 (58.8 to 95.2) |
| `insurance` | 28 | 25 | 1 | 3 | 96.2 (87.1 to 100.0) | 89.3 (75.9 to 100.0) | 92.6 (83.7 to 98.4) |
| `covenant_not_to_sue` | 19 | 14 | 5 | 5 | 73.7 (55.0 to 93.8) | 73.7 (52.6 to 92.9) | 73.7 (56.2 to 87.5) |
| `third_party_beneficiary` | 4 (low) | 4 | 5 | 0 | 44.4 (12.5 to 77.8) | 100.0 (100.0 to 100.0) | 61.5 (22.2 to 87.5) |

## Cases skipped, by rule

| Field | Rule | Contracts |
|---|---|---|
| `agreement_date` | redacted | 11 |
| `effective_date` | passage only | 5 |
| `effective_date` | redacted | 9 |
| `expiration_date` | passage only | 15 |
| `expiration_date` | redacted | 5 |
| `renewal_term` | passage only | 3 |
| `notice_to_terminate_renewal` | passage only | 2 |

## Contracts without a record

None.

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| grounding | quote_not_found | error | 3 | 2 |
| consistency | fewer_than_two_parties | warning | 40 | 8 |
| consistency | notice_without_renewal | warning | 4 | 4 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 68 | 97.1 |
| repaired | 0 | 0.0 |
| needs_review | 2 | 2.9 |
| failed | 0 | 0.0 |

**Straight-through rate: 97.1%**. 68 of 70 contracts ended valid or repaired, and need no reviewer.

Split into parts, as too long for one request: 70 contracts, in 323 parts, at most 17 in one. Each part was answered and checked on its own, and the merged record checked again.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 79.5 / 87.2 / 83.2 | 79.5 / 87.2 / 83.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 77.5 / 83.8 / 78.1 | 77.5 / 83.8 / 78.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 88.6 / 88.6 / 88.6 | 88.6 / 88.6 / 88.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 83.1 / 90.5 / 86.7 | 83.1 / 90.5 / 86.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 89.6 / 85.7 / 87.6 | 89.6 / 85.7 / 87.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 82.2 / 100.0 / 90.2 | 82.2 / 100.0 / 90.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 95.7 / 95.7 / 95.7 | 95.7 / 95.7 / 95.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 73.5 / 84.4 / 78.6 | 73.5 / 84.4 / 78.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 68.2 / 93.8 / 78.9 | 68.2 / 93.8 / 78.9 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 2 | 68.2 (66.7 to 70.0) | 93.8 (93.3 to 94.1) | 78.9 (78.0 to 80.0) |
| valid or repaired | 68 | 79.9 (76.8 to 82.8) | 87.0 (84.3 to 89.3) | 83.3 (80.9 to 85.5) |

Records that need review: 2. That is too few to tell whether they are worse than the others.

### What the repairs took

- 3 repairs answered, 3 by a call in this run and 0 from the cache.
- 35,628 tokens in, 29,332 of them cached by the provider, and 3,333 out.
- $0.0061 at list price, $0.09 per 1,000 contracts of the run.
- 5.1 seconds for each call.
