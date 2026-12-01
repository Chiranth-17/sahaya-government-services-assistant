# Sahaya · Your next step, made clearer

A local full-stack Design Thinking prototype for understanding government and financial processes. Built from the supplied implementation prompt pack: one e-Shram preparation workflow, tax information and deterministic loan/EMI comparison. **Not an official authority or professional adviser. Nothing is submitted or paid automatically.**

![Sahaya desktop interface](docs/screenshots/dashboard-desktop.png)

## Start with Docker (recommended)

From this project folder, with Docker Desktop running:

```powershell
docker compose up --build -d
```

Open **http://localhost:8080**. API health: http://localhost:8000/api/health. Interactive API documentation: http://localhost:8000/docs.

The backend container includes Tesseract English/Kannada/Hindi. The frontend uses Nginx to serve the app and proxy `/api`. Data and the development encryption key persist in the named `sahaya-data` volume. `docker compose down` stops the app and keeps that volume.

## Run directly on Windows

Requirements: Python 3.11 or newer, Node 22.12 or newer, npm. Docker uses Python 3.11; the native workspace was also checked with Python 3.13.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements.lock.txt
npm --prefix frontend ci
Copy-Item .env.example .env
./.venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
```

In terminal1:

```powershell
./.venv/Scripts/python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

In terminal2:

```powershell
npm --prefix frontend run dev
```

Open **http://127.0.0.1:5178**. Port 5178 is intentional to avoid an existing unrelated application on 5173. Alternatively, after installation, run `./scripts/start.ps1` to start both (the script stops its API process when the foreground frontend exits). If PowerShell blocks scripts, use the two explicit terminal commands.

Native image OCR needs Tesseract on PATH and `eng`, `kan`, `hin` trained data. If absent, the app clearly reports that image scanning is unavailable; synthetic TXT files, text PDFs and manual details still work. Docker supplies the engine and language packs. Do not run native and Docker APIs on 8000 simultaneously.

## Try the complete journey

1. Choose a language and service. Explicitly accept the notice before entering details.
2. Use the built-in synthetic sample or a file from `data/samples`. No real identifiers are needed. All sample documents are marked invalid for official use.
3. Review every extracted field; correct and individually confirm it. Confidence never confirms a field for you.
4. Explain a term and inspect its source, checked date and uncertainty. Follow the checklist or run an EMI estimate/comparison.
5. Review saved details, tick the final confirmation, download the masked summary, then open the official channel. The server blocks bypassing review.
6. Export the consent receipt, send feedback/report wrong information, or delete the entire session. Resume works in the same tab while the24-hour session is valid.

Known-answer EMI demo: principal₹1,00,000, annual rate12%,12 months gives₹8,884.88/month. At zero interest,₹12,000 over12 months gives₹1,000/month before fees. Calculations show formula, entered fees, assumptions and an amortisation table. “Total cost” is repayments plus entered fees, **not APR**.

## Quality checks

```powershell
./.venv/Scripts/python.exe -m ruff check backend scripts tests
./.venv/Scripts/python.exe -m ruff format --check backend scripts tests
./.venv/Scripts/python.exe -m pytest --cov=backend/app --cov-report=html --cov-fail-under=80
./.venv/Scripts/python.exe scripts/validate_knowledge.py
npm --prefix frontend run lint
npm --prefix frontend run build
```

With the API running on 8000 (Playwright starts/reuses Sahaya on 5178):

```powershell
cd frontend
npx playwright install chromium
npm run test:e2e
```

The workflow in `.github/workflows/ci.yml` repeats lint, schema/freshness checks, tests, build and browser journeys on Linux. The local results are recorded; check GitHub Actions separately for the remote run status. Coverage HTML is generated under `htmlcov/`. See `docs/AUTOMATED_TEST_REPORT.md` for actual results and `docs/SAFETY_CHECKLIST.md` for qualified pass/fail status.

Optional development hooks: `pip install pre-commit`, then `pre-commit install` in this Git checkout.

## Research and evaluation

The [end-to-end project report](docs/Sahaya_End_to_End_Project_Report.pdf) is a 14-page PDF covering the design process, implementation, survey evidence, verification, limitations and references. Its reproducible builder is `scripts/build_project_report.py`; report figures use aggregate charts and actual application screenshots.

```powershell
./.venv/Scripts/python.exe scripts/analyze_survey.py
./.venv/Scripts/python.exe scripts/analyze_survey_workbook.py
./.venv/Scripts/python.exe scripts/eval_ocr.py
./.venv/Scripts/python.exe scripts/eval_llm.py
```

