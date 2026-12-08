# pdfium-deepseek-flash on dev-long

- Run `01a25403-3733-7fb2-ae3c-5a0bef22c371` of configuration `pdfium-deepseek-flash` on the `dev-long` list, at commit `867d300494fb7c70dbb5e767ae9d75234eb18d7b`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-08 04:57 UTC, ceiling $0.10.
- Contracts answered: **70 of 70** (1 needs_review, 69 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.5789, $8.27 per 1,000 contracts. Spent in this run: $0.0000; the rest came from the cache.
- Seconds per contract: mean 0.1, median 0.1, 95th percentile 0.3.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 81.0 (78.4 to 83.5) | 87.2 (84.4 to 89.6) | 84.0 (81.7 to 86.0) |
| Macro (mean of the 41 fields) | 77.8 (73.2 to 80.9) | 84.0 (79.1 to 88.7) | 78.3 (72.6 to 81.2) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 70 | 87.1 (78.6 to 94.3) | 87.1 (78.6 to 94.3) | 87.1 (78.6 to 94.3) |
| entity_list | 201 | 90.8 (84.2 to 95.1) | 88.6 (78.1 to 95.3) | 89.7 (82.1 to 94.6) |
| date | 140 | 91.0 (85.9 to 95.6) | 87.1 (81.7 to 91.8) | 89.1 (84.8 to 92.6) |
| duration | 37 | 84.1 (71.4 to 94.3) | 100.0 (100.0 to 100.0) | 91.4 (83.3 to 97.1) |
| jurisdiction | 69 | 97.1 (92.8 to 100.0) | 97.1 (92.8 to 100.0) | 97.1 (92.8 to 100.0) |
| clause | 584 | 73.7 (70.1 to 77.2) | 84.8 (81.3 to 87.7) | 78.8 (76.1 to 81.5) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 70 | 61 | 9 | 9 | 87.1 (78.6 to 94.3) | 87.1 (78.6 to 94.3) | 87.1 (78.6 to 94.3) |
| `parties` | 201 | 178 | 18 | 23 | 90.8 (84.2 to 95.1) | 88.6 (78.1 to 95.3) | 89.7 (82.1 to 94.6) |
| `agreement_date` | 52 | 46 | 2 | 6 | 95.8 (89.4 to 100.0) | 88.5 (78.8 to 96.2) | 92.0 (85.7 to 97.2) |
| `effective_date` | 45 | 43 | 8 | 2 | 84.3 (73.6 to 93.0) | 95.6 (88.4 to 100.0) | 89.6 (82.6 to 95.1) |
| `expiration_date` | 43 | 33 | 2 | 10 | 94.3 (85.3 to 100.0) | 76.7 (63.4 to 88.9) | 84.6 (75.0 to 92.3) |
| `renewal_term` | 23 | 23 | 1 | 0 | 95.8 (85.7 to 100.0) | 100.0 (100.0 to 100.0) | 97.9 (92.3 to 100.0) |
| `notice_to_terminate_renewal` | 14 | 14 | 6 | 0 | 70.0 (50.0 to 88.2) | 100.0 (100.0 to 100.0) | 82.4 (66.7 to 93.8) |
| `governing_law` | 69 | 67 | 2 | 2 | 97.1 (92.8 to 100.0) | 97.1 (92.8 to 100.0) | 97.1 (92.8 to 100.0) |
| `most_favored_nation` | 4 (low) | 3 | 1 | 1 | 75.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) |
| `competitive_restriction_exception` | 12 | 11 | 16 | 1 | 40.7 (21.4 to 60.0) | 91.7 (72.7 to 100.0) | 56.4 (33.3 to 73.7) |
| `non_compete` | 19 | 18 | 2 | 1 | 90.0 (76.0 to 100.0) | 94.7 (83.3 to 100.0) | 92.3 (82.1 to 100.0) |
| `exclusivity` | 27 | 24 | 4 | 3 | 85.7 (71.9 to 96.8) | 88.9 (75.8 to 100.0) | 87.3 (75.6 to 95.5) |
| `no_solicit_of_customers` | 7 (low) | 5 | 2 | 2 | 71.4 (33.3 to 100.0) | 71.4 (30.0 to 100.0) | 71.4 (33.3 to 94.1) |
| `no_solicit_of_employees` | 7 (low) | 7 | 2 | 0 | 77.8 (42.9 to 100.0) | 100.0 (100.0 to 100.0) | 87.5 (60.0 to 100.0) |
| `non_disparagement` | 3 (low) | 2 | 3 | 1 | 40.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 50.0 (0.0 to 85.7) |
| `termination_for_convenience` | 24 | 20 | 4 | 4 | 83.3 (66.7 to 96.2) | 83.3 (68.4 to 96.3) | 83.3 (70.6 to 93.3) |
| `right_of_first_refusal_offer_or_negotiation` | 11 | 10 | 1 | 1 | 90.9 (70.0 to 100.0) | 90.9 (70.0 to 100.0) | 90.9 (73.7 to 100.0) |
| `change_of_control` | 20 | 16 | 6 | 4 | 72.7 (53.3 to 90.9) | 80.0 (61.9 to 95.0) | 76.2 (60.0 to 88.9) |
| `anti_assignment` | 57 | 57 | 4 | 0 | 93.4 (86.4 to 98.4) | 100.0 (100.0 to 100.0) | 96.6 (92.7 to 99.2) |
| `revenue_or_profit_sharing` | 30 | 22 | 3 | 8 | 88.0 (74.1 to 100.0) | 73.3 (56.7 to 88.5) | 80.0 (66.7 to 90.3) |
| `price_restrictions` | 3 (low) | 3 | 17 | 0 | 15.0 (0.0 to 33.3) | 100.0 (100.0 to 100.0) | 26.1 (0.0 to 50.0) |
| `minimum_commitment` | 28 | 19 | 2 | 9 | 90.5 (76.2 to 100.0) | 67.9 (50.0 to 84.6) | 77.6 (62.5 to 88.9) |
| `volume_restriction` | 14 | 3 | 5 | 11 | 37.5 (0.0 to 75.0) | 21.4 (0.0 to 45.5) | 27.3 (0.0 to 50.0) |
| `ip_ownership_assignment` | 18 | 18 | 5 | 0 | 78.3 (60.7 to 95.0) | 100.0 (100.0 to 100.0) | 87.8 (75.6 to 97.4) |
| `joint_ip_ownership` | 8 (low) | 6 | 0 | 2 | 100.0 (100.0 to 100.0) | 75.0 (40.0 to 100.0) | 85.7 (57.1 to 100.0) |
| `license_grant` | 36 | 36 | 6 | 0 | 85.7 (75.0 to 95.7) | 100.0 (100.0 to 100.0) | 92.3 (85.7 to 97.8) |
| `non_transferable_license` | 22 | 21 | 9 | 1 | 70.0 (53.6 to 85.7) | 95.5 (85.0 to 100.0) | 80.8 (68.1 to 91.4) |
| `affiliate_license_licensor` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `affiliate_license_licensee` | 6 (low) | 6 | 2 | 0 | 75.0 (40.0 to 100.0) | 100.0 (100.0 to 100.0) | 85.7 (57.1 to 100.0) |
| `unlimited_license` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 11 | 9 | 1 | 2 | 90.0 (66.7 to 100.0) | 81.8 (55.6 to 100.0) | 85.7 (63.2 to 100.0) |
| `source_code_escrow` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 33 | 33 | 35 | 0 | 48.5 (36.9 to 60.9) | 100.0 (100.0 to 100.0) | 65.3 (53.9 to 75.7) |
| `audit_rights` | 38 | 37 | 2 | 1 | 94.9 (86.5 to 100.0) | 97.4 (90.9 to 100.0) | 96.1 (90.9 to 100.0) |
| `uncapped_liability` | 12 | 10 | 25 | 2 | 28.6 (15.2 to 43.9) | 83.3 (57.1 to 100.0) | 42.6 (24.5 to 58.8) |
| `cap_on_liability` | 47 | 29 | 1 | 18 | 96.7 (88.5 to 100.0) | 61.7 (46.7 to 75.0) | 75.3 (62.7 to 85.0) |
| `liquidated_damages` | 16 | 13 | 6 | 3 | 68.4 (46.2 to 87.5) | 81.2 (60.9 to 100.0) | 74.3 (55.6 to 88.4) |
| `warranty_duration` | 12 | 9 | 5 | 3 | 64.3 (35.7 to 88.9) | 75.0 (46.2 to 100.0) | 69.2 (42.1 to 87.0) |
| `insurance` | 28 | 25 | 0 | 3 | 100.0 (100.0 to 100.0) | 89.3 (75.9 to 100.0) | 94.3 (86.3 to 100.0) |
| `covenant_not_to_sue` | 19 | 14 | 4 | 5 | 77.8 (58.3 to 95.0) | 73.7 (52.4 to 91.7) | 75.7 (58.1 to 88.9) |
| `third_party_beneficiary` | 4 (low) | 3 | 4 | 1 | 42.9 (0.0 to 80.0) | 75.0 (20.0 to 100.0) | 54.5 (0.0 to 83.3) |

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
| grounding | quote_not_found | error | 1 | 1 |
| consistency | fewer_than_two_parties | warning | 2 | 2 |
| consistency | notice_without_renewal | warning | 3 | 3 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 69 | 98.6 |
| repaired | 0 | 0.0 |
| needs_review | 1 | 1.4 |
| failed | 0 | 0.0 |

