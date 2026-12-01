# Decisions

| Decision | Reason | Consequence |
| --- | --- | --- |
| Build locally in the supplied empty workspace | User requested execution of an attached project pack; no host selected | Docker Compose and deploy guide supplied; no public URL claimed |
| e-Shram as single welfare workflow | Default example in the pack, relevant to Ravi | Source conflict in upper age explicitly recorded |
| Leave tax numbers null | Explicit Phase1 requirement; safe calculation needs full FY rules | Tax estimate fails closed with 409, even if a status flag is changed |
| Grounded local explanations by default | Runs with no external credentials or invented model output | This is a curated explainer, not evidence of external-LLM accuracy |
| Conservative term retriever instead of Chroma/FAISS in baseline | Small 65-term knowledge set; avoids a large embedding download and opaque similarity matches | Broader semantic RAG is a documented remaining extension; Retriever interface permits replacement |
| Tesseract image OCR in Docker, text extraction for text PDFs | Reproducible en/kn/hi packages; native Windows does not have Tesseract installed | Scanned PDFs require page images; native text demos work without OCR |
| Regular field rules before any generative extraction | Documents must remain data | No generative document extraction provider is enabled |
| Draft translations flagged | No native reviewer supplied | Core interface translated; advanced English guidance can fall back; no correctness certification |
| SHA256 session capabilities + Fernet values | Minimum viable isolation without collecting user credentials | Tab-scoped bearer token must remain private; not a production login system |
|24-hour default session and upload expiry | Minimise stored personal data | Resume within that window/tab only; cleanup at startup and every minute |
| English PDF with explicit non-Latin fallback | Standard PDF fonts lack shaping for Indic scripts | Non-Latin field values are explicitly referenced back to app instead of silently rendered incorrectly |

Changes to these decisions require updating the scope and repeating relevant safety tests.
