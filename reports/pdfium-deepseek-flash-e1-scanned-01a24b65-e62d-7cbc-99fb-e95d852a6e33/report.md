# pdfium-deepseek-flash on e1-scanned

- Run `01a24b65-e62d-7cbc-99fb-e95d852a6e33` of configuration `pdfium-deepseek-flash` on the `e1-scanned` list, at commit `957912c4b3207f139722b29ee12fc031e43cd40a`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-06 12:48 UTC, ceiling $0.30.
- Contracts answered: **50 of 50** (1 needs_review, 33 repaired, 16 valid). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.1170, $2.34 per 1,000 contracts. Spent in this run: $0.0616; the rest came from the cache.
- Seconds per contract: mean 3.7, median 2.8, 95th percentile 10.0.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | 14.3 (14.3 to 14.3) | 0.3 (0.0 to 0.9) | 0.5 (0.0 to 1.6) |
| Macro (mean of the 41 fields) | 15.4 (15.4 to 15.4) | 0.2 (0.0 to 0.6) | 0.3 (0.0 to 1.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| entity_list | 164 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| date | 101 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| duration | 23 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| jurisdiction | 45 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| clause | 338 | 25.0 (25.0 to 25.0) | 0.6 (0.0 to 1.9) | 1.2 (0.0 to 3.5) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 0 | 1 | 50 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `parties` | 164 | 0 | 2 | 164 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `agreement_date` | 41 | 0 | 0 | 41 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `effective_date` | 31 | 0 | 0 | 31 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `expiration_date` | 29 | 0 | 0 | 29 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `renewal_term` | 15 | 0 | 1 | 15 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `notice_to_terminate_renewal` | 8 (low) | 0 | 1 | 8 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `governing_law` | 45 | 0 | 1 | 45 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `most_favored_nation` | 3 (low) | 0 | 0 | 3 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `competitive_restriction_exception` | 7 (low) | 0 | 0 | 7 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_compete` | 12 | 0 | 0 | 12 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `exclusivity` | 19 | 0 | 0 | 19 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `no_solicit_of_customers` | 4 (low) | 0 | 0 | 4 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `no_solicit_of_employees` | 5 (low) | 0 | 0 | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_disparagement` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `termination_for_convenience` | 11 | 0 | 0 | 11 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `right_of_first_refusal_offer_or_negotiation` | 5 (low) | 0 | 0 | 5 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `change_of_control` | 10 | 0 | 0 | 10 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `anti_assignment` | 32 | 1 | 0 | 31 | 100.0 (100.0 to 100.0) | 3.1 (0.0 to 9.7) | 6.1 (0.0 to 17.6) |
| `revenue_or_profit_sharing` | 20 | 0 | 0 | 20 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `price_restrictions` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `minimum_commitment` | 17 | 0 | 0 | 17 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `volume_restriction` | 8 (low) | 0 | 0 | 8 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `ip_ownership_assignment` | 8 (low) | 0 | 1 | 8 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `joint_ip_ownership` | 3 (low) | 0 | 0 | 3 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `license_grant` | 21 | 0 | 1 | 21 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_transferable_license` | 12 | 0 | 1 | 12 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensor` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensee` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 0 | 0 | 7 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `source_code_escrow` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `post_termination_services` | 16 | 0 | 1 | 16 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `audit_rights` | 25 | 1 | 0 | 24 | 100.0 (100.0 to 100.0) | 4.0 (0.0 to 12.5) | 7.7 (0.0 to 22.2) |
| `uncapped_liability` | 6 (low) | 0 | 0 | 6 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `cap_on_liability` | 28 | 0 | 1 | 28 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `liquidated_damages` | 11 | 0 | 0 | 11 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `warranty_duration` | 7 (low) | 0 | 1 | 7 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `insurance` | 15 | 0 | 0 | 15 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `covenant_not_to_sue` | 12 | 0 | 0 | 12 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `third_party_beneficiary` | 4 (low) | 0 | 0 | 4 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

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
| grounding | quote_not_found | error | 460 | 34 |
| consistency | fewer_than_two_parties | warning | 16 | 16 |

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 16 | 32.0 |
| repaired | 33 | 66.0 |
| needs_review | 1 | 2.0 |
| failed | 0 | 0.0 |

**Straight-through rate: 98.0%**. 49 of 50 contracts ended valid or repaired, and need no reviewer.

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 28 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | 21.8 / 11.9 / 15.4 | 14.3 / 0.3 / 0.5 | -7.5 (-13.2 to -1.5) | -11.7 (-15.5 to -8.0) | -14.9 (-19.2 to -10.4) |
| Macro | 21.0 / 10.8 / 8.9 | 15.4 / 0.2 / 0.3 | -5.6 (-11.1 to +0.0) | -10.6 (-14.5 to -7.3) | -8.6 (-11.1 to -6.2) |
| text | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 0.0 | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | 11.1 / 21.7 / 14.7 | 0.0 / 0.0 / 0.0 | -11.1 (-19.2 to -2.8) | -21.7 (-38.5 to -7.1) | -14.7 (-25.0 to -3.8) |
| jurisdiction | 15.6 / 11.1 / 13.0 | 0.0 / 0.0 / 0.0 | -15.6 (-29.2 to -3.7) | -11.1 (-20.9 to -4.0) | -13.0 (-24.3 to -4.8) |
| clause | 38.0 / 22.5 / 28.3 | 25.0 / 0.6 / 1.2 | -13.0 (-21.6 to -3.3) | -21.9 (-28.7 to -14.9) | -27.1 (-33.8 to -19.5) |
| `effective_date` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `expiration_date` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `renewal_term` | 21.7 / 33.3 / 26.3 | 0.0 / 0.0 / 0.0 | -21.7 (-36.8 to -5.6) | -33.3 (-58.8 to -10.5) | -26.3 (-44.4 to -7.1) |
| `governing_law` | 15.6 / 11.1 / 13.0 | 0.0 / 0.0 / 0.0 | -15.6 (-29.2 to -3.7) | -11.1 (-20.9 to -4.0) | -13.0 (-24.3 to -4.8) |
| `termination_for_convenience` | 0.0 / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| `anti_assignment` | 65.6 / 65.6 / 65.6 | 100.0 / 3.1 / 6.1 | +34.4 (+17.9 to +50.0) | -62.5 (-78.8 to -45.0) | -59.6 (-74.6 to -41.4) |
| `ip_ownership_assignment` | 18.8 / 37.5 / 25.0 | 0.0 / 0.0 / 0.0 | -18.8 (-38.5 to +0.0) | -37.5 (-72.7 to +0.0) | -25.0 (-45.5 to +0.0) |
| `license_grant` | 43.3 / 61.9 / 51.0 | 0.0 / 0.0 / 0.0 | -43.3 (-61.3 to -25.0) | -61.9 (-81.8 to -40.0) | -51.0 (-66.7 to -31.8) |
| `non_transferable_license` | 23.3 / 58.3 / 33.3 | 0.0 / 0.0 / 0.0 | -23.3 (-39.1 to -9.1) | -58.3 (-86.7 to -28.6) | -33.3 (-51.1 to -14.6) |
| `post_termination_services` | 45.0 / 56.2 / 50.0 | 0.0 / 0.0 / 0.0 | -45.0 (-65.0 to -21.7) | -56.2 (-81.0 to -30.0) | -50.0 (-68.0 to -27.6) |
| `audit_rights` | 45.0 / 36.0 / 40.0 | 100.0 / 4.0 / 7.7 | +55.0 (+33.3 to +75.0) | -32.0 (-50.0 to -14.3) | -32.3 (-50.9 to -11.6) |
| `cap_on_liability` | 45.8 / 39.3 / 42.3 | 0.0 / 0.0 / 0.0 | -45.8 (-64.7 to -25.0) | -39.3 (-57.6 to -20.8) | -42.3 (-59.0 to -24.0) |
| `warranty_duration` | 11.5 / 42.9 / 18.2 | 0.0 / 0.0 / 0.0 | -11.5 (-25.9 to +0.0) | -42.9 (-83.3 to +0.0) | -18.2 (-36.4 to +0.0) |
| Micro, only the contracts with a repair | 21.8 / 17.7 / 19.5 | 14.3 / 0.4 / 0.8 | -7.5 (-13.4 to -1.8) | -17.2 (-21.7 to -12.8) | -18.7 (-23.8 to -13.6) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|
| needs review | 1 | 14.3 (14.3 to 14.3) | 13.3 (13.3 to 13.3) | 13.8 (13.8 to 13.8) |
| valid or repaired | 49 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

Records that need review: 1. That is too few to tell whether they are worse than the others.

### What the repairs took

- 34 repairs answered, 18 by a call in this run and 16 from the cache.
- 291,625 tokens in, 210,680 of them cached by the provider, and 21,852 out.
- $0.0518 at list price, $1.04 per 1,000 contracts of the run.
- 3.2 seconds for each call.
