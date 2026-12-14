# pdfium-deepseek-flash-v3 on dev-rest

- Run `01a270e5-c5f0-7ac1-8eb5-6ab02c1c7b15` of configuration `pdfium-deepseek-flash-v3` on the `dev-rest` list, at commit `cc2bc4240b1a8f560d9c4a52ce289e76ca0edf9b`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 3, parser `pdfium`.
- Started 2026-12-13 19:33 UTC, ceiling per worker $0.30.
- Contracts answered: **46 of 46**.
- Micro F1 82.8, precision 77.7, recall 88.8, macro F1 79.1 (percent).
- Matched 553, extra 159, missed 70. Skipped field cases: 31.
- Passed automated checks: 44. Of those, 44 differed from CUAD on at least one scored answer.
- Model cost at list price: $0.3058, $6.65 per 1,000 contracts.
- Fully cached: 0. Seconds per record with new calls: median 6.1, 95th percentile 16.8.
- New model calls at list price: $0.3058.

Missing records count as empty answers. Scores are percentages with 95% intervals.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 77.7 (70.4 to 82.8) | 88.8 (86.1 to 91.2) | 82.8 (78.5 to 86.2) |
| Macro (mean of the 41 fields) | 76.0 (70.2 to 79.9) | 88.8 (84.9 to 90.9) | 79.1 (73.5 to 81.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 46 | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) |
| entity_list | 109 | 74.5 (48.3 to 96.1) | 93.6 (87.8 to 97.5) | 82.9 (63.5 to 96.2) |
| date | 83 | 92.3 (85.7 to 97.4) | 86.7 (78.1 to 93.8) | 89.4 (82.9 to 93.8) |
| duration | 24 | 88.9 (75.0 to 100.0) | 100.0 (100.0 to 100.0) | 94.1 (85.7 to 100.0) |
| jurisdiction | 40 | 94.9 (87.2 to 100.0) | 92.5 (83.3 to 100.0) | 93.7 (86.0 to 100.0) |
| clause | 321 | 72.2 (66.8 to 76.9) | 86.6 (83.3 to 89.6) | 78.8 (75.1 to 81.9) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 46 | 40 | 6 | 6 | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) | 87.0 (76.1 to 95.7) |
| `parties` | 109 | 102 | 35 | 7 | 74.5 (48.3 to 96.1) | 93.6 (87.8 to 97.5) | 82.9 (63.5 to 96.2) |
| `agreement_date` | 33 | 29 | 2 | 4 | 93.5 (82.4 to 100.0) | 87.9 (75.8 to 97.1) | 90.6 (81.2 to 98.1) |
| `effective_date` | 26 | 25 | 4 | 1 | 86.2 (72.4 to 96.8) | 96.2 (87.9 to 100.0) | 90.9 (81.5 to 97.6) |
| `expiration_date` | 24 | 18 | 0 | 6 | 100.0 (100.0 to 100.0) | 75.0 (54.5 to 91.3) | 85.7 (70.6 to 95.5) |
| `renewal_term` | 14 | 14 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `notice_to_terminate_renewal` | 10 | 10 | 3 | 0 | 76.9 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 87.0 (66.7 to 100.0) |
| `governing_law` | 40 | 37 | 2 | 3 | 94.9 (87.2 to 100.0) | 92.5 (83.3 to 100.0) | 93.7 (86.0 to 100.0) |
| `most_favored_nation` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `competitive_restriction_exception` | 6 (low) | 5 | 13 | 1 | 27.8 (7.1 to 47.4) | 83.3 (40.0 to 100.0) | 41.7 (12.5 to 63.2) |
| `non_compete` | 11 | 11 | 5 | 0 | 68.8 (46.2 to 90.9) | 100.0 (100.0 to 100.0) | 81.5 (63.2 to 95.2) |
| `exclusivity` | 13 | 12 | 2 | 1 | 85.7 (64.3 to 100.0) | 92.3 (75.0 to 100.0) | 88.9 (72.7 to 100.0) |
| `no_solicit_of_customers` | 4 (low) | 3 | 3 | 1 | 50.0 (0.0 to 100.0) | 75.0 (0.0 to 100.0) | 60.0 (0.0 to 92.3) |
| `no_solicit_of_employees` | 3 (low) | 3 | 1 | 0 | 75.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `non_disparagement` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `termination_for_convenience` | 18 | 17 | 3 | 1 | 85.0 (65.2 to 100.0) | 94.4 (82.4 to 100.0) | 89.5 (75.0 to 98.0) |
| `right_of_first_refusal_offer_or_negotiation` | 7 (low) | 7 | 2 | 0 | 77.8 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 87.5 (66.7 to 100.0) |
| `change_of_control` | 11 | 7 | 5 | 4 | 58.3 (30.0 to 87.5) | 63.6 (33.3 to 91.7) | 60.9 (33.3 to 81.5) |
| `anti_assignment` | 36 | 35 | 2 | 1 | 94.6 (86.5 to 100.0) | 97.2 (90.9 to 100.0) | 95.9 (90.3 to 100.0) |
| `revenue_or_profit_sharing` | 15 | 10 | 1 | 5 | 90.9 (70.0 to 100.0) | 66.7 (41.7 to 88.9) | 76.9 (55.6 to 91.7) |
| `price_restrictions` | 1 (low) | 1 | 10 | 0 | 9.1 (0.0 to 30.0) | 100.0 (100.0 to 100.0) | 16.7 (0.0 to 46.2) |
| `minimum_commitment` | 14 | 9 | 1 | 5 | 90.0 (70.0 to 100.0) | 64.3 (37.5 to 88.9) | 75.0 (50.0 to 90.9) |
| `volume_restriction` | 10 | 2 | 5 | 8 | 28.6 (0.0 to 66.7) | 20.0 (0.0 to 50.0) | 23.5 (0.0 to 50.0) |
| `ip_ownership_assignment` | 13 | 13 | 6 | 0 | 68.4 (46.7 to 88.9) | 100.0 (100.0 to 100.0) | 81.2 (63.6 to 94.1) |
| `joint_ip_ownership` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (33.3 to 100.0) | 88.9 (50.0 to 100.0) |
| `license_grant` | 20 | 20 | 3 | 0 | 87.0 (73.3 to 100.0) | 100.0 (100.0 to 100.0) | 93.0 (84.6 to 100.0) |
| `non_transferable_license` | 12 | 12 | 4 | 0 | 75.0 (53.3 to 94.4) | 100.0 (100.0 to 100.0) | 85.7 (69.6 to 97.1) |
| `affiliate_license_licensor` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `affiliate_license_licensee` | 5 (low) | 4 | 1 | 1 | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) |
| `unlimited_license` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `irrevocable_or_perpetual_license` | 6 (low) | 5 | 1 | 1 | 83.3 (50.0 to 100.0) | 83.3 (50.0 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 19 | 19 | 19 | 0 | 50.0 (35.0 to 65.8) | 100.0 (100.0 to 100.0) | 66.7 (51.9 to 79.4) |
| `audit_rights` | 17 | 17 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `uncapped_liability` | 6 (low) | 6 | 5 | 0 | 54.5 (22.2 to 83.3) | 100.0 (100.0 to 100.0) | 70.6 (36.4 to 90.9) |
| `cap_on_liability` | 23 | 15 | 0 | 8 | 100.0 (100.0 to 100.0) | 65.2 (45.5 to 83.3) | 78.9 (62.5 to 90.9) |
| `liquidated_damages` | 7 (low) | 6 | 5 | 1 | 54.5 (25.0 to 84.6) | 85.7 (50.0 to 100.0) | 66.7 (36.4 to 87.5) |
| `warranty_duration` | 7 (low) | 7 | 3 | 0 | 70.0 (36.4 to 100.0) | 100.0 (100.0 to 100.0) | 82.4 (53.3 to 100.0) |
| `insurance` | 16 | 15 | 0 | 1 | 100.0 (100.0 to 100.0) | 93.8 (77.8 to 100.0) | 96.8 (87.5 to 100.0) |
| `covenant_not_to_sue` | 8 (low) | 5 | 3 | 3 | 62.5 (25.0 to 100.0) | 62.5 (25.0 to 100.0) | 62.5 (25.0 to 85.7) |
| `third_party_beneficiary` | 1 (low) | 1 | 3 | 0 | 25.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 40.0 (0.0 to 100.0) |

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
| grounding | quote_not_found | error | 4 | 3 |
| consistency | fewer_than_two_parties | warning | 3 | 3 |
| consistency | notice_without_renewal | warning | 2 | 2 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 43 | 93.5 |
| repaired | 1 | 2.2 |
| needs_review | 2 | 4.3 |
| failed | 0 | 0.0 |

**Straight-through rate: 95.7%**. 44 of 46 contracts passed automated checks (valid or repaired).

No split inputs recorded.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 77.7 / 88.8 / 82.8 | 77.7 / 88.8 / 82.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 76.0 / 88.8 / 79.1 | 76.0 / 88.8 / 79.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 87.0 / 87.0 / 87.0 | 87.0 / 87.0 / 87.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 74.5 / 93.6 / 82.9 | 74.5 / 93.6 / 82.9 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 92.3 / 86.7 / 89.4 | 92.3 / 86.7 / 89.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 88.9 / 100.0 / 94.1 | 88.9 / 100.0 / 94.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 94.9 / 92.5 / 93.7 | 94.9 / 92.5 / 93.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 72.2 / 86.6 / 78.8 | 72.2 / 86.6 / 78.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 82.8 / 85.7 / 84.2 | 82.8 / 85.7 / 84.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 2 | 85.0 (73.7 to 95.2) | 85.0 (82.4 to 87.0) | 85.0 (77.8 to 90.9) |
| valid or repaired | 44 | 77.2 (69.6 to 83.0) | 89.0 (86.2 to 91.6) | 82.7 (78.4 to 86.1) |

A review flag identifies a failed check. Both groups can contain errors.

### What the repairs took

- 3 repairs answered, 3 by a call in this run and 0 from the cache.
- 116,487 tokens in, 109,554 of them cached by the provider, and 5,821 out.
- $0.0097 at list price, $0.21 per 1,000 contracts of the run.
- 7.0 seconds for each call.
