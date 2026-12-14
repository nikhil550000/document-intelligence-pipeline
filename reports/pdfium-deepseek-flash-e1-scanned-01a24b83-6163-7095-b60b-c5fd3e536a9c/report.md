# pdfium-deepseek-flash on e1-scanned

- Run `01a24b83-6163-7095-b60b-c5fd3e536a9c` of configuration `pdfium-deepseek-flash` on the `e1-scanned` list, at commit `04bc15bd901332a7b089431a4c9c16fe9651a9bf`.
- Model `accounts/fireworks/models/deepseek-v4p1-flash-1017`, prompt version 1, parser `pdfium`.
- Started 2026-12-06 13:20 UTC, ceiling $0.30.
- Contracts answered: **0 of 50** (50 failed). A contract without a record counts as null on every field, so what CUAD has in it is missed.
- Cost at list price: $0.0000, $0.00 per 1,000 contracts. Spent in this run: $0.0000; the rest came from the cache.
- Seconds per contract: mean 0.0, median 0.0, 95th percentile 0.0.

Scores are percentages, each with its 95% interval.

## Overall

|  | Precision | Recall | F1 |
|---|---|---|---|
| Micro (counts of all fields added) | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| Macro (mean of the 41 fields) | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

## By field type

| Field type | Support | Precision | Recall | F1 |
|---|---|---|---|---|
| text | 50 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| entity_list | 164 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| date | 101 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| duration | 23 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| jurisdiction | 45 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| clause | 338 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |

## By field

Support is the number of CUAD answers: contracts, or party names. Under 10 it is marked low, and the score is not to be read alone.

