# Safety and trust checklist

Engineering checks executed against this prototype; not a security certification. Re-run before releases.

| Check | Status | Evidence / boundary |
| --- | --- | --- |
| Personal processing blocked before consent | PASS | Tests cover every personal endpoint and upload separately |
| Cross-session access blocked | PASS | Document/field ownership tests; capability digest at rest |
| No automatic applications/payments/approvals | PASS | No submission/payment integrations; qualified rule groups; handoff only |
| Every field explicitly reviewed | PASS | Initial false confirmations; per-field/global gate; subsequent edits invalidate review |
| Confirmed correction overrides extraction | PASS | API, PDF and browser assertions |
| Official HTTPS allow-list | PASS | Lookalike hostname blocked; server controls returned URL |
| PII masked in UI/output and omitted from app logs | PASS for tested identifiers | Mask tests, ciphertext storage, route-template logs, generic validation errors |
| Delete all related session records | PASS | Cascade test across six model types; token unusable afterwards |
| Short retention and raw upload encryption | PASS | Default discard; opt-in ciphertext test; expiry rejection and purge tests |
| Deterministic formulas and fee totals | PASS | Known-answer, zero-rate, one-month, tiny-rate and large-input tests |
| Tax rules cannot be guessed/enabled by accident | PASS | Null data and409 until full implementation/review; no numeric fallback |
| Conflicting/stale rules lower certainty | PASS | Date-boundary tests; explicit official upper-age conflict |
| Uploaded instructions are inert | PASS for fixed parser | Adversarial synthetic fixtures; no documents passed to external provider |
| Grounded local answers and refusals | PASS for mechanical evaluation |50 fixed questions; semantic and legal correctness require independent review |
| API cache prevention | PASS in implementation | no-store, sessionStorage holds only the token, localStorage holds only the language preference, service worker excludes API |
| Dependency vulnerability scan | PASS for scanned Python/JS package locks | Patched Pillow/cryptography and i18next; reports under docs; no image/OS vulnerability certification |
| Keyboard/contrast/mobile interface | Automated audit available | See ACCESSIBILITY_AUDIT.json; native-select incomplete findings and full manual audit remain |
| Equal-language safety policy | PASS for tested source/confidence shape | Three-language tests; no claim of native translation or population fairness |
| Accurate participant research | PENDING | No participants/responses supplied; templates only |
| Native-language and back-translation validation | PENDING | Draft flags visible; no reviewer supplied |
| External LLM evaluation and spending controls | PENDING | Optional adapter disabled by default; external use not certified |
| Hardened public deployment | PENDING | Local only; production auth/shared limiter/parser isolation/key management remain |

## OWASP Top 10 review (design-level)

| Area | Prototype treatment | Residual work |
| --- | --- | --- |
| Broken access control | Per-session object ownership and negative tests | Independent penetration test and production authentication |
| Cryptographic failures | Fernet sensitive values, keys outside tracked code | Host secret manager, key rotation, TLS, encrypted backups |
| Injection | SQLAlchemy parameters, fixed parser fields, escaped React/PDF output | Restricted parser workers and external-provider adversarial testing |
| Insecure design | Consent, review gates, uncertainty and source versioning | Real user comprehension tests |
| Security misconfiguration | Exact CORS, bounded bodies, container non-root backend, response headers | Host/proxy configuration audit |
| Vulnerable components | Locked dependencies and real scans | Image/OS scan and scheduled maintenance |
| Identification/authentication | Random opaque tab session capability | User accounts, session revocation controls and abuse handling |
| Software/data integrity | Versioned knowledge and source metadata | Reviewed release/knowledge update process, signed builds |
| Logging/monitoring | Minimal structured events, request IDs | Operational monitoring without personal data |
| SSRF | No user-selected fetch URLs; fixed official link allow-list | Lock optional-provider egress and review configuration |

Status labels apply only to the evidence described. Outstanding items remain limitations, not invented passes.
