# direct-deepseek-flash on smoke-scanned

- Run `01a2484f-15c6-7b0c-8042-b7e6da071734` of configuration `direct-deepseek-flash` on the `smoke-scanned` list, at commit `5e9848cfc3c72cd433f214347a6b07cebd7d5ca6`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `direct`.
- Started 2026-12-05 22:24 UTC, ceiling $0.30.
- Contracts answered: **5 of 5** (4 needs_review, 1 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.0334, $6.67 per 1,000 contracts. Spent in this run: $0.0334; the rest came from the cache.
- Seconds per contract: mean 15.1, median 12.6, 95th percentile 24.0.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 77.8 (67.1 to 85.3) | 83.6 (79.4 to 87.7) | 80.6 (73.3 to 85.5) |
| Macro (mean of the 41 fields) | 72.5 (64.8 to 85.9) | 77.9 (73.0 to 86.7) | 64.5 (57.0 to 75.8) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 5 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| entity_list | 13 | 76.9 (60.0 to 92.3) | 76.9 (60.0 to 92.3) | 76.9 (60.0 to 92.3) |
| date | 12 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| duration | 2 | 66.7 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (66.7 to 100.0) |
| jurisdiction | 4 | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) |
| clause | 31 | 68.6 (58.1 to 80.6) | 77.4 (67.9 to 84.8) | 72.7 (66.7 to 81.7) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 5 (low) | 5 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `parties` | 13 | 10 | 3 | 3 | 76.9 (60.0 to 92.3) | 76.9 (60.0 to 92.3) | 76.9 (60.0 to 92.3) |
| `agreement_date` | 4 (low) | 4 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `effective_date` | 5 (low) | 5 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `expiration_date` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `renewal_term` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `notice_to_terminate_renewal` | 0 (low) | 0 | 1 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `governing_law` | 4 (low) | 3 | 1 | 1 | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) |
| `most_favored_nation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `competitive_restriction_exception` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_compete` | 1 (low) | 1 | 2 | 0 | 33.3 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `exclusivity` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `no_solicit_of_customers` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `no_solicit_of_employees` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_disparagement` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `termination_for_convenience` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `right_of_first_refusal_offer_or_negotiation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `change_of_control` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `anti_assignment` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `revenue_or_profit_sharing` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (40.0 to 100.0) | 88.9 (57.1 to 100.0) |
| `price_restrictions` | 0 (low) | 0 | 1 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `minimum_commitment` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `volume_restriction` | 1 (low) | 0 | 1 | 1 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `ip_ownership_assignment` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `joint_ip_ownership` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `license_grant` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_transferable_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensor` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `affiliate_license_licensee` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `unlimited_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `irrevocable_or_perpetual_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `source_code_escrow` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `post_termination_services` | 0 (low) | 0 | 4 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `audit_rights` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `uncapped_liability` | 0 (low) | 0 | 1 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `cap_on_liability` | 3 (low) | 2 | 0 | 1 | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `liquidated_damages` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `warranty_duration` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `insurance` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `covenant_not_to_sue` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `third_party_beneficiary` | 0 (low) | 0 | 0 | 0 | - | - | - |

## Cases skipped, by rule

| Field | Rule | Contracts |
|---|---|---|
| `agreement_date` | redacted | 1 |
| `renewal_term` | passage only | 1 |

## Contracts without a record

None.

## Validation

### Problems in the first answers

| Layer | Rule | Severity | Problems | Contracts |
|---|---|---|---|---|
| grounding | quote_not_found | error | 15 | 4 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 1 | 20.0 |
| repaired | 0 | 0.0 |
| needs_review | 4 | 80.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 20.0%**. 1 of 5 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 77.8 / 83.6 / 80.6 | 77.8 / 83.6 / 80.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 72.5 / 77.9 / 64.5 | 72.5 / 77.9 / 64.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 100.0 / 100.0 / 100.0 | 100.0 / 100.0 / 100.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 76.9 / 76.9 / 76.9 | 76.9 / 76.9 / 76.9 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 100.0 / 100.0 / 100.0 | 100.0 / 100.0 / 100.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 66.7 / 100.0 / 80.0 | 66.7 / 100.0 / 80.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 75.0 / 75.0 / 75.0 | 75.0 / 75.0 / 75.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 68.6 / 77.4 / 72.7 | 68.6 / 77.4 / 72.7 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 77.4 / 82.8 / 80.0 | 77.4 / 82.8 / 80.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 4 | 77.4 (64.1 to 85.7) | 82.8 (77.4 to 87.1) | 80.0 (70.1 to 85.7) |
| valid or repaired | 1 | 80.0 (80.0 to 80.0) | 88.9 (88.9 to 88.9) | 84.2 (84.2 to 84.2) |

Records that need review: 4. That is too few to tell whether they are worse than the others.

### What the repairs took

- 4 repairs answered, 4 by a call in this run and 0 from the cache.
- 73,535 tokens in, 60,788 of them cached by the provider, and 5,329 out.
- $0.0106 at list price, $2.12 per 1,000 contracts of the run.
- 7.5 seconds for each call.
