# pdfium-glm-5p3 on smoke

- Run `01a24c69-2280-7a81-b2cd-1d467e4f355d` of configuration `pdfium-glm-5p3` on the `smoke` list, at commit `be8eac27883074a052d269760917be6125762b09`.
- Model `accounts/fireworks/models/glm-5p3`, prompt version 1, parser `pdfium`.
- Started 2026-12-06 17:31 UTC, ceiling $1.00.
- Contracts answered: **5 of 5** (1 repaired, 4 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.1460, $29.21 per 1,000 contracts. Spent in this run: $0.1460; the rest came from the cache.
- Seconds per contract: mean 16.7, median 13.8, 95th percentile 29.7.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 70.2 (60.5 to 78.8) | 88.1 (81.7 to 94.9) | 78.1 (70.5 to 85.9) |
| Macro (mean of the 41 fields) | 68.0 (61.0 to 72.7) | 86.8 (78.2 to 96.2) | 67.6 (58.6 to 72.3) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 5 | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) |
| entity_list | 13 | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) |
| date | 12 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| duration | 2 | 66.7 (50.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (66.7 to 100.0) |
| jurisdiction | 4 | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) |
| clause | 31 | 57.4 (48.7 to 68.9) | 87.1 (71.4 to 100.0) | 69.2 (59.4 to 79.5) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 5 (low) | 4 | 1 | 1 | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) | 80.0 (40.0 to 100.0) |
| `parties` | 13 | 11 | 2 | 2 | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) | 84.6 (69.2 to 100.0) |
| `agreement_date` | 4 (low) | 4 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `effective_date` | 5 (low) | 5 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `expiration_date` | 3 (low) | 3 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `renewal_term` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `notice_to_terminate_renewal` | 0 (low) | 0 | 1 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `governing_law` | 4 (low) | 3 | 1 | 1 | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) | 75.0 (25.0 to 100.0) |
| `most_favored_nation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `competitive_restriction_exception` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_compete` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `exclusivity` | 3 (low) | 3 | 1 | 0 | 75.0 (25.0 to 100.0) | 100.0 (100.0 to 100.0) | 85.7 (40.0 to 100.0) |
| `no_solicit_of_customers` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `no_solicit_of_employees` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `non_disparagement` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `termination_for_convenience` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `right_of_first_refusal_offer_or_negotiation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `change_of_control` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `anti_assignment` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `revenue_or_profit_sharing` | 5 (low) | 4 | 0 | 1 | 100.0 (100.0 to 100.0) | 80.0 (40.0 to 100.0) | 88.9 (57.1 to 100.0) |
| `price_restrictions` | 0 (low) | 0 | 1 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `minimum_commitment` | 2 (low) | 2 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `volume_restriction` | 1 (low) | 0 | 2 | 1 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `ip_ownership_assignment` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `joint_ip_ownership` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `license_grant` | 2 (low) | 2 | 1 | 0 | 66.7 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `non_transferable_license` | 1 (low) | 1 | 1 | 0 | 50.0 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `affiliate_license_licensor` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `affiliate_license_licensee` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `unlimited_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `irrevocable_or_perpetual_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `source_code_escrow` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `post_termination_services` | 0 (low) | 0 | 5 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `audit_rights` | 2 (low) | 2 | 1 | 0 | 66.7 (0.0 to 100.0) | 100.0 (100.0 to 100.0) | 80.0 (0.0 to 100.0) |
| `uncapped_liability` | 0 (low) | 0 | 3 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |
| `cap_on_liability` | 3 (low) | 3 | 1 | 0 | 75.0 (25.0 to 100.0) | 100.0 (100.0 to 100.0) | 85.7 (40.0 to 100.0) |
| `liquidated_damages` | 1 (low) | 1 | 0 | 0 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| `warranty_duration` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `insurance` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `covenant_not_to_sue` | 2 (low) | 1 | 0 | 1 | 100.0 (100.0 to 100.0) | 50.0 (0.0 to 100.0) | 66.7 (0.0 to 100.0) |
| `third_party_beneficiary` | 0 (low) | 0 | 2 | 0 | 0.0 (0.0 to 0.0) | - | 0.0 (0.0 to 0.0) |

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
| grounding | quote_not_found | error | 1 | 1 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 4 | 80.0 |
| repaired | 1 | 20.0 |
| needs_review | 0 | 0.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 100.0%**. 5 of 5 contracts passed automated checks (valid or repaired).

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 70.2 / 88.1 / 78.1 | 70.2 / 88.1 / 78.1 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | 68.0 / 86.8 / 67.6 | 68.0 / 86.8 / 67.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | 80.0 / 80.0 / 80.0 | 80.0 / 80.0 / 80.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 84.6 / 84.6 / 84.6 | 84.6 / 84.6 / 84.6 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 100.0 / 100.0 / 100.0 | 100.0 / 100.0 / 100.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 66.7 / 100.0 / 80.0 | 66.7 / 100.0 / 80.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | 75.0 / 75.0 / 75.0 | 75.0 / 75.0 / 75.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 57.4 / 87.1 / 69.2 | 57.4 / 87.1 / 69.2 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Micro, only the contracts with a repair | 57.9 / 84.6 / 68.8 | 57.9 / 84.6 / 68.8 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| valid or repaired | 5 | 70.2 (60.5 to 78.8) | 88.1 (81.7 to 94.9) | 78.1 (70.5 to 85.9) |

Passed automated checks: 5. Of those, 5 differed from CUAD on at least one scored answer.

### What the repairs took

- 1 repairs answered, 1 by a call in this run and 0 from the cache.
- 20,677 tokens in, 18,944 of them cached by the provider, and 1,441 out.
- $0.0137 at list price, $2.74 per 1,000 contracts of the run.
- 10.0 seconds for each call.
