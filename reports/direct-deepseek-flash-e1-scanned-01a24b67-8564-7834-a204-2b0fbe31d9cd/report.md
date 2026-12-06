# direct-deepseek-flash on e1-scanned

- Run `01a24b67-8564-7834-a204-2b0fbe31d9cd` of configuration `direct-deepseek-flash` on the `e1-scanned` list, at commit `957912c4b3207f139722b29ee12fc031e43cd40a`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `direct`.
- Started 2026-12-06 12:50 UTC, ceiling $0.80.
- Contracts answered: **48 of 50** (2 failed, 29 needs_review, 1 repaired, 18 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.3432, $6.86 per 1,000 contracts. Spent in this run: $0.3134; the rest came from the cache.
- Seconds per contract: mean 14.2, median 12.1, 95th percentile 31.5.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 81.0 (77.7 to 84.1) | 79.2 (71.5 to 85.6) | 80.1 (75.3 to 83.9) |
| Macro (mean of the 41 fields) | 77.9 (72.1 to 81.9) | 70.0 (59.5 to 82.2) | 69.8 (60.1 to 76.2) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 91.7 (82.6 to 98.0) | 88.0 (78.0 to 96.0) | 89.8 (80.8 to 97.0) |
| entity_list | 164 | 89.3 (81.5 to 93.8) | 81.1 (67.4 to 89.9) | 85.0 (75.1 to 91.1) |
| date | 101 | 87.5 (78.7 to 94.4) | 83.2 (75.8 to 89.7) | 85.3 (78.3 to 90.5) |
| duration | 23 | 75.0 (55.6 to 91.7) | 91.3 (77.8 to 100.0) | 82.4 (66.7 to 92.9) |
| jurisdiction | 45 | 95.3 (88.4 to 100.0) | 91.1 (81.4 to 97.9) | 93.2 (85.4 to 98.9) |
| clause | 338 | 72.7 (68.1 to 77.3) | 73.4 (62.4 to 82.9) | 73.0 (66.4 to 78.4) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 44 | 4 | 6 | 91.7 (82.6 to 98.0) | 88.0 (78.0 to 96.0) | 89.8 (80.8 to 97.0) |
| `parties` | 164 | 133 | 16 | 31 | 89.3 (81.5 to 93.8) | 81.1 (67.4 to 89.9) | 85.0 (75.1 to 91.1) |
| `agreement_date` | 41 | 33 | 2 | 8 | 94.3 (85.3 to 100.0) | 80.5 (67.5 to 91.7) | 86.8 (76.9 to 93.8) |
| `effective_date` | 31 | 31 | 7 | 0 | 81.6 (68.3 to 92.5) | 100.0 (100.0 to 100.0) | 89.9 (81.2 to 96.1) |
| `expiration_date` | 29 | 20 | 3 | 9 | 87.0 (70.6 to 100.0) | 69.0 (52.0 to 85.0) | 76.9 (61.5 to 88.9) |
| `renewal_term` | 15 | 14 | 2 | 1 | 87.5 (69.2 to 100.0) | 93.3 (78.6 to 100.0) | 90.3 (76.9 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 7 | 5 | 1 | 58.3 (30.0 to 85.7) | 87.5 (60.0 to 100.0) | 70.0 (42.1 to 90.0) |
| `governing_law` | 45 | 41 | 2 | 4 | 95.3 (88.4 to 100.0) | 91.1 (81.4 to 97.9) | 93.2 (85.4 to 98.9) |
| `most_favored_nation` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 6 | 7 | 1 | 46.2 (18.2 to 76.5) | 85.7 (50.0 to 100.0) | 60.0 (28.6 to 83.3) |
| `non_compete` | 12 | 9 | 3 | 3 | 75.0 (50.0 to 100.0) | 75.0 (46.7 to 100.0) | 75.0 (51.9 to 91.7) |
| `exclusivity` | 19 | 16 | 2 | 3 | 88.9 (71.4 to 100.0) | 84.2 (66.7 to 100.0) | 86.5 (73.3 to 96.8) |
| `no_solicit_of_customers` | 4 (low) | 2 | 0 | 2 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 4 | 1 | 1 | 80.0 (33.3 to 100.0) | 80.0 (33.3 to 100.0) | 80.0 (33.3 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 9 | 2 | 2 | 81.8 (54.5 to 100.0) | 81.8 (54.5 to 100.0) | 81.8 (57.1 to 96.3) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (33.3 to 100.0) | 88.9 (50.0 to 100.0) |
| `change_of_control` | 10 | 7 | 1 | 3 | 87.5 (60.0 to 100.0) | 70.0 (37.5 to 100.0) | 77.8 (50.0 to 95.7) |
| `anti_assignment` | 32 | 30 | 2 | 2 | 93.8 (84.0 to 100.0) | 93.8 (84.4 to 100.0) | 93.8 (86.7 to 98.7) |
| `revenue_or_profit_sharing` | 20 | 14 | 1 | 6 | 93.3 (76.9 to 100.0) | 70.0 (48.0 to 89.5) | 80.0 (61.5 to 92.9) |
| `price_restrictions` | 2 (low) | 2 | 9 | 0 | 18.2 (0.0 to 42.9) | 100.0 (100.0 to 100.0) | 30.8 (0.0 to 60.0) |
| `minimum_commitment` | 17 | 10 | 1 | 7 | 90.9 (66.7 to 100.0) | 58.8 (35.7 to 83.3) | 71.4 (48.0 to 88.2) |
| `volume_restriction` | 8 (low) | 3 | 3 | 5 | 50.0 (0.0 to 100.0) | 37.5 (0.0 to 71.4) | 42.9 (0.0 to 71.4) |
| `ip_ownership_assignment` | 8 (low) | 7 | 3 | 1 | 70.0 (40.0 to 100.0) | 87.5 (60.0 to 100.0) | 77.8 (50.0 to 94.7) |
| `joint_ip_ownership` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `license_grant` | 21 | 20 | 4 | 1 | 83.3 (66.7 to 95.8) | 95.2 (84.2 to 100.0) | 88.9 (76.9 to 97.3) |
| `non_transferable_license` | 12 | 9 | 5 | 3 | 64.3 (38.5 to 88.9) | 75.0 (50.0 to 100.0) | 69.2 (47.1 to 87.0) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 5 | 0 | 2 | 100.0 (100.0 to 100.0) | 71.4 (33.3 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 14 | 24 | 2 | 36.8 (20.6 to 51.3) | 87.5 (66.7 to 100.0) | 51.9 (32.7 to 65.5) |
| `audit_rights` | 25 | 21 | 1 | 4 | 95.5 (85.7 to 100.0) | 84.0 (69.2 to 96.4) | 89.4 (79.1 to 97.6) |
| `uncapped_liability` | 6 (low) | 3 | 13 | 3 | 18.8 (0.0 to 41.7) | 50.0 (0.0 to 100.0) | 27.3 (0.0 to 52.2) |
| `cap_on_liability` | 28 | 17 | 0 | 11 | 100.0 (100.0 to 100.0) | 60.7 (44.4 to 79.2) | 75.6 (61.5 to 88.4) |
| `liquidated_damages` | 11 | 6 | 1 | 5 | 85.7 (50.0 to 100.0) | 54.5 (22.2 to 83.3) | 66.7 (33.3 to 88.0) |
| `warranty_duration` | 7 (low) | 3 | 3 | 4 | 50.0 (0.0 to 100.0) | 42.9 (0.0 to 80.0) | 46.2 (0.0 to 75.0) |
| `insurance` | 15 | 12 | 1 | 3 | 92.3 (72.7 to 100.0) | 80.0 (58.3 to 100.0) | 85.7 (66.7 to 97.0) |
| `covenant_not_to_sue` | 12 | 7 | 1 | 5 | 87.5 (60.0 to 100.0) | 58.3 (28.6 to 87.5) | 70.0 (40.0 to 91.7) |
| `third_party_beneficiary` | 4 (low) | 2 | 3 | 2 | 40.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 44.4 (0.0 to 80.0) |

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

| Contract | Status | Why |
|---|---|---|
| GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement.PDF | failed | 115 pages make 14,282,364 bytes of pictures, over the 10,000,000 one request may hold |
| VerizonAbsLlc_20200123_8-K_EX-10.4_11952335_EX-10.4_Service Agreement.pdf | failed | 106 pages make 10,527,064 bytes of pictures, over the 10,000,000 one request may hold |

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| grounding | quote_not_found | error | 93 | 29 |
| structure | cut_off | error | 1 | 1 |
| structure | json_invalid | error | 1 | 1 |
| consistency | notice_without_renewal | warning | 3 | 3 |
| grounding | quote_misread | warning | 24 | 12 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 18 | 36.0 |
| repaired | 1 | 2.0 |
| needs_review | 29 | 58.0 |
| failed | 2 | 4.0 |

**Straight-through rate: 38.0%**. 19 of 50 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 27 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 80.9 / 77.4 / 79.1 | 81.0 / 79.2 / 80.1 | +0.1 (+0.0 to +0.4) | +1.8 (+0.0 to +5.6) | +1.0 (+0.0 to +3.2) |
| Macro | 77.6 / 68.4 / 68.8 | 77.9 / 70.0 / 69.8 | +0.2 (+0.0 to +0.9) | +1.6 (+0.0 to +5.0) | +0.9 (+0.0 to +3.2) |
| text | 91.5 / 86.0 / 88.7 | 91.7 / 88.0 / 89.8 | +0.2 (+0.0 to +0.7) | +2.0 (+0.0 to +6.0) | +1.1 (+0.0 to +3.6) |
| entity_list | 89.1 / 79.9 / 84.2 | 89.3 / 81.1 / 85.0 | +0.1 (+0.0 to +0.7) | +1.2 (+0.0 to +4.7) | +0.7 (+0.0 to +3.0) |
| date | 87.4 / 82.2 / 84.7 | 87.5 / 83.2 / 85.3 | +0.1 (+0.0 to +0.4) | +1.0 (+0.0 to +3.2) | +0.6 (+0.0 to +1.9) |
| duration | 73.1 / 82.6 / 77.6 | 75.0 / 91.3 / 82.4 | +1.9 (+0.0 to +7.2) | +8.7 (+0.0 to +26.7) | +4.8 (+0.0 to +16.2) |
| jurisdiction | 95.2 / 88.9 / 92.0 | 95.3 / 91.1 / 93.2 | +0.1 (+0.0 to +0.5) | +2.2 (+0.0 to +6.8) | +1.2 (+0.0 to +3.9) |
| clause | 72.7 / 71.6 / 72.1 | 72.7 / 73.4 / 73.0 | +0.1 (-0.1 to +0.3) | +1.8 (+0.0 to +5.6) | +0.9 (+0.0 to +3.0) |
| `document_name` | 91.5 / 86.0 / 88.7 | 91.7 / 88.0 / 89.8 | +0.2 (+0.0 to +0.7) | +2.0 (+0.0 to +6.0) | +1.1 (+0.0 to +3.6) |
| `parties` | 89.1 / 79.9 / 84.2 | 89.3 / 81.1 / 85.0 | +0.1 (+0.0 to +0.7) | +1.2 (+0.0 to +4.7) | +0.7 (+0.0 to +3.0) |
| `agreement_date` | 94.1 / 78.0 / 85.3 | 94.3 / 80.5 / 86.8 | +0.2 (+0.0 to +0.8) | +2.4 (+0.0 to +7.5) | +1.5 (+0.0 to +4.9) |
| `renewal_term` | 86.7 / 86.7 / 86.7 | 87.5 / 93.3 / 90.3 | +0.8 (+0.0 to +3.6) | +6.7 (+0.0 to +20.0) | +3.7 (+0.0 to +12.4) |
| `notice_to_terminate_renewal` | 54.5 / 75.0 / 63.2 | 58.3 / 87.5 / 70.0 | +3.8 (+0.0 to +15.0) | +12.5 (+0.0 to +42.9) | +6.8 (+0.0 to +24.4) |
| `governing_law` | 95.2 / 88.9 / 92.0 | 95.3 / 91.1 / 93.2 | +0.1 (+0.0 to +0.5) | +2.2 (+0.0 to +6.8) | +1.2 (+0.0 to +3.9) |
| `competitive_restriction_exception` | 50.0 / 85.7 / 63.2 | 46.2 / 85.7 / 60.0 | -3.8 (-13.8 to +0.0) | +0.0 (+0.0 to +0.0) | -3.2 (-10.0 to +0.0) |
| `non_compete` | 72.7 / 66.7 / 69.6 | 75.0 / 75.0 / 75.0 | +2.3 (+0.0 to +9.5) | +8.3 (+0.0 to +25.0) | +5.4 (+0.0 to +17.9) |
| `revenue_or_profit_sharing` | 92.9 / 65.0 / 76.5 | 93.3 / 70.0 / 80.0 | +0.5 (+0.0 to +2.9) | +5.0 (+0.0 to +15.8) | +3.5 (+0.0 to +11.8) |
| `license_grant` | 82.6 / 90.5 / 86.4 | 83.3 / 95.2 / 88.9 | +0.7 (+0.0 to +2.8) | +4.8 (+0.0 to +14.8) | +2.5 (+0.0 to +8.2) |
| `non_transferable_license` | 61.5 / 66.7 / 64.0 | 64.3 / 75.0 / 69.2 | +2.7 (+0.0 to +10.0) | +8.3 (+0.0 to +25.0) | +5.2 (+0.0 to +17.1) |
| `post_termination_services` | 37.8 / 87.5 / 52.8 | 36.8 / 87.5 / 51.9 | -1.0 (-3.2 to +0.0) | +0.0 (+0.0 to +0.0) | -1.0 (-3.0 to +0.0) |
| `audit_rights` | 95.2 / 80.0 / 87.0 | 95.5 / 84.0 / 89.4 | +0.2 (+0.0 to +1.2) | +4.0 (+0.0 to +12.5) | +2.4 (+0.0 to +7.9) |
| `liquidated_damages` | 83.3 / 45.5 / 58.8 | 85.7 / 54.5 / 66.7 | +2.4 (+0.0 to +13.3) | +9.1 (+0.0 to +28.6) | +7.8 (+0.0 to +27.6) |
| Micro, only the contracts with a repair | 79.3 / 79.5 / 79.4 | 79.5 / 82.4 / 80.9 | +0.2 (+0.0 to +0.9) | +3.0 (+0.0 to +9.5) | +1.6 (+0.0 to +5.3) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 29 | 79.5 (75.3 to 83.6) | 82.0 (76.9 to 86.9) | 80.7 (77.1 to 84.0) |
| valid or repaired | 19 | 83.4 (79.1 to 86.7) | 86.3 (79.3 to 92.0) | 84.8 (79.8 to 88.6) |

The records that need review are not clearly worse than the others, so the flag is not doing its job.

### What the repairs took

- 30 repairs answered, 27 by a call in this run and 3 from the cache.
- 557,081 tokens in, 436,764 of them cached by the provider, and 46,562 out.
- $0.0946 at list price, $1.89 per 1,000 contracts of the run.
- 9.0 seconds for each call.
