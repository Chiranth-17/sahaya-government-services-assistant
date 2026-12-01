# Deployment and operations

Local verified target: Docker Compose. No public hosting destination or credentials were supplied. The provided Linux containers can be deployed to a container host; public deployment has not occurred.

## Local

Run `docker compose up --build -d` from the root. Open http://localhost:8080. API health: http://localhost:8000/api/health. Stop with `docker compose down`; this keeps the named data volume. Session deletion removes its records, not a host backup. Do not remove volumes to troubleshoot without checking what data they contain.

## Before public hosting

Use an explicit selected target and a persistent encrypted database/storage. Set a persistent Fernet key via the host's secret manager (`Fernet.generate_key()`), exact HTTPS CORS origins, one controlled reverse proxy and HTTPS. Preserve the key through releases. Do not place it in frontend environment variables or repository files. With SQLite, use one instance and a persistent volume; for multiple instances use PostgreSQL, shared rate limiting and coordinated retention jobs.

Replace prototype bearer sessions with an appropriate login/authorization model, isolate parsing in a restricted worker, set request/time/CPU limits and malware checks, audit infrastructure logs, configure monitoring/backups/deletion and test restore procedures. Review official rules, translations and consent wording. Run the full checks and participant validation. External LLM usage needs separately reviewed processor consent, configured model/base URL, output evaluation and spending limits; it is off by default.

The default Compose bindings are127.0.0.1 only. Do not expose them directly to the Internet. Nginx serves the static PWA and proxies `/api`; service-worker caching must remain limited to public shell assets.

## Release evidence

Record build/test command output, dependency scan timestamp/results, the deployed commit/version, official-source review log, screenshot and real OCR/provider evaluation. Test consent rejection, expiry/deletion, every language, final-review gating, URL allow-list, tax-unavailable state and all calculator assumptions on the deployed environment. GitHub Actions is configured; a remote CI run is not claimed without a repository push.
