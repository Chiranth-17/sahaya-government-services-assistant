# Survey findings from supplied response workbook

Source: local `data/survey/source_responses.xlsx`; sheet `Form Responses 1`. The source workbook is kept locally and ignored by Git. This report contains only aggregate counts.
Source SHA-256: `2d6fa4bb3ed2021e5a7eb3dc750853ec3985942f2cbf4524746199d2c2e25574`.
The separately supplied chart document is reviewed in [SURVEY_DOCUMENT_REVIEW.md](SURVEY_DOCUMENT_REVIEW.md); its 105–111-answer snapshot is not pooled with this workbook.

- Total non-empty response rows: **6,775**. Date range: 2026-10-02 to 2026-10-03.
- Quarantined repeated campaign: **6,737** (99.4% of rows). Those rows arrived between 2026-10-02 22:53 and 23:59 and repeated an implausible occupation/language answer across the questionnaire. They are retained in the source workbook for audit but excluded from the descriptive tables below.
- Unflagged rows analysed: **38**. These are **not verified unique people**, a representative sample, or evidence of informed consent. The form records no consent field or recruitment method. Email cells are empty; timestamps and free text are not published.
- Occupation among unflagged rows: students 33/38; only 5 gave other occupation labels. This does not validate the target gig-worker persona.

Percentages below use non-empty answers to each question. Multiple-choice questions can total above 100% because a person may select several options. Counts are descriptive only.

## Four cautious insights and design implications

| Observation from unflagged rows | User need suggested | Relevant prototype feature |
| --- | --- | --- |
| 35/37 (94.6%) described welfare forms as at least moderately difficult; 32/38 (84.2%) said they had stopped or maybe stopped because the process was complex. | Clear, paced preparation and explicit rule explanations. | Seven-step welfare guide and document checklist. |
| 30/38 (78.9%) found tax information sometimes, somewhat or very difficult. | Plain language and links to current official tax rules. | Source-linked glossary; estimate stays disabled until rules are verified. |
| 32/38 (84.2%) considered document scanning useful or very useful. | Save typing while retaining control over errors. | OCR with per-field correction and explicit confirmation. |
| 11/38 (28.9%) chose Kannada or regional language; 24/36 (66.7%) selected official sources as a trust factor. | Language choice and visible provenance. | English/Kannada/Hindi interface, official source/date/confidence, native-review flag. |

## Question distributions

![Welfare form difficulty](survey-charts/welfare_form_difficulty.png)

![Tax information difficulty](survey-charts/tax_information_difficulty.png)

![Online service comfort](survey-charts/online_service_comfort.png)

![Preferred language](survey-charts/preferred_language.png)

### Welfare

**Have you ever applied for a government welfare scheme?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Yes | 19 | 50.0% |
| No | 12 | 31.6% |
| May be | 7 | 18.4% |

**How difficult do you find welfare-scheme application forms?** — answered n=37

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Moderate | 23 | 62.2% |
| Difficult | 9 | 24.3% |
| Very difficult | 3 | 8.1% |
| Other / low-count answers (<3 each) | 2 | 5.4% |

**What difficulties have you faced while applying?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Understanding eligibility requirements | 22 | 57.9% |
| Knowing which documents are required | 18 | 47.4% |
| Website/app problems | 18 | 47.4% |
| Entering the same information repeatedly | 16 | 42.1% |
| Understanding the form | 12 | 31.6% |
| Not knowing where to apply | 10 | 26.3% |
| Lack of Digital knowledge | 7 | 18.4% |
| Language difficulty | 3 | 7.9% |
| Other / low-count answers (<3 each) | 1 | 2.6% |

**Have you ever avoided or stopped applying for a welfare scheme because the process was too complicated?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Yes | 17 | 44.7% |
| Maybe | 15 | 39.5% |
| No | 6 | 15.8% |

### Tax

**Do you find tax-related information difficult to understand?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Somewhat difficult | 16 | 42.1% |
| Sometimes difficult | 11 | 28.9% |
| I have never dealt with taxes | 6 | 15.8% |
| Very difficult | 3 | 7.9% |
| Other / low-count answers (<3 each) | 2 | 5.3% |

**Which parts of the tax process are difficult for you?** — answered n=35

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Understanding tax terms | 18 | 51.4% |
| Filling tax forms | 13 | 37.1% |
| Knowing whether I need to pay tax | 13 | 37.1% |
| Calculating how much tax to pay | 12 | 34.3% |
| Understanding deductions/exemptions | 12 | 34.3% |
| Knowing payment deadlines | 10 | 28.6% |
| Finding the correct government website | 10 | 28.6% |
| Making online payments | 5 | 14.3% |
| Understanding receipts/payment status | 5 | 14.3% |
| Other / low-count answers (<3 each) | 1 | 2.9% |

**Have you ever been confused about how much tax you need to pay?** — answered n=35

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Sometimes | 17 | 48.6% |
| I don't know | 8 | 22.9% |
| Rarely | 7 | 20.0% |
| Frequently | 3 | 8.6% |

