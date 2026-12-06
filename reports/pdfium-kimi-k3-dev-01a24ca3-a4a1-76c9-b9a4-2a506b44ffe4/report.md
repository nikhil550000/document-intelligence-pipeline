# pdfium-kimi-k3 on dev

- Run `01a24ca3-a4a1-76c9-b9a4-2a506b44ffe4` of configuration `pdfium-kimi-k3` on the `dev` list, at commit `b97f8a8774d9a158e140c84a058653e9793f96d1`.
- Model `accounts/fireworks/models/kimi-k3`, prompt version 1, parser `pdfium`.
- Started 2026-12-06 18:35 UTC, ceiling $5.00.
- Contracts answered: **96 of 96** (3 needs_review, 93 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $8.1145, $84.53 per 1,000 contracts. Spent in this run: $7.7460; the rest came from the cache.
- Seconds per contract: mean 18.7, median 18.1, 95th percentile 35.0.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 77.4 (73.4 to 80.3) | 91.1 (89.1 to 92.9) | 83.7 (80.9 to 85.8) |
| Macro (mean of the 41 fields) | 72.5 (67.7 to 76.5) | 88.0 (84.6 to 90.8) | 77.4 (72.4 to 80.1) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 96 | 88.5 (81.2 to 94.8) | 88.5 (81.2 to 94.8) | 88.5 (81.2 to 94.8) |
| entity_list | 273 | 83.8 (66.5 to 94.6) | 93.0 (88.2 to 96.3) | 88.2 (77.0 to 95.1) |
| date | 184 | 86.7 (81.8 to 91.5) | 91.8 (87.8 to 95.3) | 89.2 (85.3 to 92.6) |
| duration | 47 | 85.5 (74.2 to 95.1) | 100.0 (100.0 to 100.0) | 92.2 (85.2 to 97.5) |
| jurisdiction | 85 | 92.9 (86.5 to 97.6) | 91.8 (85.2 to 97.5) | 92.3 (86.0 to 97.6) |
| clause | 659 | 69.6 (65.4 to 73.1) | 89.7 (86.9 to 92.0) | 78.4 (75.1 to 81.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 96 | 85 | 11 | 11 | 88.5 (81.2 to 94.8) | 88.5 (81.2 to 94.8) | 88.5 (81.2 to 94.8) |
| `parties` | 273 | 254 | 49 | 19 | 83.8 (66.5 to 94.6) | 93.0 (88.2 to 96.3) | 88.2 (77.0 to 95.1) |
| `agreement_date` | 74 | 71 | 4 | 3 | 94.7 (88.8 to 98.7) | 95.9 (90.9 to 100.0) | 95.3 (90.9 to 98.7) |
| `effective_date` | 57 | 55 | 16 | 2 | 77.5 (67.1 to 87.5) | 96.5 (90.9 to 100.0) | 85.9 (78.7 to 92.2) |
| `expiration_date` | 53 | 43 | 6 | 10 | 87.8 (77.8 to 96.0) | 81.1 (70.8 to 91.1) | 84.3 (75.6 to 91.9) |
| `renewal_term` | 29 | 29 | 2 | 0 | 93.5 (83.3 to 100.0) | 100.0 (100.0 to 100.0) | 96.7 (90.9 to 100.0) |
| `notice_to_terminate_renewal` | 18 | 18 | 6 | 0 | 75.0 (56.2 to 91.7) | 100.0 (100.0 to 100.0) | 85.7 (72.0 to 95.7) |
| `governing_law` | 85 | 78 | 6 | 7 | 92.9 (86.5 to 97.6) | 91.8 (85.2 to 97.5) | 92.3 (86.0 to 97.6) |
| `most_favored_nation` | 4 (low) | 4 | 1 | 0 | 80.0 (33.3 to 100.0) | 100.0 (100.0 to 100.0) | 88.9 (50.0 to 100.0) |
| `competitive_restriction_exception` | 13 | 13 | 25 | 0 | 34.2 (20.0 to 50.0) | 100.0 (100.0 to 100.0) | 51.0 (33.3 to 66.7) |
| `non_compete` | 23 | 23 | 11 | 0 | 67.6 (50.0 to 82.4) | 100.0 (100.0 to 100.0) | 80.7 (66.7 to 90.3) |
| `exclusivity` | 32 | 30 | 9 | 2 | 76.9 (62.9 to 89.5) | 93.8 (83.9 to 100.0) | 84.5 (74.1 to 92.3) |
| `no_solicit_of_customers` | 8 (low) | 7 | 4 | 1 | 63.6 (33.3 to 91.7) | 87.5 (50.0 to 100.0) | 73.7 (42.9 to 93.3) |
| `no_solicit_of_employees` | 8 (low) | 8 | 2 | 0 | 80.0 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 88.9 (66.7 to 100.0) |
| `non_disparagement` | 3 (low) | 2 | 3 | 1 | 40.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 50.0 (0.0 to 88.9) |
| `termination_for_convenience` | 29 | 27 | 13 | 2 | 67.5 (52.9 to 81.8) | 93.1 (82.8 to 100.0) | 78.3 (66.7 to 88.3) |
| `right_of_first_refusal_offer_or_negotiation` | 12 | 12 | 2 | 0 | 85.7 (64.7 to 100.0) | 100.0 (100.0 to 100.0) | 92.3 (78.6 to 100.0) |
| `change_of_control` | 21 | 18 | 12 | 3 | 60.0 (43.3 to 77.3) | 85.7 (69.6 to 100.0) | 70.6 (55.3 to 83.3) |
| `anti_assignment` | 68 | 68 | 5 | 0 | 93.2 (87.1 to 98.6) | 100.0 (100.0 to 100.0) | 96.5 (93.1 to 99.3) |
| `revenue_or_profit_sharing` | 35 | 28 | 7 | 7 | 80.0 (65.5 to 93.2) | 80.0 (64.1 to 91.7) | 80.0 (68.8 to 88.9) |
| `price_restrictions` | 3 (low) | 3 | 18 | 0 | 14.3 (0.0 to 30.0) | 100.0 (100.0 to 100.0) | 25.0 (0.0 to 46.2) |
| `minimum_commitment` | 31 | 21 | 4 | 10 | 84.0 (68.0 to 96.4) | 67.7 (51.9 to 83.3) | 75.0 (61.8 to 85.7) |
| `volume_restriction` | 18 | 5 | 6 | 13 | 45.5 (14.3 to 75.0) | 27.8 (7.1 to 50.0) | 34.5 (9.5 to 56.2) |
| `ip_ownership_assignment` | 21 | 21 | 6 | 0 | 77.8 (62.5 to 92.3) | 100.0 (100.0 to 100.0) | 87.5 (76.9 to 96.0) |
| `joint_ip_ownership` | 8 (low) | 6 | 1 | 2 | 85.7 (50.0 to 100.0) | 75.0 (40.0 to 100.0) | 80.0 (50.0 to 100.0) |
| `license_grant` | 41 | 41 | 11 | 0 | 78.8 (67.3 to 89.8) | 100.0 (100.0 to 100.0) | 88.2 (80.5 to 94.6) |
| `non_transferable_license` | 24 | 22 | 15 | 2 | 59.5 (42.9 to 74.2) | 91.7 (78.9 to 100.0) | 72.1 (56.6 to 83.6) |
| `affiliate_license_licensor` | 3 (low) | 2 | 3 | 1 | 40.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 50.0 (0.0 to 88.9) |
| `affiliate_license_licensee` | 7 (low) | 7 | 3 | 0 | 70.0 (36.4 to 100.0) | 100.0 (100.0 to 100.0) | 82.4 (53.3 to 100.0) |
| `unlimited_license` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 13 | 11 | 2 | 2 | 84.6 (60.0 to 100.0) | 84.6 (62.5 to 100.0) | 84.6 (63.2 to 96.6) |
| `source_code_escrow` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 35 | 35 | 46 | 0 | 43.2 (32.5 to 53.9) | 100.0 (100.0 to 100.0) | 60.3 (49.1 to 70.1) |
| `audit_rights` | 42 | 40 | 1 | 2 | 97.6 (91.5 to 100.0) | 95.2 (87.8 to 100.0) | 96.4 (91.6 to 100.0) |
| `uncapped_liability` | 12 | 8 | 18 | 4 | 30.8 (13.0 to 50.0) | 66.7 (37.5 to 91.7) | 42.1 (20.0 to 60.0) |
| `cap_on_liability` | 51 | 49 | 6 | 2 | 89.1 (80.3 to 96.5) | 96.1 (89.8 to 100.0) | 92.5 (86.7 to 97.3) |
| `liquidated_damages` | 18 | 16 | 5 | 2 | 76.2 (56.0 to 93.8) | 88.9 (72.2 to 100.0) | 82.1 (66.7 to 93.3) |
| `warranty_duration` | 14 | 10 | 5 | 4 | 66.7 (41.7 to 90.0) | 71.4 (46.2 to 93.3) | 69.0 (46.2 to 85.7) |
| `insurance` | 31 | 28 | 0 | 3 | 100.0 (100.0 to 100.0) | 90.3 (77.4 to 100.0) | 94.9 (87.3 to 100.0) |
| `covenant_not_to_sue` | 20 | 17 | 5 | 3 | 77.3 (57.9 to 94.4) | 85.0 (68.8 to 100.0) | 81.0 (64.7 to 92.9) |
| `third_party_beneficiary` | 5 (low) | 4 | 9 | 1 | 30.8 (7.7 to 55.6) | 80.0 (33.3 to 100.0) | 44.4 (12.5 to 69.6) |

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
| consistency | fewer_than_two_parties | warning | 2 | 2 |
| consistency | notice_without_renewal | warning | 2 | 2 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 93 | 96.9 |
| repaired | 0 | 0.0 |
| needs_review | 3 | 3.1 |
| failed | 0 | 0.0 |

**Straight-through rate: 96.9%**. 93 of 96 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 77.4 / 91.1 / 83.7 | 77.4 / 91.1 / 83.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 72.5 / 88.0 / 77.4 | 72.5 / 88.0 / 77.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 88.5 / 88.5 / 88.5 | 88.5 / 88.5 / 88.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 83.8 / 93.0 / 88.2 | 83.8 / 93.0 / 88.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 86.7 / 91.8 / 89.2 | 86.7 / 91.8 / 89.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 85.5 / 100.0 / 92.2 | 85.5 / 100.0 / 92.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 92.9 / 91.8 / 92.3 | 92.9 / 91.8 / 92.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 69.6 / 89.7 / 78.4 | 69.6 / 89.7 / 78.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 82.5 / 92.9 / 87.4 | 82.5 / 92.9 / 87.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 3 | 82.5 (72.7 to 91.3) | 92.9 (91.3 to 94.1) | 87.4 (82.1 to 91.3) |
| valid or repaired | 93 | 77.2 (73.4 to 80.1) | 91.0 (88.8 to 92.8) | 83.5 (80.9 to 85.7) |

Records that need review: 3. That is too few to tell whether they are worse than the others.

### What the repairs took

- 3 repairs answered, 3 by a call in this run and 0 from the cache.
- 134,292 tokens in, 114,688 of them cached by the provider, and 6,260 out.
- $0.1871 at list price, $1.95 per 1,000 contracts of the run.
- 23.6 seconds for each call.
