import base64
import io
import json
import secrets
import shutil
import uuid
from datetime import timedelta
from pathlib import Path
from typing import Literal
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession
from starlette.concurrency import run_in_threadpool

from .. import models, schemas
from ..core.config import settings
from ..core.db import get_db
from ..core.dependencies import require_consent, require_session, token_digest
from ..core.security import decrypt, encrypt
from ..services.calculators import emi_estimate, tax_estimate
from ..services.explainer import explain
from ..services.knowledge import all_knowledge, read
from ..services.ocr import (
    OCRError,
    OCRUnavailable,
    extract_fields,
    extract_text,
    valid_field,
)
from ..services.schemes import checklist, match_scheme
from ..services.session import (
    all_fields,
    document_view,
    field_view,
    invalidate_review,
    official_url,
    require_review,
    session_view,
)

router = APIRouter(prefix="/api")


@router.get("/health", tags=["public"])
def health():
    return {
        "status": "ok",
        "ocr_available": bool(shutil.which("tesseract")),
        "llm_provider": settings.llm_provider,
        "version": "1.0.0",
    }


@router.get("/knowledge", tags=["public"])
def knowledge():
    return all_knowledge()


@router.post("/sessions", status_code=201, tags=["privacy"])
def create_session(data: schemas.SessionCreate, db: DBSession = Depends(get_db)):
    token = secrets.token_urlsafe(32)
    session = models.Session(
        id=token_digest(token),
        language=data.language,
        expires_at=models.now() + timedelta(hours=settings.session_hours),
    )
    db.add(session)
    db.commit()
    return {"session_id": token, **session_view(session)}


@router.get("/sessions/current", tags=["privacy"])
def current_session(session: models.Session = Depends(require_session)):
    return session_view(session)


@router.post("/consent", tags=["privacy"])
def consent(
    data: schemas.ConsentCreate,
    session: models.Session = Depends(require_session),
    db: DBSession = Depends(get_db),
):
    if not data.accepted:
        raise HTTPException(
            403,
            detail={
                "code": "CONSENT_REQUIRED",
                "message": "Consent was not given. You can still browse public information.",
            },
        )
    if not session.consents:
        db.add(models.Consent(session_id=session.id, purpose=data.purpose, language=data.language))
    session.language = data.language
    db.commit()
    return {"consented": True}


@router.get("/consent/export", tags=["privacy"])
def consent_export(session: models.Session = Depends(require_consent)):
    content = json.dumps(
        {
            "consents": [
                {
                    "purpose": c.purpose,
                    "language": c.language,
                    "timestamp": c.timestamp.isoformat() + "Z",
                }
                for c in session.consents
            ],
            "notice_version": "1.0.0",
            "expires_at": session.expires_at.isoformat() + "Z",
        }
    )
    return Response(
        content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="consent-receipt.json"'},
    )


@router.delete("/sessions/current", tags=["privacy"])
def delete_session(
    session: models.Session = Depends(require_session), db: DBSession = Depends(get_db)
):
    db.delete(session)
    db.commit()
    return {"deleted": True}


@router.delete("/sessions/{session_id}", tags=["privacy"], include_in_schema=False)
def delete_session_by_id(
    session_id: str,
    session: models.Session = Depends(require_session),
    db: DBSession = Depends(get_db),
):
    if token_digest(session_id) != session.id:
        raise HTTPException(404, detail="Session not found.")
    return delete_session(session, db)


