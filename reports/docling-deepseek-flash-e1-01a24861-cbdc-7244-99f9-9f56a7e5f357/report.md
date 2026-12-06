# docling-deepseek-flash on e1

- Run `01a24861-cbdc-7244-99f9-9f56a7e5f357` of configuration `docling-deepseek-flash` on the `e1` list, at commit `957912c4b3207f139722b29ee12fc031e43cd40a`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `docling`.
- Started 2026-12-05 22:44 UTC, ceiling $0.80.
- Contracts answered: **50 of 50** (1 needs_review, 1 repaired, 48 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.2781, $5.56 per 1,000 contracts. Spent in this run: $0.2562; the rest came from the cache.
- Seconds per contract: mean 97.1, median 32.0, 95th percentile 279.8.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 81.9 (78.4 to 84.8) | 85.4 (81.6 to 88.8) | 83.6 (80.4 to 86.3) |
| Macro (mean of the 41 fields) | 79.0 (73.3 to 83.5) | 79.8 (74.8 to 86.8) | 75.8 (69.0 to 80.6) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 90.0 (82.0 to 98.0) | 90.0 (82.0 to 98.0) | 90.0 (82.0 to 98.0) |
| entity_list | 164 | 89.7 (80.9 to 95.4) | 85.4 (71.7 to 94.0) | 87.5 (77.4 to 94.2) |
| date | 101 | 89.0 (83.2 to 94.1) | 88.1 (82.0 to 93.5) | 88.6 (84.2 to 92.6) |
| duration | 23 | 82.1 (64.3 to 96.4) | 100.0 (100.0 to 100.0) | 90.2 (78.3 to 98.2) |
| jurisdiction | 45 | 91.1 (81.8 to 97.9) | 91.1 (81.8 to 97.9) | 91.1 (81.8 to 97.9) |
| clause | 338 | 74.5 (68.5 to 79.3) | 82.2 (77.3 to 86.8) | 78.2 (73.5 to 81.8) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 45 | 5 | 5 | 90.0 (82.0 to 98.0) | 90.0 (82.0 to 98.0) | 90.0 (82.0 to 98.0) |
| `parties` | 164 | 140 | 16 | 24 | 89.7 (80.9 to 95.4) | 85.4 (71.7 to 94.0) | 87.5 (77.4 to 94.2) |
| `agreement_date` | 41 | 36 | 1 | 5 | 97.3 (90.9 to 100.0) | 87.8 (77.3 to 97.5) | 92.3 (85.3 to 97.6) |
| `effective_date` | 31 | 29 | 9 | 2 | 76.3 (62.1 to 88.9) | 93.5 (83.9 to 100.0) | 84.1 (72.7 to 93.0) |
| `expiration_date` | 29 | 24 | 1 | 5 | 96.0 (86.4 to 100.0) | 82.8 (67.9 to 96.4) | 88.9 (78.3 to 96.9) |
| `renewal_term` | 15 | 15 | 2 | 0 | 88.2 (71.4 to 100.0) | 100.0 (100.0 to 100.0) | 93.8 (83.3 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 8 | 3 | 0 | 72.7 (44.4 to 100.0) | 100.0 (100.0 to 100.0) | 84.2 (61.5 to 100.0) |
| `governing_law` | 45 | 41 | 4 | 4 | 91.1 (81.8 to 97.9) | 91.1 (81.8 to 97.9) | 91.1 (81.8 to 97.9) |
| `most_favored_nation` | 3 (low) | 2 | 1 | 1 | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 7 | 7 | 0 | 50.0 (25.0 to 78.6) | 100.0 (100.0 to 100.0) | 66.7 (40.0 to 88.0) |
| `non_compete` | 12 | 10 | 3 | 2 | 76.9 (53.8 to 100.0) | 83.3 (55.6 to 100.0) | 80.0 (57.1 to 94.1) |
| `exclusivity` | 19 | 17 | 5 | 2 | 77.3 (57.9 to 93.1) | 89.5 (73.7 to 100.0) | 82.9 (68.4 to 93.0) |
| `no_solicit_of_customers` | 4 (low) | 4 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 5 | 1 | 0 | 83.3 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 90.9 (66.7 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 9 | 3 | 2 | 75.0 (45.5 to 100.0) | 81.8 (54.5 to 100.0) | 78.3 (53.3 to 93.3) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 5 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `change_of_control` | 10 | 9 | 1 | 1 | 90.0 (66.7 to 100.0) | 90.0 (66.7 to 100.0) | 90.0 (72.7 to 100.0) |
| `anti_assignment` | 32 | 32 | 3 | 0 | 91.4 (81.1 to 100.0) | 100.0 (100.0 to 100.0) | 95.5 (89.6 to 100.0) |
| `revenue_or_profit_sharing` | 20 | 15 | 4 | 5 | 78.9 (58.3 to 95.0) | 75.0 (52.9 to 92.9) | 76.9 (58.1 to 88.9) |
| `price_restrictions` | 2 (low) | 2 | 11 | 0 | 15.4 (0.0 to 37.5) | 100.0 (100.0 to 100.0) | 26.7 (0.0 to 54.5) |
| `minimum_commitment` | 17 | 10 | 2 | 7 | 83.3 (57.1 to 100.0) | 58.8 (35.7 to 80.0) | 69.0 (45.2 to 85.7) |
| `volume_restriction` | 8 (low) | 3 | 2 | 5 | 60.0 (0.0 to 100.0) | 37.5 (0.0 to 71.4) | 46.2 (0.0 to 75.0) |
| `ip_ownership_assignment` | 8 (low) | 8 | 1 | 0 | 88.9 (66.7 to 100.0) | 100.0 (100.0 to 100.0) | 94.1 (80.0 to 100.0) |
| `joint_ip_ownership` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `license_grant` | 21 | 20 | 2 | 1 | 90.9 (76.9 to 100.0) | 95.2 (84.2 to 100.0) | 93.0 (83.3 to 100.0) |
| `non_transferable_license` | 12 | 10 | 4 | 2 | 71.4 (46.7 to 92.9) | 83.3 (61.5 to 100.0) | 76.9 (57.1 to 92.9) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 5 | 0 | 2 | 100.0 (100.0 to 100.0) | 71.4 (33.3 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 16 | 24 | 0 | 40.0 (25.0 to 54.8) | 100.0 (100.0 to 100.0) | 57.1 (40.0 to 70.8) |
| `audit_rights` | 25 | 24 | 1 | 1 | 96.0 (87.0 to 100.0) | 96.0 (87.0 to 100.0) | 96.0 (89.4 to 100.0) |
| `uncapped_liability` | 6 (low) | 5 | 9 | 1 | 35.7 (10.0 to 61.5) | 83.3 (45.5 to 100.0) | 50.0 (16.7 to 74.1) |
| `cap_on_liability` | 28 | 17 | 2 | 11 | 89.5 (73.7 to 100.0) | 60.7 (44.0 to 79.3) | 72.3 (57.8 to 85.7) |
| `liquidated_damages` | 11 | 9 | 1 | 2 | 90.0 (66.7 to 100.0) | 81.8 (54.5 to 100.0) | 85.7 (66.7 to 100.0) |
| `warranty_duration` | 7 (low) | 3 | 2 | 4 | 60.0 (0.0 to 100.0) | 42.9 (0.0 to 80.0) | 50.0 (0.0 to 80.0) |
| `insurance` | 15 | 13 | 0 | 2 | 100.0 (100.0 to 100.0) | 86.7 (66.7 to 100.0) | 92.9 (80.0 to 100.0) |
| `covenant_not_to_sue` | 12 | 9 | 2 | 3 | 81.8 (54.5 to 100.0) | 75.0 (50.0 to 100.0) | 78.3 (57.1 to 95.2) |
| `third_party_beneficiary` | 4 (low) | 4 | 2 | 0 | 66.7 (25.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (40.0 to 100.0) |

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
| grounding | quote_not_found | error | 4 | 2 |
| consistency | notice_without_renewal | warning | 1 | 1 |
| grounding | quote_misread | warning | 2 | 2 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 48 | 96.0 |
| repaired | 1 | 2.0 |
| needs_review | 1 | 2.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 98.0%**. 49 of 50 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 81.9 / 85.4 / 83.6 | 81.9 / 85.4 / 83.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 79.0 / 79.8 / 75.8 | 79.0 / 79.8 / 75.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 90.0 / 90.0 / 90.0 | 90.0 / 90.0 / 90.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 89.7 / 85.4 / 87.5 | 89.7 / 85.4 / 87.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 89.0 / 88.1 / 88.6 | 89.0 / 88.1 / 88.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 82.1 / 100.0 / 90.2 | 82.1 / 100.0 / 90.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 91.1 / 91.1 / 91.1 | 91.1 / 91.1 / 91.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 74.5 / 82.2 / 78.2 | 74.5 / 82.2 / 78.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 83.0 / 91.7 / 87.1 | 83.0 / 91.7 / 87.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 1 | 86.7 (86.7 to 86.7) | 89.7 (89.7 to 89.7) | 88.1 (88.1 to 88.1) |
| valid or repaired | 49 | 81.7 (78.3 to 84.9) | 85.3 (81.0 to 89.2) | 83.5 (80.2 to 86.6) |

Records that need review: 1. That is too few to tell whether they are worse than the others.

### What the repairs took

- 2 repairs answered, 2 by a call in this run and 0 from the cache.
- 80,311 tokens in, 73,742 of them cached by the provider, and 5,681 out.
- $0.0092 at list price, $0.18 per 1,000 contracts of the run.
- 10.8 seconds for each call.