**Do you find terms used in tax forms or government notices difficult to understand?** — answered n=34

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Sometimes | 23 | 67.6% |
| Very often | 6 | 17.6% |
| Rarely | 4 | 11.8% |
| Other / low-count answers (<3 each) | 1 | 2.9% |

**Where do you usually get help when you don't understand a tax-related process?** — answered n=34

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Internet/YouTube | 12 | 35.3% |
| Family/friends | 11 | 32.4% |
| Accountant/tax professional | 4 | 11.8% |
| Other / low-count answers (<3 each) | 4 | 11.8% |
| Government office/help centre | 3 | 8.8% |

**Would a tool that estimates the amount of tax you may need to pay be useful to you?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Useful | 18 | 47.4% |
| Very useful | 10 | 26.3% |
| May be | 9 | 23.7% |
| Other / low-count answers (<3 each) | 1 | 2.6% |

### Loans

**No direct loan questions were asked.** This workbook cannot support claims about loan interest, EMI, processing fees, repayment or offer comparison. Those module requirements came from the project brief, not this survey.

### Digital Access And Trust

**What is the biggest difficulty you face while using government online services?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Website/technical problems | 17 | 44.7% |
| Understanding the information | 16 | 42.1% |
| Understanding difficult terms | 16 | 42.1% |
| Uploading documents | 13 | 34.2% |
| Knowing eligibility | 12 | 31.6% |
| Finding the correct service | 11 | 28.9% |
| Filling forms | 10 | 26.3% |
| Calculating the amount to pay/receive | 6 | 15.8% |
| Language difficulty | 4 | 10.5% |
| Not knowing where to get help | 3 | 7.9% |

**How comfortable are you with using online government services?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Somewhat comfortable | 21 | 55.3% |
| Comfortable | 10 | 26.3% |
| Not comfortable | 5 | 13.2% |
| Other / low-count answers (<3 each) | 2 | 5.3% |

**Would you find it useful if an application could scan your documents and automatically extract information?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Useful | 18 | 47.4% |
| Very useful | 14 | 36.8% |
| May be | 4 | 10.5% |
| Other / low-count answers (<3 each) | 2 | 5.3% |

**Would you find it useful if the application automatically filled government forms using your document information?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Useful | 13 | 34.2% |
| Very useful | 12 | 31.6% |
| Maybe | 12 | 31.6% |
| Other / low-count answers (<3 each) | 1 | 2.6% |

**Which features would you find most useful?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| 📄 Document scanning/OCR | 22 | 57.9% |
| 📖 Simple explanations of difficult terms | 18 | 47.4% |
| ✅ Eligibility guidance | 16 | 42.1% |
| ✍️ Automatic form filling | 16 | 42.1% |
| ⏰ Deadline reminders | 15 | 39.5% |
| 🧮 Tax calculation/estimation | 13 | 34.2% |
| 📋 Required-document checklist | 12 | 31.6% |
| 📱 Step-by-step payment guidance | 12 | 31.6% |
| 🔔 Application/payment status updates | 11 | 28.9% |
| 🌐Regional-language support | 7 | 18.4% |
| 🎙️ Voice assistance | 6 | 15.8% |

**Which language would you prefer for government-service information?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| English | 27 | 71.1% |
| Regional Language | 6 | 15.8% |
| Kannada | 5 | 13.2% |

**Would you prefer voice assistance while filling forms or understanding government information?** — answered n=38

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| May be | 21 | 55.3% |
| Definitely | 12 | 31.6% |
| No | 5 | 13.2% |

**What would make you trust such an application?** — answered n=36

| Answer | Count | Percent of answered |
| --- | ---: | ---: |
| Information from official government sources | 24 | 66.7% |
| No unnecessary data collection | 16 | 44.4% |
| Clear explanation of how my data is used | 15 | 41.7% |
| Transparent calculations | 11 | 30.6% |
| Ability to review information before submission | 10 | 27.8% |
| Secure document handling | 10 | 27.8% |
| Help/support option | 4 | 11.1% |

## Method and limits

A full-response fingerprint excludes timestamp and email. A large repeated fingerprint and shared junk occupation/language values identify an anomalous campaign. All rows with both junk values are quarantined only when the leading fingerprint occurs at least 100 times, covers more than half the workbook, and the shared-value campaign also covers more than half. The 6,737-row campaign is therefore removed; no other row is silently excluded. This rule identifies a pattern, not the identity or intent of a respondent.

The remaining 38 rows are mostly students, are self-reported, and have no recorded sampling or consent method. The same person could submit more than once. Avoid population claims, causal conclusions and claims about gig workers. Some questions ask about usefulness rather than actual task success. Welfare 'Maybe' is distinct from a confirmed stop.

No direct questions covered whether tax applies, actual deadlines, payment steps or loans/EMI. Do not treat unanswered themes as measured. Free-text suggestions were omitted to avoid identifying or inappropriate content. Charts use only unflagged rows.
