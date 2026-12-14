# pdfium-deepseek-flash on dev-rest

- Run `01a270e5-ccad-7d02-a40b-f6ff81e432c9` of configuration `pdfium-deepseek-flash` on the `dev-rest` list, at commit `cc2bc4240b1a8f560d9c4a52ce289e76ca0edf9b`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-13 19:33 UTC, ceiling per worker $0.00.
- Contracts answered: **46 of 46**.
- Micro F1 84.3, precision 79.9, recall 89.2, macro F1 79.1 (percent).
- Matched 556, extra 140, missed 67. Skipped field cases: 31.
- Passed automated checks: 45. Of those, 45 differed from CUAD on at least one scored answer.
- Model cost at list price: $0.3170, $6.89 per 1,000 contracts.
- Fully cached: 46. Seconds per record with new calls: median -, 95th percentile -.
- New model calls at list price: $0.0000.

Missing records count as empty answers. Scores are percentages with 95% intervals.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 79.9 (75.9 to 83.5) | 89.2 (86.7 to 91.5) | 84.3 (81.6 to 86.9) |
| Macro (mean of the 41 fields) | 76.1 (70.8 to 79.7) | 89.0 (85.2 to 91.0) | 79.1 (73.7 to 81.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 46 | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) |
| entity_list | 109 | 89.6 (81.0 to 95.5) | 94.5 (89.0 to 98.1) | 92.0 (85.3 to 96.6) |
| date | 83 | 93.5 (87.0 to 98.6) | 86.7 (77.9 to 93.8) | 90.0 (83.6 to 94.5) |
| duration | 24 | 88.9 (74.1 to 100.0) | 100.0 (100.0 to 100.0) | 94.1 (85.1 to 100.0) |
| jurisdiction | 40 | 97.4 (91.9 to 100.0) | 95.0 (87.8 to 100.0) | 96.2 (90.4 to 100.0) |
| clause | 321 | 71.2 (64.9 to 76.4) | 86.9 (83.4 to 90.1) | 78.3 (74.0 to 81.8) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 46 | 40 | 6 | 6 | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) |
| `parties` | 109 | 103 | 12 | 6 | 89.6 (81.0 to 95.5) | 94.5 (89.0 to 98.1) | 92.0 (85.3 to 96.6) |
| `agreement_date` | 33 | 29 | 1 | 4 | 96.7 (88.6 to 100.0) | 87.9 (75.8 to 97.1) | 92.1 (82.8 to 98.5) |
| `effective_date` | 26 | 24 | 4 | 2 | 85.7 (71.4 to 96.7) | 92.3 (81.2 to 100.0) | 88.9 (78.9 to 96.3) |
| `expiration_date` | 24 | 19 | 0 | 5 | 100.0 (100.0 to 100.0) | 79.2 (60.7 to 94.7) | 88.4 (75.6 to 97.3) |
| `renewal_term` | 14 | 14 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `notice_to_terminate_renewal` | 10 | 10 | 3 | 0 | 76.9 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 87.0 (66.7 to 100.0) |
| `governing_law` | 40 | 38 | 1 | 2 | 97.4 (91.9 to 100.0) | 95.0 (87.8 to 100.0) | 96.2 (90.4 to 100.0) |
| `most_favored_nation` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `competitive_restriction_exception` | 6 (low) | 5 | 11 | 1 | 31.2 (8.3 to 53.8) | 83.3 (40.0 to 100.0) | 45.5 (14.3 to 66.7) |
| `non_compete` | 11 | 11 | 3 | 0 | 78.6 (56.2 to 100.0) | 100.0 (100.0 to 100.0) | 88.0 (72.0 to 100.0) |
| `exclusivity` | 13 | 12 | 2 | 1 | 85.7 (64.3 to 100.0) | 92.3 (75.0 to 100.0) | 88.9 (72.7 to 100.0) |
| `no_solicit_of_customers` | 4 (low) | 3 | 3 | 1 | 50.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) | 60.0 (0.0 to 92.3) |
| `no_solicit_of_employees` | 3 (low) | 3 | 1 | 0 | 75.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `non_disparagement` | 1 (low) | 1 | 2 | 0 | 33.3 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 18 | 16 | 2 | 2 | 88.9 (71.4 to 100.0) | 88.9 (72.2 to 100.0) | 88.9 (75.7 to 97.3) |
| `right_of_first_refusal_offer_or_negotiation` | 7 (low) | 7 | 1 | 0 | 87.5 (60.0 to 100.0) | 100.0 (100.0 to 100.0) | 93.3 (75.0 to 100.0) |
| `change_of_control` | 11 | 8 | 5 | 3 | 61.5 (35.7 to 90.0) | 72.7 (44.4 to 100.0) | 66.7 (40.0 to 85.7) |
| `anti_assignment` | 36 | 36 | 2 | 0 | 94.7 (86.8 to 100.0) | 100.0 (100.0 to 100.0) | 97.3 (93.0 to 100.0) |
| `revenue_or_profit_sharing` | 15 | 10 | 1 | 5 | 90.9 (70.0 to 100.0) | 66.7 (41.7 to 88.9) | 76.9 (55.6 to 91.7) |
| `price_restrictions` | 1 (low) | 1 | 8 | 0 | 11.1 (0.0 to 37.5) | 100.0 (100.0 to 100.0) | 20.0 (0.0 to 54.5) |
| `minimum_commitment` | 14 | 8 | 1 | 6 | 88.9 (62.5 to 100.0) | 57.1 (29.4 to 83.3) | 69.6 (42.1 to 88.9) |
| `volume_restriction` | 10 | 2 | 4 | 8 | 33.3 (0.0 to 75.0) | 20.0 (0.0 to 50.0) | 25.0 (0.0 to 52.2) |
| `ip_ownership_assignment` | 13 | 13 | 6 | 0 | 68.4 (46.7 to 88.9) | 100.0 (100.0 to 100.0) | 81.2 (63.6 to 94.1) |
| `joint_ip_ownership` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (33.3 to 100.0) | 88.9 (50.0 to 100.0) |
| `license_grant` | 20 | 20 | 3 | 0 | 87.0 (73.3 to 100.0) | 100.0 (100.0 to 100.0) | 93.0 (84.6 to 100.0) |
| `non_transferable_license` | 12 | 12 | 5 | 0 | 70.6 (47.1 to 91.7) | 100.0 (100.0 to 100.0) | 82.8 (64.0 to 95.7) |
| `affiliate_license_licensor` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `affiliate_license_licensee` | 5 (low) | 5 | 1 | 0 | 83.3 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 90.9 (66.7 to 100.0) |
| `unlimited_license` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 6 (low) | 5 | 1 | 1 | 83.3 (50.0 to 100.0) | 83.3 (50.0 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 19 | 19 | 19 | 0 | 50.0 (35.0 to 65.8) | 100.0 (100.0 to 100.0) | 66.7 (51.9 to 79.4) |
| `audit_rights` | 17 | 17 | 1 | 0 | 94.4 (80.0 to 100.0) | 100.0 (100.0 to 100.0) | 97.1 (88.9 to 100.0) |
| `uncapped_liability` | 6 (low) | 5 | 17 | 1 | 22.7 (5.0 to 42.1) | 83.3 (45.5 to 100.0) | 35.7 (9.5 to 56.2) |
| `cap_on_liability` | 23 | 16 | 0 | 7 | 100.0 (100.0 to 100.0) | 69.6 (50.0 to 87.0) | 82.1 (66.7 to 93.0) |
| `liquidated_damages` | 7 (low) | 6 | 6 | 1 | 50.0 (22.2 to 80.0) | 85.7 (50.0 to 100.0) | 63.2 (33.3 to 85.7) |
| `warranty_duration` | 7 (low) | 7 | 3 | 0 | 70.0 (36.4 to 100.0) | 100.0 (100.0 to 100.0) | 82.4 (53.3 to 100.0) |
| `insurance` | 16 | 15 | 0 | 1 | 100.0 (100.0 to 100.0) | 93.8 (77.8 to 100.0) | 96.8 (87.5 to 100.0) |
| `covenant_not_to_sue` | 8 (low) | 5 | 3 | 3 | 62.5 (25.0 to 100.0) | 62.5 (25.0 to 100.0) | 62.5 (26.7 to 85.7) |
| `third_party_beneficiary` | 1 (low) | 1 | 2 | 0 | 33.3 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) |

