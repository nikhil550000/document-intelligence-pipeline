# pdfium-deepseek-flash on e1

- Run `01a270dd-a8af-7f10-bf35-d3a7a4efb864` of configuration `pdfium-deepseek-flash` on the `e1` list, at commit `5b7669a81fc8d6f66134d676599f2abff3cca1ba`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-13 19:25 UTC, ceiling per worker $0.00.
- Contracts answered: **50 of 50**.
- Micro F1 83.8, precision 81.1, recall 86.7, macro F1 76.3 (percent).
- Matched 625, extra 146, missed 96. Skipped field cases: 28.
- Passed automated checks: 50. Of those, 49 differed from CUAD on at least one scored answer.
- Model cost at list price: $0.3300, $6.60 per 1,000 contracts.
- Fully cached: 50. Seconds per record with new calls: median -, 95th percentile -.
- New model calls at list price: $0.0000.

Missing records count as empty answers. Scores are percentages with 95% intervals.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 81.1 (77.8 to 83.9) | 86.7 (83.0 to 89.8) | 83.8 (80.9 to 86.3) |
| Macro (mean of the 41 fields) | 78.5 (72.2 to 83.0) | 81.5 (75.6 to 88.9) | 76.3 (68.6 to 81.5) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 92.0 (84.0 to 98.0) | 92.0 (84.0 to 98.0) | 92.0 (84.0 to 98.0) |
| entity_list | 164 | 91.0 (83.3 to 96.1) | 86.6 (73.0 to 94.7) | 88.8 (79.0 to 94.7) |
| date | 101 | 88.9 (82.4 to 94.7) | 87.1 (81.1 to 92.8) | 88.0 (83.7 to 92.1) |
| duration | 23 | 82.1 (64.3 to 96.4) | 100.0 (100.0 to 100.0) | 90.2 (78.3 to 98.2) |
| jurisdiction | 45 | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) |
| clause | 338 | 72.0 (67.0 to 76.5) | 83.7 (79.1 to 88.4) | 77.4 (73.2 to 80.9) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 46 | 4 | 4 | 92.0 (84.0 to 98.0) | 92.0 (84.0 to 98.0) | 92.0 (84.0 to 98.0) |
| `parties` | 164 | 142 | 14 | 22 | 91.0 (83.3 to 96.1) | 86.6 (73.0 to 94.7) | 88.8 (79.0 to 94.7) |
| `agreement_date` | 41 | 34 | 1 | 7 | 97.1 (90.6 to 100.0) | 82.9 (70.0 to 93.5) | 89.5 (81.1 to 96.3) |
| `effective_date` | 31 | 31 | 8 | 0 | 79.5 (65.8 to 91.4) | 100.0 (100.0 to 100.0) | 88.6 (79.4 to 95.5) |
| `expiration_date` | 29 | 23 | 2 | 6 | 92.0 (80.0 to 100.0) | 79.3 (63.2 to 93.3) | 85.2 (73.5 to 94.7) |
| `renewal_term` | 15 | 15 | 2 | 0 | 88.2 (71.4 to 100.0) | 100.0 (100.0 to 100.0) | 93.8 (83.3 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 8 | 3 | 0 | 72.7 (44.4 to 100.0) | 100.0 (100.0 to 100.0) | 84.2 (61.5 to 100.0) |
| `governing_law` | 45 | 43 | 2 | 2 | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) | 95.6 (88.9 to 100.0) |
| `most_favored_nation` | 3 (low) | 2 | 1 | 1 | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 7 | 9 | 0 | 43.8 (20.0 to 70.0) | 100.0 (100.0 to 100.0) | 60.9 (33.3 to 82.4) |
| `non_compete` | 12 | 11 | 3 | 1 | 78.6 (56.2 to 100.0) | 91.7 (71.4 to 100.0) | 84.6 (66.7 to 96.3) |
| `exclusivity` | 19 | 17 | 4 | 2 | 81.0 (61.1 to 95.7) | 89.5 (73.7 to 100.0) | 85.0 (71.0 to 95.0) |
| `no_solicit_of_customers` | 4 (low) | 3 | 0 | 1 | 100.0 (100.0 to 100.0) | 75.0 (0.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 5 | 1 | 0 | 83.3 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 90.9 (66.7 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 9 | 3 | 2 | 75.0 (45.5 to 100.0) | 81.8 (54.5 to 100.0) | 78.3 (53.3 to 93.3) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (33.3 to 100.0) | 88.9 (50.0 to 100.0) |
| `change_of_control` | 10 | 9 | 1 | 1 | 90.0 (66.7 to 100.0) | 90.0 (66.7 to 100.0) | 90.0 (72.7 to 100.0) |
| `anti_assignment` | 32 | 32 | 2 | 0 | 94.1 (85.2 to 100.0) | 100.0 (100.0 to 100.0) | 97.0 (92.0 to 100.0) |
| `revenue_or_profit_sharing` | 20 | 16 | 3 | 4 | 84.2 (64.7 to 100.0) | 80.0 (60.0 to 95.2) | 82.1 (66.7 to 93.0) |
| `price_restrictions` | 2 (low) | 2 | 13 | 0 | 13.3 (0.0 to 33.3) | 100.0 (100.0 to 100.0) | 23.5 (0.0 to 50.0) |
| `minimum_commitment` | 17 | 12 | 2 | 5 | 85.7 (61.5 to 100.0) | 70.6 (50.0 to 90.9) | 77.4 (56.0 to 91.7) |
| `volume_restriction` | 8 (low) | 3 | 2 | 5 | 60.0 (0.0 to 100.0) | 37.5 (0.0 to 71.4) | 46.2 (0.0 to 75.0) |
| `ip_ownership_assignment` | 8 (low) | 8 | 2 | 0 | 80.0 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 88.9 (66.7 to 100.0) |
| `joint_ip_ownership` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `license_grant` | 21 | 21 | 4 | 0 | 84.0 (68.0 to 96.3) | 100.0 (100.0 to 100.0) | 91.3 (81.0 to 98.1) |
| `non_transferable_license` | 12 | 11 | 4 | 1 | 73.3 (50.0 to 93.8) | 91.7 (72.7 to 100.0) | 81.5 (63.2 to 95.2) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 2 | 1 | 0 | 66.7 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 6 | 0 | 1 | 100.0 (100.0 to 100.0) | 85.7 (50.0 to 100.0) | 92.3 (66.7 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 16 | 28 | 0 | 36.4 (22.2 to 50.0) | 100.0 (100.0 to 100.0) | 53.3 (36.4 to 66.7) |
| `audit_rights` | 25 | 24 | 1 | 1 | 96.0 (87.0 to 100.0) | 96.0 (87.0 to 100.0) | 96.0 (89.4 to 100.0) |
| `uncapped_liability` | 6 (low) | 5 | 14 | 1 | 26.3 (8.3 to 46.7) | 83.3 (50.0 to 100.0) | 40.0 (14.3 to 61.5) |
| `cap_on_liability` | 28 | 16 | 1 | 12 | 94.1 (81.2 to 100.0) | 57.1 (40.9 to 76.2) | 71.1 (56.4 to 85.1) |
| `liquidated_damages` | 11 | 9 | 1 | 2 | 90.0 (66.7 to 100.0) | 81.8 (54.5 to 100.0) | 85.7 (66.7 to 100.0) |
| `warranty_duration` | 7 (low) | 3 | 4 | 4 | 42.9 (0.0 to 83.3) | 42.9 (0.0 to 80.0) | 42.9 (0.0 to 71.4) |
| `insurance` | 15 | 13 | 0 | 2 | 100.0 (100.0 to 100.0) | 86.7 (66.7 to 100.0) | 92.9 (80.0 to 100.0) |
| `covenant_not_to_sue` | 12 | 9 | 3 | 3 | 75.0 (50.0 to 100.0) | 75.0 (50.0 to 100.0) | 75.0 (54.5 to 92.3) |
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
| grounding | quote_not_found | error | 1 | 1 |
| consistency | notice_without_renewal | warning | 1 | 1 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 49 | 98.0 |
| repaired | 1 | 2.0 |
| needs_review | 0 | 0.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 100.0%**. 50 of 50 contracts passed automated checks (valid or repaired).

No split inputs recorded.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 81.1 / 86.7 / 83.8 | 81.1 / 86.7 / 83.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 78.5 / 81.5 / 76.3 | 78.5 / 81.5 / 76.3 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 92.0 / 92.0 / 92.0 | 92.0 / 92.0 / 92.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 91.0 / 86.6 / 88.8 | 91.0 / 86.6 / 88.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 88.9 / 87.1 / 88.0 | 88.9 / 87.1 / 88.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 82.1 / 100.0 / 90.2 | 82.1 / 100.0 / 90.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 95.6 / 95.6 / 95.6 | 95.6 / 95.6 / 95.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 72.0 / 83.7 / 77.4 | 72.0 / 83.7 / 77.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 57.1 / 66.7 / 61.5 | 57.1 / 66.7 / 61.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| valid or repaired | 50 | 81.1 (77.8 to 83.9) | 86.7 (83.0 to 89.8) | 83.8 (80.9 to 86.3) |

A review flag identifies a failed check. Both groups can contain errors.

### What the repairs took

- 1 repairs answered, 0 by a call in this run and 1 from the cache.
- 8,725 tokens in, 0 of them cached by the provider, and 1,014 out.
- $0.0038 at list price, $0.08 per 1,000 contracts of the run.
