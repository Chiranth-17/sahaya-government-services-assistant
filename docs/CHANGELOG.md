# Changelog

## 1.0.0 —2026-11-30

- Scaffolded React/Vite/TypeScript/Tailwind/i18next frontend and layered FastAPI backend.
- Added source/version metadata,65 glossary drafts,35 synthetic extraction fixtures and50 fixed explanation questions.
- Implemented consent, session capability isolation, encrypted values, masking, retention, deletion and feedback.
- Implemented deterministic EMI/comparison, transparent welfare checks and fail-closed tax estimates.
- Added document field review, journey progression, official URL allow-list and reviewed PDF export.
- Added backend tests/coverage, mobile Playwright journeys, lint/format configuration, CI and Docker packaging.
- Added empty research templates, measured evaluation reports, threat model, user testing plan and submission materials.

Initial evaluation found an ambiguous Kannada refund label and personal-deadline queries being treated as glossary questions. The refund label now specifies tax; personal deadline questions use the uncertainty fallback. Container validation also caught Python 3.13-only transitive versions; the dependency lock now resolves for Python 3.11.

Dependency scanning identified vulnerable Pillow/cryptography versions; the final lock uses Pillow 13.0.0 and cryptography 50.0.2 with no known findings in the repeated package scan. Independent interface evaluation led to larger mobile type, stronger contrast, corrected 24-hour consent wording and readable structured-rule conditions. Source warnings also recheck calendar-month freshness on cached answers and in the interface.

Later survey update: analysed the supplied 6,775-row response workbook. Quarantined 6,737 anomalous repeated submissions; summarised the 38 remaining unverified rows with question-specific denominators and charts. Kept the raw workbook locally outside Git and excluded rare/free-text answers from publication. Added openpyxl to the reproducible dependencies.

Reviewed the subsequently supplied survey-results document with 20 chart images. Recorded its 105–111-answer chart snapshot separately from the later workbook, transcribed supported aggregate findings, and documented why the two sources cannot be pooled. Kept the source document locally outside Git and the Docker build because it contains verbatim responses.

Language fix: saved the non-personal language preference in the browser and made it take precedence when a prior session resumes. Filled the 80 missing Kannada and Hindi interface keys that had fallen back to English, translated remaining fixed labels, and added a browser regression covering switching and reload. Updated the privacy notice and PWA shell cache version.

Produced a 14-page end-to-end project report PDF with a reproducible ReportLab builder. It combines actual implementation and evaluation evidence, keeps the two survey snapshots separate, verifies current official references, and labels remaining human validation and deployment work.
