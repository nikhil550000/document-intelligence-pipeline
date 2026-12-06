# direct-deepseek-flash on e1

- Run `01a24864-5481-72b8-bbac-2d7cbf366bf1` of configuration `direct-deepseek-flash` on the `e1` list, at commit `957912c4b3207f139722b29ee12fc031e43cd40a`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `direct`.
- Started 2026-12-05 22:47 UTC, ceiling $0.80.
- Contracts answered: **48 of 50** (2 failed, 26 needs_review, 1 repaired, 21 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.3502, $7.00 per 1,000 contracts. Spent in this run: $0.3221; the rest came from the cache.
- Seconds per contract: mean 12.9, median 10.8, 95th percentile 30.3.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 80.4 (77.3 to 83.4) | 78.6 (71.0 to 85.2) | 79.5 (75.1 to 83.3) |
| Macro (mean of the 41 fields) | 78.1 (72.8 to 81.8) | 70.1 (59.2 to 81.6) | 69.9 (60.3 to 76.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 91.7 (83.3 to 98.0) | 88.0 (78.0 to 96.0) | 89.8 (80.9 to 97.0) |
| entity_list | 164 | 88.7 (80.2 to 93.9) | 81.7 (67.2 to 90.6) | 85.1 (74.7 to 91.7) |
| date | 101 | 85.4 (77.9 to 92.2) | 81.2 (73.9 to 88.3) | 83.2 (77.3 to 88.4) |
| duration | 23 | 75.0 (56.5 to 90.9) | 91.3 (78.3 to 100.0) | 82.4 (68.3 to 93.3) |
| jurisdiction | 45 | 93.0 (84.4 to 100.0) | 88.9 (78.6 to 97.7) | 90.9 (81.5 to 97.8) |
| clause | 338 | 72.6 (68.0 to 76.7) | 72.8 (61.7 to 82.3) | 72.7 (66.4 to 78.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 44 | 4 | 6 | 91.7 (83.3 to 98.0) | 88.0 (78.0 to 96.0) | 89.8 (80.9 to 97.0) |
| `parties` | 164 | 134 | 17 | 30 | 88.7 (80.2 to 93.9) | 81.7 (67.2 to 90.6) | 85.1 (74.7 to 91.7) |
| `agreement_date` | 41 | 34 | 2 | 7 | 94.4 (85.0 to 100.0) | 82.9 (71.4 to 93.0) | 88.3 (79.1 to 96.1) |
| `effective_date` | 31 | 29 | 8 | 2 | 78.4 (64.7 to 90.6) | 93.5 (83.9 to 100.0) | 85.3 (74.3 to 94.1) |
| `expiration_date` | 29 | 19 | 4 | 10 | 82.6 (65.0 to 96.0) | 65.5 (47.8 to 81.8) | 73.1 (56.0 to 85.7) |
| `renewal_term` | 15 | 14 | 2 | 1 | 87.5 (69.2 to 100.0) | 93.3 (78.6 to 100.0) | 90.3 (76.9 to 100.0) |
| `notice_to_terminate_renewal` | 8 (low) | 7 | 5 | 1 | 58.3 (28.6 to 85.7) | 87.5 (60.0 to 100.0) | 70.0 (42.1 to 92.3) |
| `governing_law` | 45 | 40 | 3 | 5 | 93.0 (84.4 to 100.0) | 88.9 (78.6 to 97.7) | 90.9 (81.5 to 97.8) |
| `most_favored_nation` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `competitive_restriction_exception` | 7 (low) | 4 | 8 | 3 | 33.3 (8.3 to 66.7) | 57.1 (16.7 to 100.0) | 42.1 (12.5 to 66.7) |
| `non_compete` | 12 | 9 | 3 | 3 | 75.0 (50.0 to 100.0) | 75.0 (46.7 to 100.0) | 75.0 (51.9 to 91.7) |
| `exclusivity` | 19 | 16 | 4 | 3 | 80.0 (61.1 to 95.5) | 84.2 (66.7 to 100.0) | 82.1 (66.7 to 93.9) |
| `no_solicit_of_customers` | 4 (low) | 3 | 0 | 1 | 100.0 (100.0 to 100.0) | 75.0 (0.0 to 100.0) | 85.7 (0.0 to 100.0) |
| `no_solicit_of_employees` | 5 (low) | 4 | 1 | 1 | 80.0 (33.3 to 100.0) | 80.0 (33.3 to 100.0) | 80.0 (33.3 to 100.0) |
| `non_disparagement` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `termination_for_convenience` | 11 | 9 | 2 | 2 | 81.8 (54.5 to 100.0) | 81.8 (54.5 to 100.0) | 81.8 (57.1 to 96.3) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (33.3 to 100.0) | 88.9 (50.0 to 100.0) |
| `change_of_control` | 10 | 7 | 1 | 3 | 87.5 (60.0 to 100.0) | 70.0 (37.5 to 100.0) | 77.8 (50.0 to 95.7) |
| `anti_assignment` | 32 | 29 | 3 | 3 | 90.6 (80.0 to 100.0) | 90.6 (79.3 to 100.0) | 90.6 (81.5 to 97.1) |
| `revenue_or_profit_sharing` | 20 | 14 | 1 | 6 | 93.3 (76.9 to 100.0) | 70.0 (48.0 to 89.5) | 80.0 (61.5 to 92.9) |
| `price_restrictions` | 2 (low) | 2 | 11 | 0 | 15.4 (0.0 to 37.5) | 100.0 (100.0 to 100.0) | 26.7 (0.0 to 54.5) |
| `minimum_commitment` | 17 | 9 | 2 | 8 | 81.8 (54.5 to 100.0) | 52.9 (30.8 to 76.9) | 64.3 (40.0 to 81.8) |
| `volume_restriction` | 8 (low) | 3 | 1 | 5 | 75.0 (0.0 to 100.0) | 37.5 (0.0 to 71.4) | 50.0 (0.0 to 80.0) |
| `ip_ownership_assignment` | 8 (low) | 7 | 3 | 1 | 70.0 (40.0 to 100.0) | 87.5 (60.0 to 100.0) | 77.8 (50.0 to 95.2) |
| `joint_ip_ownership` | 3 (low) | 1 | 0 | 2 | 100.0 (100.0 to 100.0) | 33.3 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `license_grant` | 21 | 20 | 2 | 1 | 90.9 (76.9 to 100.0) | 95.2 (84.2 to 100.0) | 93.0 (83.3 to 100.0) |
| `non_transferable_license` | 12 | 10 | 5 | 2 | 66.7 (41.7 to 90.0) | 83.3 (61.5 to 100.0) | 74.1 (52.2 to 91.4) |
| `affiliate_license_licensor` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensee` | 2 (low) | 1 | 1 | 1 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 5 | 0 | 2 | 100.0 (100.0 to 100.0) | 71.4 (33.3 to 100.0) | 83.3 (50.0 to 100.0) |
| `source_code_escrow` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `post_termination_services` | 16 | 13 | 24 | 3 | 35.1 (19.4 to 50.0) | 81.2 (58.8 to 100.0) | 49.1 (30.4 to 63.3) |
| `audit_rights` | 25 | 22 | 0 | 3 | 100.0 (100.0 to 100.0) | 88.0 (73.9 to 100.0) | 93.6 (85.0 to 100.0) |
| `uncapped_liability` | 6 (low) | 4 | 12 | 2 | 25.0 (5.9 to 47.4) | 66.7 (25.0 to 100.0) | 36.4 (10.0 to 60.0) |
| `cap_on_liability` | 28 | 15 | 0 | 13 | 100.0 (100.0 to 100.0) | 53.6 (36.0 to 71.1) | 69.8 (52.9 to 83.1) |
| `liquidated_damages` | 11 | 6 | 2 | 5 | 75.0 (40.0 to 100.0) | 54.5 (22.2 to 83.3) | 63.2 (30.8 to 84.6) |
| `warranty_duration` | 7 (low) | 3 | 2 | 4 | 60.0 (0.0 to 100.0) | 42.9 (0.0 to 80.0) | 50.0 (0.0 to 80.0) |
| `insurance` | 15 | 12 | 1 | 3 | 92.3 (72.7 to 100.0) | 80.0 (58.3 to 100.0) | 85.7 (66.7 to 97.0) |
| `covenant_not_to_sue` | 12 | 8 | 1 | 4 | 88.9 (62.5 to 100.0) | 66.7 (37.5 to 92.3) | 76.2 (50.0 to 94.1) |
| `third_party_beneficiary` | 4 (low) | 2 | 2 | 2 | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 100.0) | 50.0 (0.0 to 88.9) |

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
| GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement.PDF | failed | 115 pages make 15,551,340 bytes of pictures, over the 10,000,000 one request may hold |
| VerizonAbsLlc_20200123_8-K_EX-10.4_11952335_EX-10.4_Service Agreement.pdf | failed | 106 pages make 10,814,016 bytes of pictures, over the 10,000,000 one request may hold |

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| grounding | quote_not_found | error | 86 | 26 |
| structure | cut_off | error | 1 | 1 |
| structure | json_invalid | error | 1 | 1 |
| consistency | notice_without_renewal | warning | 2 | 2 |
| grounding | quote_misread | warning | 29 | 21 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 21 | 42.0 |
| repaired | 1 | 2.0 |
| needs_review | 26 | 52.0 |
| failed | 2 | 4.0 |

**Straight-through rate: 44.0%**. 22 of 50 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 37 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 80.4 / 77.9 / 79.2 | 80.4 / 78.6 / 79.5 | +0.0 (+0.0 to +0.1) | +0.7 (+0.0 to +2.3) | +0.4 (+0.0 to +1.3) |
| Macro | 78.1 / 69.9 / 69.9 | 78.1 / 70.1 / 69.9 | -0.0 (-0.1 to +0.0) | +0.1 (+0.0 to +0.5) | +0.1 (+0.0 to +0.2) |
| text | 91.5 / 86.0 / 88.7 | 91.7 / 88.0 / 89.8 | +0.2 (+0.0 to +0.8) | +2.0 (+0.0 to +6.0) | +1.1 (+0.0 to +3.9) |
| entity_list | 88.5 / 79.9 / 84.0 | 88.7 / 81.7 / 85.1 | +0.2 (+0.0 to +1.2) | +1.8 (+0.0 to +7.1) | +1.1 (+0.0 to +4.5) |
| date | 85.4 / 81.2 / 83.2 | 85.4 / 81.2 / 83.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 75.0 / 91.3 / 82.4 | 75.0 / 91.3 / 82.4 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 92.9 / 86.7 / 89.7 | 93.0 / 88.9 / 90.9 | +0.2 (+0.0 to +0.8) | +2.2 (+0.0 to +7.5) | +1.3 (+0.0 to +4.5) |
| clause | 72.8 / 72.8 / 72.8 | 72.6 / 72.8 / 72.7 | -0.2 (-0.8 to +0.0) | +0.0 (+0.0 to +0.0) | -0.1 (-0.4 to +0.0) |
| `document_name` | 91.5 / 86.0 / 88.7 | 91.7 / 88.0 / 89.8 | +0.2 (+0.0 to +0.8) | +2.0 (+0.0 to +6.0) | +1.1 (+0.0 to +3.9) |
| `parties` | 88.5 / 79.9 / 84.0 | 88.7 / 81.7 / 85.1 | +0.2 (+0.0 to +1.2) | +1.8 (+0.0 to +7.1) | +1.1 (+0.0 to +4.5) |
| `governing_law` | 92.9 / 86.7 / 89.7 | 93.0 / 88.9 / 90.9 | +0.2 (+0.0 to +0.8) | +2.2 (+0.0 to +7.5) | +1.3 (+0.0 to +4.5) |
| `post_termination_services` | 36.1 / 81.2 / 50.0 | 35.1 / 81.2 / 49.1 | -1.0 (-3.6 to +0.0) | +0.0 (+0.0 to +0.0) | -0.9 (-3.4 to +0.0) |
| Micro, only the contracts with a repair | 80.3 / 78.7 / 79.5 | 80.3 / 80.0 / 80.1 | +0.0 (-0.0 to +0.2) | +1.2 (+0.0 to +3.9) | +0.6 (+0.0 to +2.1) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 26 | 79.9 (76.3 to 83.7) | 79.6 (74.0 to 84.7) | 79.8 (76.0 to 83.0) |
| valid or repaired | 22 | 81.0 (76.5 to 84.9) | 87.9 (83.1 to 91.6) | 84.4 (80.3 to 87.7) |

The records that need review are not clearly worse than the others, so the flag is not doing its job.

### What the repairs took

- 27 repairs answered, 26 by a call in this run and 1 from the cache.
- 495,827 tokens in, 352,684 of them cached by the provider, and 44,796 out.
- $0.0988 at list price, $1.98 per 1,000 contracts of the run.
- 8.1 seconds for each call.
