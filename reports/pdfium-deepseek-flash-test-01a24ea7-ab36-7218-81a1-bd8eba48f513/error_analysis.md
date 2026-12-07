# Why the five weakest fields are weak

The five fields with the lowest F1 on `test`, among those with at least 10 contracts to score, read case by case. All five are clauses: the model answers whether the contract has one, with quotes, and CUAD answers Yes or No with its passages.

| Field | F1 | Precision | Recall | Right | False positives | False negatives |
|---|---|---|---|---|---|---|
| `price_restrictions` | 17.0 | 9.6 | 75.0 | 9 | 85 | 3 |
| `volume_restriction` | 29.5 | 45.2 | 21.9 | 14 | 17 | 50 |
| `competitive_restriction_exception` | 54.9 | 39.7 | 88.9 | 56 | 85 | 7 |
| `third_party_beneficiary` | 58.3 | 47.7 | 75.0 | 21 | 23 | 7 |
| `non_disparagement` | 60.0 | 58.3 | 61.8 | 21 | 15 | 13 |

## How the cases were read

For each field, at most 10 false positives (the model says the clause is there, CUAD says it is not) and at most 10 false negatives (the other way round) were drawn at random, with the seed `2026-<field>`: 87 cases in all. Each was read against the model's quotes and CUAD's passages, and against the field's definition in the prompt, which is CUAD's own wording. Where the definition alone did not decide a case, CUAD's practice on the other contracts did: a kind of clause CUAD marks in several contracts counts as the field.

Each case was given one cause:

- **model missed**: the clause is there, by CUAD's reading, and the model said it was not;
- **model over-read**: the model's quote is not a clause of this kind;
- **answer's form**: the answer is right but written another way;
- **scoring rule**: the answer is right but the scoring counts it wrong;
- **suspected label error**: CUAD's answer looks wrong. Either CUAD left out a clause the contract has (most false positives here), or marked one that is not of this kind (a few false negatives). These are counted apart and change no score.

## The causes

| Field | Cases | Model missed | Model over-read | Answer's form | Scoring rule | Suspected label error |
|---|---|---|---|---|---|---|
| `price_restrictions` | 13 | 3 | 4 | 0 | 0 | 6 |
| `volume_restriction` | 20 | 10 | 2 | 0 | 0 | 8 |
| `competitive_restriction_exception` | 17 | 5 | 4 | 0 | 0 | 8 |
| `third_party_beneficiary` | 17 | 5 | 1 | 0 | 0 | 11 |
| `non_disparagement` | 20 | 8 | 1 | 0 | 0 | 11 |
| All | 87 | 31 | 12 | 0 | 0 | 44 |

Of the 50 false positives, 38 are suspected label errors. Of the 37 false negatives, 31 are the model missing a clause and 6 are suspected label errors.

## What they show

