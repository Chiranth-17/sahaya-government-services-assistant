# Limitations and future work

- This is a local educational prototype, not an official decision-maker or regulated adviser. No public deployment or remote CI run is claimed.
- Tax figures are null/TODO; no estimate is produced. Full slabs alone would be insufficient without rebates, deductions, cess, surcharge, rounding and tested year/regime conditions.
- Official e-Shram upper-age guidance conflicts; the app lowers confidence and requests checking. It cannot independently settle that conflict.
-65 glossary entries and core UI translations are drafts. Advanced guidance may fall back to English. Native review, back-translation and real-device speech/accessibility validation remain pending.
- The default AI engine retrieves existing glossary explanations. It is not semantic vector RAG and does not perform generative extraction. An optional external API adapter is unvalidated, not needed for the demo and disabled by default.
- Image OCR needs Tesseract and language data (included in Docker). Native Windows installation is separate. Scanned PDFs must be uploaded as images. Text-parser accuracy is not OCR accuracy. Kannada/Hindi raster accuracy is not measured by the bundled English image set.
- Synthetic clean samples are not representative of real camera photos or diverse layouts. Date/identifier regexes do not establish authenticity or actual eligibility.
- PDF output uses English labels and explicit fallback for non-Latin values; Indic-script PDF shaping is a future extension. App review retains the original text.
- Loan estimates assume fixed rates, monthly reducing balance and fees paid separately. Entered fees may omit lender charges/taxes; total cost is not annualised APR. Unequal principals are flagged as non-comparable.
- Consent, profile, documents and estimates can resume only while the bearer capability and unexpired session remain available. The prototype is single-instance; no production identity/accounts/shared rate limiter are provided.
- Encryption uses an environment key or development file in the same host/volume. It does not encrypt database metadata or securely erase backups, browser downloads or RAM. Production operational review is required.
- Feedback reports remain in the session and are deleted with it; there is no administrator triage dashboard. The project owner must explicitly arrange a review/export process for a real study.
- Automated checks do not establish WCAG conformance, usability success, external-LLM accuracy, fairness across populations or an OWASP certification. A survey workbook was analysed after quarantining an anomalous campaign, but its 38 unflagged rows are unverified, mostly students, and lack recorded consent/recruitment. A separate 105–111-answer chart document has no underlying rows or recruitment details; it cannot be pooled with the workbook. No usability participant data was supplied.
- Different-provider design evaluation was unavailable; independent evaluation uses the supported reviewer model.

Prioritise verified rules and human review, then diverse consented evaluation and participant iterations, followed by secure hosting and broader semantic retrieval. Do not remove safety labels to make a demo appear complete.
