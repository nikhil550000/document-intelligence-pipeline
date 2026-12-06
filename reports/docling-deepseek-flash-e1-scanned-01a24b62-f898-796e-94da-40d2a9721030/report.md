# docling-deepseek-flash on e1-scanned

- Run `01a24b62-f898-796e-94da-40d2a9721030` of configuration `docling-deepseek-flash` on the `e1-scanned` list, at commit `957912c4b3207f139722b29ee12fc031e43cd40a`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `docling`.
- Started 2026-12-06 12:45 UTC, ceiling $0.80.
- Contracts answered: **50 of 50** (2 needs_review, 5 repaired, 43 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.2850, $5.70 per 1,000 contracts. Spent in this run: $0.2640; the rest came from the cache.
- Seconds per contract: mean 307.7, median 179.1, 95th percentile 1097.6.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 81.9 (78.4 to 84.9) | 78.9 (74.5 to 82.9) | 80.4 (76.9 to 83.2) |
| Macro (mean of the 41 fields) | 80.0 (74.5 to 84.3) | 72.9 (67.3 to 80.5) | 72.7 (65.6 to 77.3) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 87.0 (75.6 to 95.7) | 80.0 (68.0 to 90.0) | 83.3 (71.7 to 92.8) |
| entity_list | 164 | 87.7 (78.8 to 93.5) | 82.9 (69.4 to 91.4) | 85.3 (75.1 to 91.9) |
| date | 101 | 88.3 (82.1 to 94.7) | 67.3 (55.3 to 78.4) | 76.4 (67.5 to 84.2) |
| duration | 23 | 80.0 (62.5 to 94.4) | 87.0 (74.1 to 100.0) | 83.3 (71.1 to 92.6) |
| jurisdiction | 45 | 95.2 (87.8 to 100.0) | 88.9 (78.7 to 97.7) | 92.0 (83.9 to 98.8) |
| clause | 338 | 75.7 (70.3 to 80.3) | 78.4 (72.6 to 83.5) | 77.0 (72.3 to 80.7) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 40 | 6 | 10 | 87.0 (75.6 to 95.7) | 80.0 (68.0 to 90.0) | 83.3 (71.7 to 92.8) |
| `parties` | 164 | 136 | 19 | 28 | 87.7 (78.8 to 93.5) | 82.9 (69.4 to 91.4) | 85.3 (75.1 to 91.9) |
| `agreement_date` | 41 | 27 | 2 | 14 | 93.1 (82.4 to 100.0) | 65.9 (50.0 to 79.6) | 77.1 (63.8 to 87.2) |
| `effective_date` | 31 | 23 | 6 | 8 | 79.3 (62.9 to 93.1) | 74.2 (58.6 to 88.2) | 76.7 (63.3 to 87.5) |
| `expiration_date` | 29 | 18 | 1 | 11 | 94.7 (81.8 to 100.0) | 62.1 (42.9 to 79.3) | 75.0 (57.8 to 86.8) |
| `renewal_term` | 15 | 14 | 1 | 1 | 93.3 (77.8 to 100.0) | 93.3 (77.8 to 100.0) | 93.3 (81.8 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 6 | 4 | 2 | 60.0 (28.6 to 88.9) | 75.0 (40.0 to 100.0) | 66.7 (33.3 to 88.0) |
| `governing_law` | 45 | 40 | 2 | 5 | 95.2 (87.8 to 100.0) | 88.9 (78.7 to 97.7) | 92.0 (83.9 to 98.8) |
| `most_favored_nation` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 6 | 6 | 1 | 50.0 (22.2 to 81.8) | 85.7 (50.0 to 100.0) | 63.2 (30.8 to 85.7) |
| `non_compete` | 12 | 10 | 3 | 2 | 76.9 (53.8 to 100.0) | 83.3 (55.6 to 100.0) | 80.0 (57.1 to 94.1) |
| `exclusivity` | 19 | 15 | 4 | 4 | 78.9 (57.1 to 95.0) | 78.9 (58.3 to 95.5) | 78.9 (61.5 to 91.7) |
| `no_solicit_of_customers` | 4 (low) | 3 | 0 | 1 | 100.0 (100.0 to 100.0) | 75.0 (0.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 5 | 1 | 0 | 83.3 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 90.9 (66.7 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 8 | 3 | 3 | 72.7 (42.9 to 100.0) | 72.7 (40.0 to 100.0) | 72.7 (45.5 to 90.9) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 3 | 0 | 2 | 100.0 (100.0 to 100.0) | 60.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) |
| `change_of_control` | 10 | 9 | 1 | 1 | 90.0 (66.7 to 100.0) | 90.0 (66.7 to 100.0) | 90.0 (72.7 to 100.0) |
| `anti_assignment` | 32 | 31 | 3 | 1 | 91.2 (80.6 to 100.0) | 96.9 (89.7 to 100.0) | 93.9 (86.8 to 98.7) |
| `revenue_or_profit_sharing` | 20 | 16 | 3 | 4 | 84.2 (64.7 to 100.0) | 80.0 (60.0 to 95.2) | 82.1 (66.7 to 93.0) |
| `price_restrictions` | 2 (low) | 2 | 9 | 0 | 18.2 (0.0 to 42.9) | 100.0 (100.0 to 100.0) | 30.8 (0.0 to 60.0) |
| `minimum_commitment` | 17 | 10 | 2 | 7 | 83.3 (57.1 to 100.0) | 58.8 (35.7 to 80.0) | 69.0 (45.2 to 85.7) |
| `volume_restriction` | 8 (low) | 3 | 1 | 5 | 75.0 (20.0 to 100.0) | 37.5 (0.0 to 71.4) | 50.0 (0.0 to 80.0) |
| `ip_ownership_assignment` | 8 (low) | 8 | 1 | 0 | 88.9 (66.7 to 100.0) | 100.0 (100.0 to 100.0) | 94.1 (80.0 to 100.0) |
| `joint_ip_ownership` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `license_grant` | 21 | 20 | 3 | 1 | 87.0 (71.4 to 100.0) | 95.2 (84.2 to 100.0) | 90.9 (80.0 to 98.0) |
| `non_transferable_license` | 12 | 10 | 4 | 2 | 71.4 (46.7 to 92.9) | 83.3 (61.5 to 100.0) | 76.9 (57.1 to 92.9) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 5 | 0 | 2 | 100.0 (100.0 to 100.0) | 71.4 (33.3 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 16 | 23 | 0 | 41.0 (25.6 to 55.6) | 100.0 (100.0 to 100.0) | 58.2 (40.8 to 71.4) |
| `audit_rights` | 25 | 24 | 0 | 1 | 100.0 (100.0 to 100.0) | 96.0 (87.0 to 100.0) | 98.0 (93.0 to 100.0) |
| `uncapped_liability` | 6 (low) | 3 | 8 | 3 | 27.3 (0.0 to 57.1) | 50.0 (0.0 to 100.0) | 35.3 (0.0 to 63.2) |
| `cap_on_liability` | 28 | 16 | 2 | 12 | 88.9 (72.7 to 100.0) | 57.1 (40.0 to 75.0) | 69.6 (53.3 to 83.0) |
| `liquidated_damages` | 11 | 9 | 1 | 2 | 90.0 (66.7 to 100.0) | 81.8 (54.5 to 100.0) | 85.7 (66.7 to 100.0) |
| `warranty_duration` | 7 (low) | 3 | 1 | 4 | 75.0 (25.0 to 100.0) | 42.9 (0.0 to 80.0) | 54.5 (0.0 to 85.7) |
| `insurance` | 15 | 13 | 0 | 2 | 100.0 (100.0 to 100.0) | 86.7 (66.7 to 100.0) | 92.9 (80.0 to 100.0) |
| `covenant_not_to_sue` | 12 | 7 | 2 | 5 | 77.8 (45.5 to 100.0) | 58.3 (28.6 to 87.5) | 66.7 (37.5 to 87.5) |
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
| grounding | quote_not_found | error | 16 | 7 |
| consistency | fewer_than_two_parties | warning | 1 | 1 |
| consistency | notice_without_renewal | warning | 4 | 4 |
| grounding | quote_misread | warning | 12 | 7 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 43 | 86.0 |
| repaired | 5 | 10.0 |
| needs_review | 2 | 4.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 96.0%**. 48 of 50 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 40 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 81.8 / 78.9 / 80.3 | 81.9 / 78.9 / 80.4 | +0.1 (+0.0 to +0.4) | +0.0 (+0.0 to +0.0) | +0.1 (+0.0 to +0.2) |
| Macro | 80.0 / 72.9 / 72.7 | 80.0 / 72.9 / 72.7 | +0.1 (+0.0 to +0.2) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.1) |
| text | 87.0 / 80.0 / 83.3 | 87.0 / 80.0 / 83.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 87.7 / 82.9 / 85.3 | 87.7 / 82.9 / 85.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 88.3 / 67.3 / 76.4 | 88.3 / 67.3 / 76.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 80.0 / 87.0 / 83.3 | 80.0 / 87.0 / 83.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 93.0 / 88.9 / 90.9 | 95.2 / 88.9 / 92.0 | +2.2 (+0.0 to +7.3) | +0.0 (+0.0 to +0.0) | +1.0 (+0.0 to +3.3) |
| clause | 75.7 / 78.4 / 77.0 | 75.7 / 78.4 / 77.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `governing_law` | 93.0 / 88.9 / 90.9 | 95.2 / 88.9 / 92.0 | +2.2 (+0.0 to +7.3) | +0.0 (+0.0 to +0.0) | +1.0 (+0.0 to +3.3) |
| Micro, only the contracts with a repair | 78.5 / 79.2 / 78.8 | 79.2 / 79.2 / 79.2 | +0.7 (+0.0 to +2.2) | +0.0 (+0.0 to +0.0) | +0.3 (+0.0 to +1.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 2 | 76.9 (63.6 to 86.7) | 80.0 (70.0 to 86.7) | 78.4 (66.7 to 86.7) |
| valid or repaired | 48 | 82.1 (78.6 to 85.1) | 78.9 (73.9 to 83.7) | 80.4 (76.9 to 83.6) |

Records that need review: 2. That is too few to tell whether they are worse than the others.

### What the repairs took

- 7 repairs answered, 7 by a call in this run and 0 from the cache.
- 161,918 tokens in, 146,508 of them cached by the provider, and 12,600 out.
- $0.0206 at list price, $0.41 per 1,000 contracts of the run.
- 7.8 seconds for each call.
