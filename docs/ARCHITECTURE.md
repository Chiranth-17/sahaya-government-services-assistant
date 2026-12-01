# Architecture

```mermaid
flowchart TD
  A[Interface: React, Vite, TypeScript, Tailwind, i18next PWA] --> B[AI and language: source-grounded term retrieval, provider interface, browser speech]
  A --> C[OCR and data: Tesseract adapter, text PDF/parser, SQLAlchemy SQLite]
  B --> D[Rules and knowledge: versioned JSON, deterministic calculators, freshness checks]
  C --> D
  D --> E[Safety and output: consent, masked fields, review state machine, official URL allow-list]
  C --> E
  E --> A
```

Vite and the production Nginx proxy serve `/api` from FastAPI. The opaque session capability is stored in sessionStorage; the non-personal language preference is stored separately in localStorage. No extracted fields are stored in either. The server stores the capability's SHA256 digest. Personal endpoints resolve that capability and enforce explicit consent. Objects are scoped to that session; session IDs never appear in application log paths.

Document bytes are bounded before multipart parsing, then processed in memory. Identifier outputs are masked; extracted values, corrections, feedback and estimate inputs/results are encrypted using Fernet. Optional retained uploads are encrypted too. Raw bytes are discarded after extraction by default. A 60-second cleanup job removes expired sessions and documents, with immediate rejection of expired tokens. Restart-time cleanup covers downtime.

The rules engine reads versioned files. No model computes EMI or makes an eligibility decision. The default language engine returns curated draft text from a conservative multilingual glossary retriever. Empty or unsafe queries get a source-linked uncertainty response. An optional compatible API provider is isolated behind an interface; it has not been live evaluated. Embedding-based RAG is deferred in favour of an inspectable local baseline (DECISIONS.md).

Every uploaded field begins unconfirmed. Corrections override original extraction only after explicit confirmation. Moving into Proceed requires step-by-step progression, all uploaded fields confirmed and a final review checkbox. Later edits or uploads invalidate the review. Proceed returns an allow-listed official URL, never a submitted application.

SQLite and the process-local rate limiter suit a single-instance prototype. Public deployment needs HTTPS, stronger authentication, a shared limiter, operational key management, monitoring and independent review.