The supplied survey workbook is stored locally as `data/survey/source_responses.xlsx` and ignored by Git because it contains timestamps and free text. The workbook analyzer counts 6,775 rows, quarantines a 6,737-row repeated campaign and reports only aggregate results for 38 unflagged rows. Those rows are unverified and mostly students; the form does not record consent. The separately supplied survey-results document is stored locally as ignored `data/survey/source_charts.docx`; its 105–111-answer chart snapshot is reviewed separately. See `docs/SURVEY_FINDINGS.md` and `docs/SURVEY_DOCUMENT_REVIEW.md` for the two sources, denominators and limits. The earlier `responses.csv` remains an empty template for future consented, anonymised collection. There is no participant `TEST_RESULTS.md` until usability observations exist.

`OCR_EVAL.md` separates measured image OCR from text parsing. To reproduce the bundled Tesseract run and save the report on Windows:

```powershell
docker compose run --rm -v "${PWD}/docs:/app/docs" backend python scripts/eval_ocr.py
```

`LLM_EVAL.md` measures the **grounded local** explainer against 50 fixed questions. It does not certify an external LLM, translations or legal accuracy. 35 fixtures cover synthetic text parsing in three languages and five English raster samples. Survey counts are calculated only from the supplied workbook after the documented anomaly exclusion.

## Configuration and privacy

Configuration is loaded from `.env` using `SAHAYA_` variables (see `.env.example`). Never commit secrets. By default, a Fernet key is generated under ignored `backend/runtime/`; set a persistent secret key for deployment. Generate one with:

```powershell
./.venv/Scripts/python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

The default provider is `grounded-local` and needs no API key. A disabled optional OpenAI-compatible provider interface supports `SAHAYA_LLM_PROVIDER=openai-compatible`, an explicit model, base URL and secret API key. This adapter is not live evaluated, and should stay disabled until external-processing consent, cost controls and independent output evaluation are added. Vector semantic RAG, generative document extraction and back-translation are documented future extensions.

All personal routes require explicit consent and an opaque session capability. Only its digest is stored. Sensitive stored values are encrypted; identifier responses are masked. Original uploads are discarded unless retention is explicitly selected. Sessions/retained documents expire after 24 hours, are rejected immediately at expiry, and are purged on startup/every 60 seconds. Deletion cascades through related records. No API data enters service-worker caches. Browser speech can depend on an external browser service; typing is always available.

## Honest boundaries

- Tax numbers are intentionally TODO/null per the brief. The estimate endpoint returns 409 instead of inventing figures. Full reviewed tax rules and official worked examples are still required.
- e-Shram's official FAQ and newer PIB guidance differ about the upper age. This is visible and flagged for official checking; an older worker is never excluded solely by the conflicting limit.
-65 glossary entries/core translations are drafts requiring native review; advanced guidance can fall back to English. Kannada/Hindi raster OCR and real-device voice/accessibility testing are not measured.
- This is a preparation/review workflow, not a complete replica of the official form. Only confirmed age/loan fields map into supported app inputs; other confirmed document fields remain in the review/summary. No portal automation is attempted.
- No real participant study, public deployment, existing-deck update or demo recording can be claimed without those inputs. Hosting instructions and submission materials are ready.

See `docs/LIMITATIONS.md` and `docs/PHASE_STATUS.md` for the exact scope and remaining work.

## Project map

```text
frontend/            React app, locales, PWA shell, Playwright, Nginx container
backend/app/         routers, Pydantic schemas, SQLAlchemy models, core, services
backend/migrations/  Alembic schema migrations
knowledge/           source-linked schemes, tax TODOs, loan terms, glossary, sample form
data/samples/        synthetic TXT/PNG fixtures and ground truth
data/evaluation/    50 fixed explanation questions
data/survey/         ignored source workbook and empty future-response template
data/usability/      empty participant observations/feedback/issue log
scripts/             survey/knowledge/OCR/explainer checks and Windows launcher
tests/               backend integration, privacy, rule and calculator tests
docs/                architecture, API, evidence, privacy, threat model, demo and viva
docker-compose.yml   both applications and persistent local data volume
```

The complete tracked-source listing is in `docs/FILE_TREE.txt`. Start with `docs/USER_GUIDE.md`, `docs/API_CONTRACT.md`, `docs/ARCHITECTURE.md` and `docs/DEMO_SCRIPT.md`.