| Field | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| `document_name` | 50 | 0 | 0 | 50 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `parties` | 164 | 0 | 0 | 164 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `agreement_date` | 41 | 0 | 0 | 41 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `effective_date` | 31 | 0 | 0 | 31 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `expiration_date` | 29 | 0 | 0 | 29 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `renewal_term` | 15 | 0 | 0 | 15 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `notice_to_terminate_renewal` | 8 (low) | 0 | 0 | 8 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `governing_law` | 45 | 0 | 0 | 45 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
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
| `anti_assignment` | 32 | 0 | 0 | 32 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `revenue_or_profit_sharing` | 20 | 0 | 0 | 20 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `price_restrictions` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `minimum_commitment` | 17 | 0 | 0 | 17 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `volume_restriction` | 8 (low) | 0 | 0 | 8 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `ip_ownership_assignment` | 8 (low) | 0 | 0 | 8 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `joint_ip_ownership` | 3 (low) | 0 | 0 | 3 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `license_grant` | 21 | 0 | 0 | 21 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `non_transferable_license` | 12 | 0 | 0 | 12 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensor` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `affiliate_license_licensee` | 2 (low) | 0 | 0 | 2 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `unlimited_license` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `irrevocable_or_perpetual_license` | 7 (low) | 0 | 0 | 7 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `source_code_escrow` | 1 (low) | 0 | 0 | 1 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `post_termination_services` | 16 | 0 | 0 | 16 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `audit_rights` | 25 | 0 | 0 | 25 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `uncapped_liability` | 6 (low) | 0 | 0 | 6 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `cap_on_liability` | 28 | 0 | 0 | 28 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `liquidated_damages` | 11 | 0 | 0 | 11 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
| `warranty_duration` | 7 (low) | 0 | 0 | 7 | - | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) |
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

| Contract | Status | Why |
|---|---|---|
| AFSALABANCORPINC_08_01_1996-EX-1.1-AGENCY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| AIRSPANNETWORKSINC_04_11_2000-EX-10.5-Distributor Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| AMERICASSHOPPINGMALLINC_12_10_1999-EX-10.2-SITE DEVELOPMENT AND HOSTING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| BERKELEYLIGHTS,INC_06_26_2020-EX-10.12-COLLABORATION AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| BIOFRONTERAAG_04_29_2019-EX-4.17-SUPPLY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| BIOPURECORP_06_30_1999-EX-10.13-AGENCY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| BLUEHILLSBANCORP,INC_05_20_2014-EX-1.1-AGENCY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| CENTRACKINTERNATIONALINC_10_29_1999-EX-10.3-WEB SITE HOSTING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| CHEETAHMOBILEINC_04_22_2014-EX-10.43-Cooperation Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| DRIVENDELIVERIES,INC_05_22_2020-EX-10.4-CONSULTING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| ELANDIAINTERNATIONALINC_04_25_2007-EX-10.21-Outsourcing Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| ELECTRAMECCANICA VEHICLES CORP. - Manufacturing Agreement .PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| EdietsComInc_20001030_10QSB_EX-10.4_2606646_EX-10.4_Co-Branding Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| EmbarkComInc_19991008_S-1A_EX-10.10_6487661_EX-10.10_Co-Branding Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| FLOTEKINDUSTRIESINCCN_05_09_2019-EX-10.1-SUPPLY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| GOCALLINC_03_30_2000-EX-10.7-Promotion Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| GOOSEHEADINSURANCE,INC_04_02_2018-EX-10.6-Franchise Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| GluMobileInc_20070319_S-1A_EX-10.09_436630_EX-10.09_Content License Agreement4.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| HEMISPHERX - Sales, Marketing, Distribution, and Supply Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| HERTZGLOBALHOLDINGS,INC_07_07_2016-EX-10.4-INTELLECTUAL PROPERTY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| HOSPITALITYINVESTORSTRUST,INC_04_07_2014-EX-10.26-FRANCHISE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| HUBEIMINKANGPHARMACEUTICALLTD_09_19_2006-EX-10.1-OUTSOURCING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| ICORECONNECTINC_10_13_2010-EX-7.1-Strategic Alliance Agreement.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| INTERSECTENT,INC_05_11_2020-EX-10.1-SUPPLY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| IOVANCEBIOTHERAPEUTICS,INC_08_03_2017-EX-10.1-STRATEGIC ALLIANCE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| ImpresseCorp_20000322_S-1A_EX-10.11_5199234_EX-10.11_Co-Branding Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| KIROMICBIOPHARMA,INC_05_11_2020-EX-10.23-CONSULTING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| KUBIENT,INC_07_02_2020-EX-10.14-MASTER SERVICES AGREEMENT_Part2.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| LEGACYTECHNOLOGYHOLDINGS,INC_12_09_2005-EX-10.2-DISTRIBUTOR AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| LOOKSMARTLTD_07_20_2012-EX-99.(D)(I)-SPONSORSHIP AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| MARSHALLHOLDINGSINTERNATIONAL,INC_04_14_2004-EX-10.15-ENDORSEMENT AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| MOVADOGROUPINC_04_30_2003-EX-10.28-ENDORSEMENT AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| NeuroboPharmaceuticalsInc_20190903_S-4_EX-10.36_11802165_EX-10.36_Manufacturing Agreement_ Supply Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| OLDAPIWIND-DOWNLTD_01_08_2016-EX-1.3-AGENCY AGREEMENT1.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| OMINTO,INC_03_29_2004-EX-10-RESELLER AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| PACIFICSYSTEMSCONTROLTECHNOLOGYINC_08_24_2000-EX-10.53-SPONSORSHIP AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| PREMIERBIOMEDICALINC_05_14_2020-EX-10.2-INTELLECTUAL PROPERTY AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| PelicanDeliversInc_20200211_S-1_EX-10.3_11975895_EX-10.3_Development Agreement1.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| ReedsInc_20191113_10-Q_EX-10.4_11888303_EX-10.4_Development Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| SPIENERGYCO,LTD_03_09_2011-EX-99.5-OPERATIONS AND MAINTENANCE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| SUNTRONCORP_05_17_2006-EX-10.22-MAINTENANCE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| SYKESHEALTHPLANSERVICESINC_04_24_1998-EX-10.14-OUTSOURCING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| SmartRxSystemsInc_20180914_1-A_EX1A-6 MAT CTRCT_11351705_EX1A-6 MAT CTRCT_Distributor Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| TELEGLOBEINTERNATIONALHOLDINGSLTD_03_29_2004-EX-10.10-CONSTRUCTION AND MAINTENANCE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| TELKOMSALTD_01_30_2003-EX-10-LICENCE AND MAINTENANCE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| TheglobeComInc_19990503_S-1A_EX-10.20_5416126_EX-10.20_Co-Branding Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| UNITEDNATIONALBANCORP_03_03_1999-EX-99-Outsourcing Agreement with the BISYS Group, Inc..PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| VEONEER,INC_02_21_2020-EX-10.11-JOINT VENTURE AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| VerizonAbsLlc_20200123_8-K_EX-10.4_11952335_EX-10.4_Service Agreement.pdf | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |
| Zounds Hearing, Inc. - MANUFACTURING DESIGN MARKETING AGREEMENT.PDF | failed | no text to send: pdfium read no letter in the PDF, which needs a parser with OCR |

## Validation

### Problems in the first answers

The checks found nothing.

### How the contracts ended

| Status | Contracts | Share |
|---|---|---|
| valid | 0 | 0.0 |
| repaired | 0 | 0.0 |
| needs_review | 0 | 0.0 |
| failed | 50 | 100.0 |

**Straight-through rate: 0.0%**. 0 of 50 contracts passed automated checks (valid or repaired).

### First answers against final ones

A contract with no repair counts the same on both sides. A change is in points, final minus first, with its 95% interval over the same drawn contracts for both. Left out: the 41 of 41 fields that score the same on both sides.

|  | First P / R / F1 | Final P / R / F1 | Change of precision | Change of recall | Change of F1 |
|---|---|---|---|---|---|
| Micro | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| Macro | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| text | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| entity_list | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| date | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| duration | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| jurisdiction | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |
| clause | - / 0.0 / 0.0 | - / 0.0 / 0.0 | - | +0.0 (+0.0 to +0.0) | +0.0 (+0.0 to +0.0) |

### Records that need review against the others

| Records | Contracts | Precision | Recall | F1 |
|---|---|---|---|---|

Passed automated checks: 0. Of those, 0 differed from CUAD on at least one scored answer.

### What the repairs took

No repair was answered.
