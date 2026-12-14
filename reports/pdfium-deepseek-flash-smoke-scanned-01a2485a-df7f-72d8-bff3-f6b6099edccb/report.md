# pdfium-deepseek-flash on smoke-scanned

- Run `01a2485a-df7f-72d8-bff3-f6b6099edccb` of configuration `pdfium-deepseek-flash` on the `smoke-scanned` list, at commit `5e9848cfc3c72cd433f214347a6b07cebd7d5ca6`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-05 22:37 UTC, ceiling $0.30.
- Contracts answered: **5 of 5** (4 repaired, 1 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.0123, $2.47 per 1,000 contracts. Spent in this run: $0.0123; the rest came from the cache.
- Seconds per contract: mean 6.7, median 7.5, 95th percentile 7.9.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| Macro (mean of the 41 fields) | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| entity_list | 13 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| date | 12 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| duration | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| jurisdiction | 4 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| clause | 31 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 5 (low) | 0 | 0 | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `parties` | 13 | 0 | 0 | 13 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `agreement_date` | 4 (low) | 0 | 0 | 4 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `effective_date` | 5 (low) | 0 | 0 | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `expiration_date` | 3 (low) | 0 | 0 | 3 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `renewal_term` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `notice_to_terminate_renewal` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `governing_law` | 4 (low) | 0 | 0 | 4 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `most_favored_nation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `competitive_restriction_exception` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_compete` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `exclusivity` | 3 (low) | 0 | 0 | 3 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `no_solicit_of_customers` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `no_solicit_of_employees` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_disparagement` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `termination_for_convenience` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `right_of_first_refusal_offer_or_negotiation` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `change_of_control` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `anti_assignment` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `revenue_or_profit_sharing` | 5 (low) | 0 | 0 | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `price_restrictions` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `minimum_commitment` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `volume_restriction` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `ip_ownership_assignment` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `joint_ip_ownership` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `license_grant` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_transferable_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensor` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `affiliate_license_licensee` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `unlimited_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `irrevocable_or_perpetual_license` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `source_code_escrow` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `post_termination_services` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `audit_rights` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `uncapped_liability` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `cap_on_liability` | 3 (low) | 0 | 0 | 3 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `liquidated_damages` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `warranty_duration` | 0 (low) | 0 | 0 | 0 | - | - | - |
| `insurance` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `covenant_not_to_sue` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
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
| grounding | quote_not_found | error | 45 | 4 |
| consistency | fewer_than_two_parties | warning | 1 | 1 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 1 | 20.0 |
| repaired | 4 | 80.0 |
| needs_review | 0 | 0.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 100.0%**. 5 of 5 contracts passed automated checks (valid or repaired).

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 26 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 20.6 / 10.4 / 13.9 | - / 0.0 / 0.0 | - | -10.4 (-22.4 to +0.0) | -13.9 (-24.8 to +0.0) |
| Macro | 28.9 / 17.3 / 12.5 | - / 0.0 / 0.0 | - | -17.3 (-27.3 to +0.0) | -12.5 (-19.4 to +0.0) |
| text | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 50.0 / 50.0 / 50.0 | - / 0.0 / 0.0 | - | -50.0 (-100.0 to +0.0) | -50.0 (-66.7 to +0.0) |
| jurisdiction | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | 40.0 / 19.4 / 26.1 | - / 0.0 / 0.0 | - | -19.4 (-36.8 to +0.0) | -26.1 (-41.4 to +0.0) |
| `document_name` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `parties` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `effective_date` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `expiration_date` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `renewal_term` | 100.0 / 50.0 / 66.7 | - / 0.0 / 0.0 | - | -50.0 (-100.0 to +0.0) | -66.7 (-100.0 to +0.0) |
| `notice_to_terminate_renewal` | 0.0 / - / 0.0 | - / - / - | - | - | - |
| `governing_law` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `anti_assignment` | 33.3 / 100.0 / 50.0 | - / 0.0 / 0.0 | - | -100.0 (-100.0 to -100.0) | -50.0 (-100.0 to -33.3) |
| `ip_ownership_assignment` | 0.0 / - / 0.0 | - / - / - | - | - | - |
| `license_grant` | 66.7 / 100.0 / 80.0 | - / 0.0 / 0.0 | - | -100.0 (-100.0 to -100.0) | -80.0 (-100.0 to -40.0) |
| `non_transferable_license` | 33.3 / 100.0 / 50.0 | - / 0.0 / 0.0 | - | -100.0 (-100.0 to -100.0) | -50.0 (-100.0 to -33.3) |
| `post_termination_services` | 0.0 / - / 0.0 | - / - / - | - | - | - |
| `audit_rights` | 100.0 / 50.0 / 66.7 | - / 0.0 / 0.0 | - | -50.0 (-100.0 to +0.0) | -66.7 (-100.0 to +0.0) |
| `cap_on_liability` | 100.0 / 33.3 / 50.0 | - / 0.0 / 0.0 | - | -33.3 (-100.0 to +0.0) | -50.0 (-100.0 to +0.0) |
| `warranty_duration` | 0.0 / - / 0.0 | - / - / - | - | - | - |
| Micro, only the contracts with a repair | 20.6 / 13.5 / 16.3 | - / 0.0 / 0.0 | - | -13.5 (-26.3 to +0.0) | -16.3 (-28.3 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| valid or repaired | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

Passed automated checks: 5. Of those, 5 differed from CUAD on at least one scored answer.

### What the repairs took

- 4 repairs answered, 4 by a call in this run and 0 from the cache.
- 33,738 tokens in, 25,536 of them cached by the provider, and 2,509 out.
- $0.0056 at list price, $1.13 per 1,000 contracts of the run.
- 2.6 seconds for each call.