@router.post("/schemes/match", tags=["services"])
def schemes_match(
    data: schemas.MatchRequest,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    session.profile = encrypt(data.profile.model_dump_json())
    invalidate_review(session)
    db.commit()
    return match_scheme(data.profile)


@router.get("/checklist/{service}", tags=["services"])
def get_checklist(service: schemas.Service, session: models.Session = Depends(require_consent)):
    return checklist(service)


@router.post("/documents", status_code=201, tags=["documents"])
async def upload_document(
    file: UploadFile = File(...),
    document_type: Literal[
        "id_proof", "income_certificate", "bank_passbook", "salary_slip", "loan_offer"
    ] = Form(...),
    language: schemas.Language = Form("en"),
    keep_raw: bool = Form(False),
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".pdf", ".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(415, detail="Use a PNG, JPEG, WebP, text PDF or synthetic TXT sample.")
    raw = await file.read(5 * 1024 * 1024 + 1)
    await file.close()
    if not raw or len(raw) > 5 * 1024 * 1024:
        raise HTTPException(413, detail="Use a non-empty file smaller than5 MB.")
    try:
        text, confidence = await run_in_threadpool(extract_text, raw, suffix, language)
        fields = extract_fields(text, document_type, confidence)
    except OCRUnavailable as exc:
        raise HTTPException(503, detail={"code": "OCR_UNAVAILABLE", "message": str(exc)}) from exc
    except OCRError as exc:
        raise HTTPException(
            422, detail={"code": "DOCUMENT_UNREADABLE", "message": str(exc)}
        ) from exc
    if not fields:
        raise HTTPException(
            422, detail="No supported fields found. Try a sample or type details manually."
        )
    document = models.Document(
        id=uuid.uuid4().hex,
        session_id=session.id,
        document_type=document_type,
        expires_at=models.now() + timedelta(hours=24),
        encrypted_raw=encrypt(base64.b64encode(raw).decode()) if keep_raw else None,
    )
    for field in fields:
        document.fields.append(
            models.ExtractedField(
                id=uuid.uuid4().hex,
                name=field["name"],
                value=encrypt(field["value"]),
                confidence=field["confidence"],
            )
        )
    db.add(document)
    session.review_confirmed = False
    if session.step == 6:
        session.step = 5
    db.commit()
    return document_view(document)


@router.get("/documents", tags=["documents"])
def documents(session: models.Session = Depends(require_consent)):
    return {"documents": [document_view(d) for d in session.documents]}


@router.get("/documents/{document_id}/fields", tags=["documents"])
def document_fields(
    document_id: str,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    document = db.get(models.Document, document_id)
    if document is None or document.session_id != session.id:
        raise HTTPException(404, detail="Document not found.")
    return document_view(document)


@router.patch("/fields/{field_id}", tags=["documents"])
def update_field(
    field_id: str,
    data: schemas.FieldUpdate,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    field = db.scalar(
        select(models.ExtractedField)
        .join(models.Document)
        .where(models.ExtractedField.id == field_id, models.Document.session_id == session.id)
    )
    if field is None:
        raise HTTPException(404, detail="Field not found.")
    if data.user_corrected_value is not None:
        value = data.user_corrected_value.strip()
        if not valid_field(field.name, value):
            raise HTTPException(422, detail="Check the corrected value's format and try again.")
        field.user_corrected_value = encrypt(value)
    field.user_confirmed = data.user_confirmed
    document = db.get(models.Document, field.document_id)
    document.status = (
        "reviewed" if all(f.user_confirmed for f in document.fields) else "needs_review"
    )
    session.review_confirmed = False
    if session.step == 6:
        session.step = 5
    db.commit()
    return field_view(field)


@router.post("/explain", response_model=schemas.Explanation, tags=["explanations"])
def explanation(data: schemas.ExplainRequest, session: models.Session = Depends(require_consent)):
    return explain(data.question, data.language)


@router.post("/estimate/emi", tags=["calculators"])
def estimate_emi(
    data: schemas.EMIInput,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    result = emi_estimate(data)
    invalidate_review(session)
    db.add(
        models.Estimate(
            session_id=session.id,
            type="emi",
            inputs=encrypt(data.model_dump_json()),
            formula=result["formula"],
            assumptions=json.dumps(result["assumptions"]),
            result=encrypt(json.dumps(result)),
        )
    )
    db.commit()
    return result


@router.post("/estimate/compare", tags=["calculators"])
def compare(
    data: schemas.CompareInput,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    offers = [
        {"name": offer.name, **emi_estimate(schemas.EMIInput(**offer.model_dump(exclude={"name"})))}
        for offer in data.offers
    ]
    comparable = len({offer.principal for offer in data.offers}) == 1
    result = {
        "offers": offers,
        "lowest_total_cost_index": min(
            range(len(offers)), key=lambda i: offers[i]["effective_cost"]
        ),
        "comparable": comparable,
        "note": "Compare equal loan amounts; total cost includes only entered fees."
        if comparable
        else "Amounts differ. The lowest numeric cost is not a like-for-like recommendation.",
    }
    invalidate_review(session)
    db.add(
        models.Estimate(
            session_id=session.id,
            type="compare",
            inputs=encrypt(data.model_dump_json()),
            formula=offers[0]["formula"],
            assumptions=json.dumps(offers[0]["assumptions"]),
            result=encrypt(json.dumps(result)),
        )
    )
    db.commit()
    return result


@router.post("/estimate/tax", tags=["calculators"])
def estimate_tax(data: schemas.TaxInput, session: models.Session = Depends(require_consent)):
    try:
        return tax_estimate(data, read("tax/rules_2026-27.json"))
    except ValueError as exc:
        raise HTTPException(
            409, detail={"code": "TAX_RULES_UNVERIFIED", "message": str(exc)}
        ) from exc


@router.patch("/journey", tags=["journey"])
def journey(
    data: schemas.JourneyUpdate,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    if session.service != data.service:
        if data.step != 0:
            raise HTTPException(409, detail="Choose the service first (step0).")
        session.service, session.step, session.review_confirmed = data.service, 0, False
    elif data.step > session.step + 1:
        raise HTTPException(409, detail="Complete the current step before continuing.")
    if data.step == 6:
        if not data.review_confirmed or any(not f.user_confirmed for f in all_fields(session)):
            raise HTTPException(
                409,
                detail={
                    "code": "REVIEW_REQUIRED",
                    "message": "Confirm every extracted field and the final review checkbox.",
                },
            )
        session.review_confirmed = True
    else:
        session.review_confirmed = False
    session.step = data.step
    db.commit()
    return session_view(session)


@router.get("/review", tags=["journey"])
def review(session: models.Session = Depends(require_consent)):
    if session.service is None:
        raise HTTPException(409, detail="Choose a service first.")
    return {
        "fields": [field_view(f) for f in all_fields(session) if f.user_confirmed],
        "profile": json.loads(decrypt(session.profile)) if session.profile else None,
        "estimates": [
            {
                "type": e.type,
                "inputs": json.loads(decrypt(e.inputs)),
                "formula": e.formula,
                "assumptions": json.loads(e.assumptions),
                "result": json.loads(decrypt(e.result)),
            }
            for e in session.estimates[-10:]
        ],
        "checklist": checklist(session.service),
        "review_confirmed": session.review_confirmed,
        "step": session.step,
    }


@router.post("/proceed", tags=["journey"])
def proceed(data: schemas.ProceedRequest, session: models.Session = Depends(require_consent)):
    if not data.review_confirmed:
        raise HTTPException(409, detail="Confirm your final review first.")
    require_review(session)
    return {"official_url": official_url(session)}


@router.get("/summary.pdf", tags=["journey"])
def summary(session: models.Session = Depends(require_consent)):
    require_review(session)
    buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    elements = [
        Paragraph("Sahaya — reviewed summary", styles["Title"]),
        Spacer(1, 14),
        Paragraph(
            "Prototype. Not an official authority or professional adviser. No application has been submitted. Indicative information only.",
            styles["BodyText"],
        ),
    ]
    for field in all_fields(session):
        view = field_view(field)
        value = (
            view["user_corrected_value"]
            if view["user_corrected_value"] is not None
            else view["value"]
        )
        # Standard PDF fonts cannot render Indian scripts. Never silently produce tofu.
        value = value.replace("•", "*")
        if not value.isascii():
            value = "[Non-Latin value: please review in the app]"
        elements.append(
            Paragraph(escape(f"{field.name.replace('_', ' ')}: {value}"), styles["BodyText"])
        )
    if session.profile and session.service == "welfare":
        elements.append(Paragraph("Reviewed preparation details", styles["Heading2"]))
        profile = json.loads(decrypt(session.profile))
        for name, value in profile.items():
            shown = (
                "Not provided"
                if value is None
                else "Yes"
                if value is True
                else "No"
                if value is False
                else str(value)
            )
            elements.append(
                Paragraph(escape(f"{name.replace('_', ' ')}: {shown}"), styles["BodyText"])
            )
    if session.service == "loan" and session.estimates:
        latest = session.estimates[-1]
        result = json.loads(decrypt(latest.result))
        elements.append(Paragraph("Indicative loan estimate (INR)", styles["Heading2"]))
        offers = result["offers"] if latest.type == "compare" else [result]
        for offer in offers:
            if "name" in offer:
                elements.append(Paragraph(escape(offer["name"]), styles["Heading3"]))
            inputs = offer["inputs"]
            for key in ("principal", "annual_rate", "months", "processing_fee", "other_charges"):
                elements.append(
                    Paragraph(escape(f"{key.replace('_', ' ')}: {inputs[key]}"), styles["BodyText"])
                )
            for key in ("emi", "total_interest", "total_payable", "effective_cost"):
                elements.append(
                    Paragraph(escape(f"{key.replace('_', ' ')}: {offer[key]}"), styles["BodyText"])
                )
            elements.append(Paragraph(escape(offer["formula"]), styles["BodyText"]))
            for assumption in offer["assumptions"]:
                elements.append(Paragraph(escape(assumption), styles["BodyText"]))
    guide = checklist(session.service)
    elements.append(Spacer(1, 14))
    elements.append(Paragraph("Document checklist", styles["Heading2"]))
    for item in guide["documents"]:
        elements.append(Paragraph(escape(item), styles["BodyText"]))
    elements.extend(
        [
            Spacer(1, 14),
            Paragraph(escape("Source: " + guide["source_url"]), styles["BodyText"]),
            Paragraph(
                "Checked: " + guide["last_verified"] + "; confidence: " + guide["confidence"],
                styles["BodyText"],
            ),
            Paragraph(
                "Review again on the official channel: " + escape(official_url(session)),
                styles["BodyText"],
            ),
        ]
    )
    SimpleDocTemplate(buffer, title="Sahaya reviewed summary").build(elements)
    return Response(
        buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="sahaya-summary.pdf"'},
    )


@router.post("/feedback", status_code=201, tags=["feedback"])
def feedback(
    data: schemas.FeedbackCreate,
    session: models.Session = Depends(require_consent),
    db: DBSession = Depends(get_db),
):
    db.add(
        models.FeedbackEvent(
            session_id=session.id,
            rating=data.rating,
            comment=encrypt(data.comment),
            report_wrong_information=data.report_wrong_information,
        )
    )
    db.commit()
    return {"received": True}