## Cases skipped, by rule

| Field | Rule | Contracts |
|---|---|---|
| `agreement_date` | passage only | 1 |
| `agreement_date` | redacted | 6 |
| `effective_date` | passage only | 4 |
| `effective_date` | redacted | 6 |
| `expiration_date` | passage only | 9 |
| `expiration_date` | redacted | 4 |
| `renewal_term` | passage only | 1 |

## Contracts without a record

None.

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| grounding | quote_not_found | error | 1 | 1 |
| consistency | fewer_than_two_parties | warning | 2 | 2 |
| consistency | notice_without_renewal | warning | 2 | 2 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 45 | 97.8 |
| repaired | 0 | 0.0 |
| needs_review | 1 | 2.2 |
| failed | 0 | 0.0 |

**Straight-through rate: 97.8%**. 45 of 46 contracts passed automated checks (valid or repaired).

No split inputs recorded.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 79.9 / 89.2 / 84.3 | 79.9 / 89.2 / 84.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 76.1 / 89.0 / 79.1 | 76.1 / 89.0 / 79.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 87.0 / 87.0 / 87.0 | 87.0 / 87.0 / 87.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 89.6 / 94.5 / 92.0 | 89.6 / 94.5 / 92.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 93.5 / 86.7 / 90.0 | 93.5 / 86.7 / 90.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 88.9 / 100.0 / 94.1 | 88.9 / 100.0 / 94.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 97.4 / 95.0 / 96.2 | 97.4 / 95.0 / 96.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 71.2 / 86.9 / 78.3 | 71.2 / 86.9 / 78.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 75.0 / 88.2 / 81.1 | 75.0 / 88.2 / 81.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 1 | 75.0 (75.0 to 75.0) | 88.2 (88.2 to 88.2) | 81.1 (81.1 to 81.1) |
| valid or repaired | 45 | 80.0 (75.9 to 83.8) | 89.3 (86.3 to 91.7) | 84.4 (81.4 to 87.0) |

A review flag identifies a failed check. Both groups can contain errors.

### What the repairs took

- 1 repairs answered, 0 by a call in this run and 1 from the cache.
- 64,741 tokens in, 0 of them cached by the provider, and 2,414 out.
- $0.0223 at list price, $0.49 per 1,000 contracts of the run.