1. **Most false positives are clauses CUAD did not mark.** "TrueLink agrees that the costs for any Hosting Services will not increase for a period of one year" is a price restriction; CUAD says the contract has none. The same holds for 6 of 10 sampled `price_restrictions` false positives, 8 of 10 for `volume_restriction`, and 9 of 10 for `third_party_beneficiary` and `non_disparagement`. On these fields the measured precision is lower than the model's: CUAD's labels are sparse, so a model that finds every such clause is counted wrong where CUAD stopped.
2. **CUAD's annotators read some fields more broadly than their own question, and the model reads the question.** `volume_restriction` asks about "a fee increase or consent requirement ... if one party's use ... exceeds certain threshold"; CUAD also marks any cap ("up to three (3) social media posts", "MAXIMUM DAILY QUANTITY (Dth/Day): 101,300"). `non_disparagement` asks about a duty "not to disparage"; CUAD also marks duties not to harm a party's reputation or goodwill and rights to end the contract over harmful behaviour. All 10 sampled `volume_restriction` misses and 8 of 10 `non_disparagement` misses are of this kind. The prompt gives only the question, so the model cannot know the broader reading.
3. **CUAD is not consistent with itself.** The same sentence, "Except as expressly provided in Section 8, this Agreement does not create any intended third party beneficiary rights", is marked Yes in BLUEFLY's hosting agreement and No in Quantum Group's. NETGEAR's distributor agreement and its amendment carry the same carve-out from exclusivity; only the first is marked as having exclusivity at all.
4. **The model is not consistent either.** In BLUEFLY and in IGENE it quotes the very sentence that makes a third party a beneficiary, then answers that the clause is absent: a sentence worded as a denial with an exception ("no person ... shall be a third-party beneficiary, except ...") is read as a denial.
5. **Real over-reading is a small share, 12 of 87.** It is of two kinds: a price or volume term that is not a restriction (a discount off list prices, a volume price schedule), and a carve-out from something that is not a competitive restriction (a no-challenge clause, a licence's scope, or a "nothing restricts either party" statement in a contract with no non-compete or exclusivity to except from).
6. **No case comes from an answer's form or from a scoring rule.** These are yes-or-no fields, so there is no form to differ.

What would help, from these cases: definitions in the prompt that say what CUAD's annotators counted, with an example each (for the misses), and a second reading of a clause worded as a denial with an exception (for the BLUEFLY kind). Neither would fix the false positives that are CUAD's missing labels; only a corrected label set would, and none is used here.

## Every case

FP is a false positive, FN a false negative. The quote is the model's for a false positive and CUAD's for a false negative, cut short.

### `price_restrictions`

| Case | Contract | Cause | Why |
|---|---|---|---|
| FP1 | ACCURAYINC_09_01_2010-EX-10.31-DISTRIBUTOR AGREEMENT.PDF | model over-read | "price lists will be subject to change ... in Accuray's sole discretion": a freedom to change prices, not a restriction. |
| FP2 | BELLICUMPHARMACEUTICALS,INC_05_07_2019-EX-10.1-Supply Agreement.PDF | suspected label error | "the adjusted Purchase Price ... shall in no event exceed Miltenyi's then-current list prices": a cap on raising the price. |
| FP3 | BLUEFLYINC_03_27_2002-EX-10.27-e-business Hosting Agreement.PDF | suspected label error | "IBM may change the prices ... after twelve (12) months ... upon at least ninety (90) days prior written notice": no change for a year. |
| FP4 | BNCMORTGAGEINC_05_17_1999-EX-10.4-LICENSING AND WEB SITE HOSTING AGREEMENT.PDF | suspected label error | "costs for any Hosting Services will not increase for a period of one year". |
| FP5 | CHANGEPOINTCORP_03_08_2000-EX-10.6-LICENSE AND HOSTING AGREEMENT.PDF | suspected label error | "not to increase its Maintenance Fees annually by more than six percent (6%)". |
| FP6 | GluMobileInc_20070319_S-1A_EX-10.09_436630_EX-10.09_Content License Agreement1.pdf | model over-read | "Licensee will be responsible for determining the prices": who sets prices, not a limit on them. |
| FP7 | InmodeLtd_20190729_F-1A_EX-10.9_11743243_EX-10.9_Manufacturing Agreement.pdf | suspected label error | "price change which has cost impact greater than US $200 ... will require prior written authorization". |
| FP8 | LeadersonlineInc_20000427_S-1A_EX-10.8_4991089_EX-10.8_Co-Branding Agreement.pdf | model over-read | "a ***% discount off of VerticalNet's then current prices": a discount, not a limit on raising or lowering prices. |
| FP9 | USASYNTHETICFUELCORP_10_21_2010-EX-10.10-STRATEGIC ALLIANCE AGREEMENT.PDF | model over-read | "the commission will never be less than $0.05 per MMBTU": a floor on a commission, not on a price charged. |
| FP10 | VISIUMTECHNOLOGIES,INC_10_20_2004-EX-10.20-DISTRIBUTOR AGREEMENT.PDF | suspected label error | "The Unit prices and monthly License Fees ... can't be increased". |
| FN1 | ENTERPRISEPRODUCTSPARTNERSLP_07_08_1998-EX-10.3-TRANSPORTATION CONTRACT.PDF | model missed | "subject to a maximum charge of $100.00 per trailer in any consecutive twenty-four (24) hour period". |
| FN2 | GpaqAcquisitionHoldingsInc_20200123_S-4A_EX-10.6_11951677_EX-10.6_License Agreement.pdf | model missed | "shall be charged to PFHOF at cost without markup"; the guarantee "shall increase by three percent (3%)". |
| FN3 | TICKETSCOMINC_06_22_1999-EX-10.22-SPONSORSHIP AGREEMENT.PDF | model missed | renewal "with Sponsor Fees that do not exceed a [***] percent increase". |

### `volume_restriction`

| Case | Contract | Cause | Why |
|---|---|---|---|
| FP1 | Cerus Corporation - FIRST AMEND TO SUPPLY AND MANUFACTURING AGREEMENT.PDF | suspected label error | "In no event shall any Purchase Order ... require delivery of more than [*] units": a cap, which CUAD marks elsewhere. |
| FP2 | Columbia Laboratories, (Bermuda) Ltd. - AMEND NO. 2 TO MANUFACTURING AND SUPPLY AGREEMENT.PDF | suspected label error | a different volume "means that a different purchase price should have applied": the fee changes with the volume. |
| FP3 | FOUNDATIONMEDICINE,INC_02_02_2015-EX-10.2-Collaboration Agreement.PDF | suspected label error | "any Reserved Capacity amount in excess of [***] ... will require FMI approval": consent above a threshold, the definition word for word. |
| FP4 | NETGROCERINC_07_31_1998-EX-10.15-SPONSORSHIP AGREEMENT.PDF | suspected label error | pays "for each Click-through ... in excess of [*]": a fee above a threshold. |
| FP5 | SENMIAOTECHNOLOGYLTD_02_19_2019-EX-10.5-Collaboration Agreement.PDF | suspected label error | "For each payment of RMB 100,000, Party B can list up to 100 vehicles". |
| FP6 | ScansourceInc_20190822_10-K_EX-10.38_11793958_EX-10.38_Distributor Agreement2.pdf | suspected label error | "shall not use the Software in excess of ... that number of ... concurrent users ... for which Customer has paid". |
| FP7 | TRICITYBANKSHARESCORP_05_15_1998-EX-10-OUTSOURCING AGREEMENT.PDF | suspected label error | "Increases in actual volumes shall result in additional charges". |
| FP8 | VAPOTHERM, INC. - Manufacturing and Supply Agreement.PDF | suspected label error | "Only with Medica's written consent may Vapotherm order ... exceeding [* * *]% of the ... Final Forecast Quantity". |
| FP9 | VISIUMTECHNOLOGIES,INC_10_20_2004-EX-10.20-DISTRIBUTOR AGREEMENT.PDF | model over-read | "lower quantities at higher Unit prices": a price schedule by volume, not a limit on use. |
| FP10 | ZogenixInc_20190509_10-Q_EX-10.2_11663313_EX-10.2_Distributor Agreement.pdf | model over-read | "the effective Transfer Price ... [shall not] exceed [***] of ... Net Sales": a cap on price, not on volume. |
| FN1 | ADAMSGOLFINC_03_21_2005-EX-10.17-ENDORSEMENT AGREEMENT.PDF | model missed | "available on not more than [*****] days for television and radio commercials". |
| FN2 | FreezeTagInc_20180411_8-K_EX-10.1_11139603_EX-10.1_Sponsorship Agreement.pdf | model missed | "will also share/retweet up to three (3) social media posts". |
| FN3 | KENTUCKYUTILITIESCO_03_25_2003-EX-10.65-TRANSPORTATION AGREEMENT.PDF | model missed | "the maximum daily quantity of gas ... which shall be 51,000 dekatherms". |
| FN4 | NETGEAR,INC_04_21_2003-EX-10.16-DISTRIBUTOR AGREEMENT.pdf | model missed | "The total value of the returned Products shall not exceed [*] of the Net Shipments". |
| FN5 | PlayboyEnterprisesInc_20090220_10-QA_EX-10.2_4091580_EX-10.2_Content License Agreement_ Marketing Agreement_ Sales-Purchase Agreement1.pdf | model missed | "up to two (2) inserts per month in each of the Catalogs". |
| FN6 | SEASPINEHOLDINGSCORP_10_10_2018-EX-10.1-SUPPLY AGREEMENT.PDF | model missed | no Run Fees "for reasonable quantities, not to exceed *** units"; "a maximum of one hundred (100)" products a run. |
| FN7 | SoupmanInc_20150814_8-K_EX-10.1_9230148_EX-10.1_Franchise Agreement1.pdf | model missed | training for "you or one of your principals and up to five (5) additional persons". |
| FN8 | TcPipelinesLp_20160226_10-K_EX-99.12_9454048_EX-99.12_Transportation Agreement.pdf | model missed | "MAXIMUM DAILY QUANTITY (Dth/Day): 101,300". |
| FN9 | TodosMedicalLtd_20190328_20-F_EX-4.10_11587157_EX-4.10_Marketing Agreement_ Reseller Agreement.pdf | model missed | shipping within 90 days "provided that Reseller's order ... does not deviate from the applicable Forecast by more than ten percent (10%)". |
| FN10 | XpresspaGroupInc_20190401_10-K_EX-10.28_11599457_EX-10.28_Marketing Agreement.pdf | model missed | "up to five (5) additional products"; "no more than one such person ... without the prior written consent of XSPA". |

### `competitive_restriction_exception`

Whether a contract has a restriction to except from is CUAD's own answer for non-compete, exclusivity and the two no-solicit fields.

| Case | Contract | Cause | Why |
|---|---|---|---|
| FP1 | GarrettMotionInc_20181001_8-K_EX-2.4_11364532_EX-2.4_Intellectual Property Agreement.pdf | model over-read | an exception to a no-challenge clause; the contract has no competitive restriction. |
| FP2 | GopageCorp_20140221_10-K_EX-10.1_8432966_EX-10.1_Content License Agreement.pdf | model over-read | "engaged in any vertical market business except ... vacation home rentals": the licence's scope, not a carve-out from its exclusivity. |
| FP3 | IbioInc_20200313_8-K_EX-10.1_12052678_EX-10.1_Development Agreement.pdf | model over-read | "may ... market competitive products": nothing to except from, as the contract has no competitive restriction. |
| FP4 | IdeanomicsInc_20151124_8-K_EX-10.2_9354744_EX-10.2_Content License Agreement.pdf | model over-read | "Nothing in this Agreement limits or restricts Licensee from entering into any similar agreements": no restriction in the contract. |
| FP5 | KINGPHARMACEUTICALSINC_08_09_2006-EX-10.1-PROMOTION AGREEMENT.PDF | suspected label error | "nothing in this Agreement shall limit ... Depomed's ability to grant non-exclusive patent licenses ...", in a contract with a non-compete and exclusivity. |
| FP6 | LegacyEducationAllianceInc_20200330_10-K_EX-10.18_12090678_EX-10.18_Development Agreement.pdf | suspected label error | "Nothing ... shall be construed as restricting LEA's right ... to ... distribute ... adult education products", in a contract with a non-compete. |
| FP7 | NETGEAR,INC_04_21_2003-EX-10.16- AMENDMENT #2 TO THE DISTRIBUTION AGREEMENT.pdf | suspected label error | "The foregoing notwithstanding ... NETGEAR reserves the right to sell ... to customers other than distributors": the same carve-out from exclusivity as FP8. |
| FP8 | NETGEAR,INC_04_21_2003-EX-10.16-DISTRIBUTOR AGREEMENT.pdf | suspected label error | the same sentence, in a contract CUAD marks as exclusive. |
| FP9 | PACIRA PHARMACEUTICALS, INC. - A_R STRATEGIC LICENSING, DISTRIBUTION AND MARKETING AGREEMENT .PDF | suspected label error | "EKR shall not ... sell a Competing Product ... unless ... an A/B rated generic product ... is launched": the exception to its non-compete. |
| FP10 | SEASPINEHOLDINGSCORP_10_10_2018-EX-10.1-SUPPLY AGREEMENT.PDF | suspected label error | "the exclusive nature of the Rights shall not in any way limit PcoMed from ... selling ... products ... that do not utilize" the technology. |
| FN1 | AMBASSADOREYEWEARGROUPINC_11_17_1997-EX-10.28-ENDORSEMENT AGREEMENT.PDF | model missed | "exclusive as to the products described in subparagraphs 2.(a)(1) and (2) ..., but nonexclusive as to all other products". |
| FN2 | BIOCEPTINC_08_19_2013-EX-10-COLLABORATION AGREEMENT.PDF | model missed | "although Biocept may engage other groups in promotion, marketing and performance arrangements for the Tests". |
| FN3 | DIVERSINETCORP_03_01_2012-EX-4-RESELLER AGREEMENT.PDF | model missed | an exclusive right limited "to Canadian headquartered companies, and governmental ... entities located in Canada". |
| FN4 | EmeraldHealthBioceuticalsInc_20200218_1-A_EX1A-6 MAT CTRCT_11987205_EX1A-6 MAT CTRCT_Development Agreement.pdf | suspected label error | "shall not have any rights in or to Dr. Murray's name or likeness": a limit on owning intellectual property, not on competing. |
| FN5 | OPTIMIZEDTRANSPORTATIONMANAGEMENT,INC_07_26_2000-EX-6.6-DISTRIBUTOR AGREEMENT.PDF | model missed | "the exclusive right to purchase ... during the Initial Distribution Period", on the condition of a minimum purchase. |
| FN6 | PhasebioPharmaceuticalsInc_20200330_10-K_EX-10.21_12086810_EX-10.21_Development Agreement.pdf | suspected label error | "SFJ shall not sell, assign, sublicense or otherwise transfer this Agreement ...": a limit on assigning, not an exception to a competitive restriction. |
| FN7 | XENCORINC_10_25_2013-EX-10.24-COLLABORATION AGREEMENT (3).PDF | model missed | "nothing in this Agreement shall limit or restrict XENCOR ... from developing and using any process (except for the Process)". |

### `third_party_beneficiary`

| Case | Contract | Cause | Why |
|---|---|---|---|
| FP1 | BABCOCK_WILCOXENTERPRISES,INC_08_04_2015-EX-10.17-INTELLECTUAL PROPERTY AGREEMENT between THE BABCOCK _ WILCOX COMPANY and BABCOCK _ WILCOX ENTERPRISES, INC..PDF | suspected label error | "the Affiliates of the Parties, which are intended to be third party beneficiaries hereunder". |
| FP2 | ConformisInc_20191101_10-Q_EX-10.6_11861402_EX-10.6_Development Agreement.pdf | suspected label error | "Section 7.3(a) and Section 7.3(b) hereof are intended to benefit, and to be enforceable by, any of the Relevant Indemnified Parties". |
| FP3 | GpaqAcquisitionHoldingsInc_20200123_S-4A_EX-10.8_11951679_EX-10.8_Service Agreement.pdf | suspected label error | "Except for the HOF Entity Indemnified Persons and Constellation Indemnified Persons, ... intended only for the benefit of the Parties". |
| FP4 | LejuHoldingsLtd_20140121_DRS (on F-1)_EX-10.26_8473102_EX-10.26_Content License Agreement1.pdf | model over-read | "nothing herein ... (including the provisions of Article VII relating to indemnified parties), is intended to ... confer upon any other Person any ... right": no one outside can enforce it. |
| FP5 | NANOPHASETECHNOLOGIESCORP_11_01_2005-EX-99.1-DISTRIBUTOR AGREEMENT.PDF | suspected label error | "The foregoing warranties ... [are] intended for the benefit of, ALFA AESAR's customers". |
| FP6 | QuantumGroupIncFl_20090120_8-K_EX-99.2_3672910_EX-99.2_Hosting Agreement.pdf | suspected label error | "Except as expressly provided in Section 8, this Agreement does not create any intended third party beneficiary rights": CUAD marks this sentence Yes in BLUEFLY (FN2). |
| FP7 | ReynoldsConsumerProductsInc_20200121_S-1A_EX-10.22_11948918_EX-10.22_Service Agreement.pdf | suspected label error | "Other than the rights granted to the Indemnified Parties under Section 9.1, nothing ... is intended ... to give any person ... any legal or equitable right". |
| FP8 | SEPARATEACCOUNTIIOFAGL_05_02_2011-EX-99.(J)(4)-UNCONDITIONAL CAPITAL MAINTENANCE AGREEMENT.PDF | suspected label error | "Any policyholder ... shall have the right to demand that the Company enforce the Company's rights". |
| FP9 | SUMMAFOURINC_06_19_1998-EX-10.3-SOFTWARE LICENSE AND MAINTENANCE AGREEMENT.PDF | suspected label error | "D2 shall be made a third party beneficiary ... and shall have the right to directly enforce the terms of ... this Agreement". |
| FP10 | WPPPLC_04_30_2020-EX-4.28-SERVICE AGREEMENT.PDF | suspected label error | "Each Group Company shall have the right under the Contracts (Rights of Third Parties) Act 1999 to enforce the rights bestowed on it". |
| FN1 | ASPIRITYHOLDINGSLLC_05_07_2012-EX-10.6-OUTSOURCING AGREEMENT.PDF | model missed | "Any successor ... or any legal representative ... shall be entitled to the benefit of the respective indemnity". |
| FN2 | BLUEFLYINC_03_27_2002-EX-10.27-e-business Hosting Agreement.PDF | model missed | "Except as expressly provided in Section 8, this Agreement does not create any intended third party beneficiary rights": the model quotes it and answers absent. |
| FN3 | HALITRON,INC_03_01_2005-EX-10.15-SPONSORSHIP AND DEVELOPMENT AGREEMENT.PDF | suspected label error | CUAD answers Yes with no passage at all. |
| FN4 | IGENEBIOTECHNOLOGYINC_05_13_2003-EX-1-JOINT VENTURE AGREEMENT.PDF | model missed | "Except as expressly stated herein with respect to members of each Party, no person ... shall be a third-party beneficiary": quoted by the model, answered absent. |
| FN5 | IpassInc_20181203_8-K_EX-99.1_11445874_EX-99.1_Reseller Agreement.pdf | model missed | "iPass and its suppliers shall be deemed to be third-party beneficiaries of this agreement, with the right to enforce" it. |
| FN6 | ORBSATCORP_08_17_2007-EX-7.3-STRATEGIC ALLIANCE AGREEMENT.PDF | suspected label error | "UTK may assign this Agreement ... to its subsidiaries": a right to assign, not a beneficiary. |
| FN7 | PrudentialBancorpInc_20170606_8-K_EX-10.4_10474434_EX-10.4_Endorsement Agreement.pdf | model missed | "the Employee's beneficiary ... will be entitled to receive from the Policy proceeds". |

### `non_disparagement`

| Case | Contract | Cause | Why |
|---|---|---|---|
| FP1 | ADAMSGOLFINC_03_21_2005-EX-10.17-ENDORSEMENT AGREEMENT.PDF | suspected label error | the contract can be ended if the consultant "makes any statements in derogation ... of ADAMS GOLF"; CUAD marks such grounds for ending elsewhere (FN4, FN9). |
| FP2 | ASPIRITYHOLDINGSLLC_05_07_2012-EX-10.6-OUTSOURCING AGREEMENT.PDF | suspected label error | will not use the marks "in any manner that would reasonably be expected to disparage ... the reputation of the Company". |
| FP3 | BOLIVARMININGCORP_05_23_2003-EX-2.1-VISP WEB SITE BUILDING AND HOSTING AGREEMENT.PDF | suspected label error | "not commit any action ... which could adversely affect PROVIDER, its name, reputation": the kind CUAD marks in FN10. |
| FP4 | BizzingoInc_20120322_8-K_EX-10.17_7504499_EX-10.17_Endorsement Agreement.pdf | model over-read | "the parties will execute a mutually acceptable Confidentiality and Non-Disparagement Agreement": the duty is in another document, not in this one. |
| FP5 | CreditcardscomInc_20070810_S-1_EX-10.33_362297_EX-10.33_Affiliate Agreement.pdf | suspected label error | "agrees not to use the Licensed Materials in any manner that is disparaging or that otherwise portrays Chase in a negative light". |
| FP6 | HALITRON,INC_03_01_2005-EX-10.15-SPONSORSHIP AND DEVELOPMENT AGREEMENT.PDF | suspected label error | Smith may comment "in a non-disparaging manner that Smith is associated with TDA". |
| FP7 | IMMUNOMEDICSINC_08_07_2019-EX-10.1-PROMOTION AGREEMENT.PDF | suspected label error | "will not ... disparage the Product in any manner". |
| FP8 | LejuHoldingsLtd_20140121_DRS (on F-1)_EX-10.26_8473102_EX-10.26_Content License Agreement1.pdf | suspected label error | "shall not knowingly ... use the Licensed Domain Names in any manner that ... disparages ... Licensor". |
| FP9 | NakedBrandGroupInc_20150731_POS AM (on S-1)_EX-10.75_9196027_EX-10.75_Endorsement Agreement.pdf | suspected label error | "avoid taking any actions which damages Naked, its name, reputation, image". |
| FP10 | SPORTHALEYINC_09_29_1997-EX-10.2-10-ENDORSEMENT AGREEMENT.PDF | suspected label error | "the Company shall not place the Professional's Image in an unfavorable light": as FN2's "negative light", which CUAD marks. |
| FN1 | ArmstrongFlooringInc_20190107_8-K_EX-10.2_11471795_EX-10.2_Intellectual Property Agreement.pdf | model missed | "shall not tarnish or bring into disrepute the reputation of ... the Seller Licensed Trademarks". |
| FN2 | DigitalCinemaDestinationsCorp_20111220_S-1_EX-10.10_7346719_EX-10.10_Affiliate Agreement.pdf | model missed | "shall not engage in any conduct which may place NCM ... in a negative light". |
| FN3 | INTERNATIONALFASTFOODCORP_04_04_1997-EX-99-FRANCHISE AGREEMENT.PDF | suspected label error | not to do any act "disputing, attacking or in any way impairing the validity of ... the Burger King Marks": a no-challenge clause. |
| FN4 | JOINTCORP_09_19_2014-EX-10.15-FRANCHISE AGREEMENT.PDF | model missed | "refrain from any business or advertising practice that may be harmful to the business of the Company". |
| FN5 | MRSFIELDSORIGINALCOOKIESINC_01_29_1998-EX-10-FRANCHISE AGREEMENT.PDF | model missed | "refrain from any business or advertising practice which may be injurious to the business of Pretzel Time". |
| FN6 | NEOMEDIATECHNOLOGIESINC_12_15_2005-EX-16.1-DISTRIBUTOR AGREEMENT.PDF | suspected label error | the right to end the contract if the distributor "is convicted of a crime" that may harm goodwill: not about what is said of a party. |
| FN7 | PerformanceSportsBrandsInc_20110909_S-1_EX-10.10_7220214_EX-10.10_Endorsement Agreement.pdf | model missed | "strive to maintain and enhance each other's positive image and reputation". |
| FN8 | PlayboyEnterprisesInc_20090220_10-QA_EX-10.2_4091580_EX-10.2_Content License Agreement_ Marketing Agreement_ Sales-Purchase Agreement1.pdf | model missed | "conduct their activities ... in a way that does not jeopardize ... the reputation and image of any Playboy entity". |
| FN9 | VIOLINMEMORYINC_12_12_2012-EX-10.14-SPONSORSHIP AGREEMENT.PDF | model missed | a right to end the contract over "scandalous behavior ... that may ... damage such Party's reputation". |
| FN10 | XYBERNAUTCORP_07_12_2002-EX-4-SPONSORSHIP AGREEMENT.PDF | model missed | "shall not take any action ... which could result in an adverse impact on XC". |
