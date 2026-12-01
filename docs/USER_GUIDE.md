# User guide

1. Start Docker Compose and open http://localhost:8080. Pick English, Kannada or Hindi. The header shows API availability.
2. Choose Welfare, Tax or Loan. Read the notice and explicitly consent before entering any details. Use synthetic information for this prototype.
3. In Add details, enter a welfare profile or loan values, or upload a marked sample from data/samples. Image scanning is included in Docker; text PDFs and synthetic TXT work without Tesseract. Use camera capture if your browser supports it.
4. Review each extracted field. Identifiers are masked. Correct mistakes and individually confirm every field. Confidence does not replace your review. You can use the manual path without uploading a document.
5. In Understand, ask about a glossary term. The answer shows its official source, checked date and confidence. Voice support depends on browser/language availability. Translations need native review.
6. In Assist, inspect the welfare checklist, tax guidance or EMI calculation. Expand formula/assumptions; add loan offers to compare total cost. Tax estimates remain unavailable until verified rules are supplied.
7. Review the extracted and corrected values and the checklist. Tick the final confirmation only after checking everything. Download the masked summary. Proceed opens the official channel; you complete any application or payment there yourself.
8. Send feedback or report wrong information. Use Delete my data to remove your session. You can export a consent receipt. Resume uses only the session token in the same browser tab and expires within 24 hours.

If the API is disconnected, restart Compose. If a field cannot be read, try a clearer image or enter details manually. If an official source differs, report it and use the current official source. An apparent match is never approval.
