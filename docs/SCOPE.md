# Scope

Sahaya is an educational Design Thinking prototype for gig workers, unorganised workers, first-time taxpayers and people comparing loans. It is not an official authority or professional adviser.

## Included

- One welfare journey: e-Shram registration preparation, a transparent rules check, a document checklist and an official link.
- One tax-information module: concepts, a questionnaire, payment guidance and an intentionally disabled estimate while numeric rules are TODO.
- Loan EMI, repayment schedule, entered fees and comparison of up to three offers by total repayment cost.
- Explicit consent, five synthetic document types, OCR adapter, user-corrected/confirmed fields, seven steps, masked PDF summary, source/date/confidence, delete session and feedback.
- English, Kannada and Hindi core UI and glossary drafts; browser speech when supported; responsive PWA shell.

## Excluded

Automatic portal submission, payments, approval/rejection decisions, guaranteed eligibility or benefits, account creation with authorities, credit underwriting, production identity verification, perfect document understanding and fabricated research.

## Assumptions and unresolved dependencies

e-Shram is the default scheme because the pack leaves the choice open. The official FAQ's upper age limit conflicts with a newer PIB release; people above59 receive “Needs more information”, never a final rejection. All matches still require official checking.

A survey workbook was supplied later. Its 6,775 rows contain a 6,737-row anomalous campaign; only 38 unflagged rows are used for cautious descriptive summaries. A separate document supplies a 105–111-answer chart snapshot; its underlying rows cannot be reconciled with the workbook. Respondent consent and identity cannot be verified, and 33 of the workbook's 38 unflagged rows reported being students. No usability observations, hosting account, deployment destination, LLM credential or existing slide deck was supplied. Tax values remain null as the pack explicitly instructs. Native-language review and real-device testing remain necessary.

## Risks

Bad scans, mislabeled document fields, changing rules, incomplete fees, misunderstood translations, unsafe session-token sharing and users mistaking assistance for an authority. See THREAT_MODEL.md, SAFETY_CHECKLIST.md and LIMITATIONS.md.