**Straight-through rate: 98.6%**. 69 of 70 contracts ended valid or repaired, and need no reviewer.

Every contract was sent whole, in one request.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 81.0 / 87.2 / 84.0 | 81.0 / 87.2 / 84.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 77.8 / 84.0 / 78.3 | 77.8 / 84.0 / 78.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 87.1 / 87.1 / 87.1 | 87.1 / 87.1 / 87.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 90.8 / 88.6 / 89.7 | 90.8 / 88.6 / 89.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 91.0 / 87.1 / 89.1 | 91.0 / 87.1 / 89.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 84.1 / 100.0 / 91.4 | 84.1 / 100.0 / 91.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 97.1 / 97.1 / 97.1 | 97.1 / 97.1 / 97.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 73.7 / 84.8 / 78.8 | 73.7 / 84.8 / 78.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 75.0 / 88.2 / 81.1 | 75.0 / 88.2 / 81.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 1 | 75.0 (75.0 to 75.0) | 88.2 (88.2 to 88.2) | 81.1 (81.1 to 81.1) |
| valid or repaired | 69 | 81.1 (78.5 to 83.6) | 87.2 (84.2 to 89.6) | 84.0 (81.8 to 86.1) |

Records that need review: 1. That is too few to tell whether they are worse than the others.

### What the repairs took

- 1 repairs answered, 0 by a call in this run and 1 from the cache.
- 64,741 tokens in, 0 of them cached by the provider, and 2,414 out.
- $0.0223 at list price, $0.32 per 1,000 contracts of the run.
