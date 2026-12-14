# docling-deepseek-flash on smoke

- Run `01a2484f-ed83-7cae-bcbc-96adf611a7a2` of configuration `docling-deepseek-flash` on the `smoke` list, at commit `5e9848cfc3c72cd433f214347a6b07cebd7d5ca6`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `docling`.
- Started 2026-12-05 22:25 UTC, ceiling $0.30.
- Contracts answered: **5 of 5** (5 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.0220, $4.39 per 1,000 contracts. Spent in this run: $0.0220; the rest came from the cache.
- Seconds per contract: mean 51.2, median 24.5, 95th percentile 106.1.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 77.9 (69.1 to 85.1) | 79.1 (68.5 to 91.1) | 78.5 (69.6 to 87.4) |
| Macro (mean of the 41 fields) | 79.9 (71.2 to 86.4) | 75.9 (62.5 to 89.8) | 70.1 (56.4 to 80.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 5 | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) |
| entity_list | 13 | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) |
| date | 12 | 90.9 (75.0 to 100.0) | 83.3 (63.6 to 100.0) | 87.0 (72.0 to 100.0) |
| duration | 2 | 66.7 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (66.7 to 100.0) |
| jurisdiction | 4 | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) |
| clause | 31 | 71.9 (64.7 to 80.6) | 74.2 (60.6 to 88.0) | 73.0 (64.4 to 82.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 5 (low) | 4 | 1 | 1 | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) |
| `parties` | 13 | 11 | 2 | 2 | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) |
| `agreement_date` | 4 (low) | 4 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `effective_date` | 5 (low) | 3 | 1 | 2 | 75.0 (25.0 to 100.0) | 60.0 (20.0 to 100.0) | 66.7 (22.2 to 100.0) |
| `expiration_date` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `renewal_term` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `notice_to_terminate_renewal` | 0 (low) | 0 | 1 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `governing_law` | 4 (low) | 3 | 1 | 1 | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) |
| `most_favored_nation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `competitive_restriction_exception` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_compete` | 1 (low) | 1 | 2 | 0 | 33.3 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) |
| `exclusivity` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `no_solicit_of_customers` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `no_solicit_of_employees` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_disparagement` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `termination_for_convenience` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `right_of_first_refusal_offer_or_negotiation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `change_of_control` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `anti_assignment` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `revenue_or_profit_sharing` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (40.0 to 100.0) | 88.9 (57.1 to 100.0) |
| `price_restrictions` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `minimum_commitment` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `volume_restriction` | 1 (low) | 0 | 1 | 1 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `ip_ownership_assignment` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `joint_ip_ownership` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `license_grant` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `non_transferable_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensor` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `affiliate_license_licensee` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `unlimited_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `irrevocable_or_perpetual_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `source_code_escrow` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `post_termination_services` | 0 (low) | 0 | 5 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `audit_rights` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `uncapped_liability` | 0 (low) | 0 | 0 | 0 | - | - | - |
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

The checks found nothing.

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 5 | 100.0 |
| repaired | 0 | 0.0 |
| needs_review | 0 | 0.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 100.0%**. 5 of 5 contracts passed automated checks (valid or repaired).

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 77.9 / 79.1 / 78.5 | 77.9 / 79.1 / 78.5 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 79.9 / 75.9 / 70.1 | 79.9 / 75.9 / 70.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 80.0 / 80.0 / 80.0 | 80.0 / 80.0 / 80.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 84.6 / 84.6 / 84.6 | 84.6 / 84.6 / 84.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 90.9 / 83.3 / 87.0 | 90.9 / 83.3 / 87.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 66.7 / 100.0 / 80.0 | 66.7 / 100.0 / 80.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 75.0 / 75.0 / 75.0 | 75.0 / 75.0 / 75.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 71.9 / 74.2 / 73.0 | 71.9 / 74.2 / 73.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| valid or repaired | 5 | 77.9 (69.1 to 85.1) | 79.1 (68.5 to 91.1) | 78.5 (69.6 to 87.4) |

Passed automated checks: 5. Of those, 5 differed from CUAD on at least one scored answer.

### What the repairs took

No repair was answered.
