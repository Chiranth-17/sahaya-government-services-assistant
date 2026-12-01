# Threat model

Assets: uploaded bytes, extracted values, corrections, consent receipts, session capabilities, estimates, feedback, encryption key, rule files and user trust. Trust boundaries: browser/API, upload/parser, rule-source/maintainer, optional external provider, app/official portal.

| Threat | Mitigation | Remaining limitation |
| --- | --- | --- |
| File injection, malformed files, memory exhaustion |6MB transport bound,5MB file cap, allow-listed extensions, image decoding,20MP cap, PDF page/encryption checks, timeouts | No malware scanning or process sandbox for OCR/PDF parser |
| Instructions embedded in documents | Fixed field labels and allow-listed document fields; no uploaded text goes to LLM | A malicious field can still contain false data; review required |
| Model prompt injection or invented rules | Default exact-source drafts, unsafe-query redirect, no tool calls, JSON schema, source restriction for optional provider | Optional external generation needs independent adversarial/semantic evaluation |
| Cross-session disclosure | High-entropy opaque capability, SHA256 at rest, object ownership checks, tests, no-store headers | Bearer token theft compromises its session; production auth absent |
| PII in logs/browser cache | Structured route-template logs; no bodies/headers/tokens logged, masking, generic validation messages, no API service-worker caching | Infrastructure logs/backups and OS temporary memory need operational review |
| Stored data exposure | Fernet encryption for sensitive values and optional raw uploads, default discard,24h expiry, cascade deletion | SQLite metadata and local fallback key share host; disk/backups not cryptographically erased |
| Wrong EMI/fee ranking | Decimal deterministic formula, edge-case tests, assumptions, fees entered explicitly, unequal amounts flagged | Floating-rate and unentered fees are excluded; total cost is not APR |
| Outdated or conflicting rules | ISO source dates, six-calendar-month guard, validator, low-confidence status, explicit age conflict | No automatic source change monitoring; metadata freshness is not legal verification |
| User mistakes assistance for an authority | Prototype note, qualified match wording, source links and confidence labels | Participant comprehension has not been measured |
| Unreviewed submission/phishing | Server step checks, per-field and global confirmation, invalidation after changes, exact HTTPS hostname allow-list | The official portal has its own authentication and security |
| Repeated requests | Process-local IP limiter, bounded requests | Distributed abuse and proxy trust need production controls |
| Supply-chain vulnerability | Pinned Python/JS dependency locks, dependency scans, non-root Docker runtime | Scans do not prove absence of vulnerabilities |

Review before enabling real documents, external models or public hosting. No claim of a production security certification.
