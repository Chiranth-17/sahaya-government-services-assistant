import json
from urllib.parse import urlparse

from fastapi import HTTPException

from ..core.security import decrypt, mask_pii
from ..models import Session
from .schemes import checklist

ALLOWED_HOSTS = frozenset({"register.eshram.gov.in", "www.incometax.gov.in", "www.rbi.org.in"})


def session_view(session: Session):
    # Never return the hashed capability. Only POST /sessions returns the actual token.
    return {
        "language": session.language,
        "service": session.service,
        "step": session.step,
        "consented": bool(session.consents),
        "review_confirmed": session.review_confirmed,
        "profile": json.loads(decrypt(session.profile))
        if session.profile and session.consents
        else None,
    }


def field_view(field):
    return {
        "id": field.id,
        "name": field.name,
        "value": mask_pii(decrypt(field.value), field.name),
        "confidence": field.confidence,
        "needs_review": field.confidence < 0.80 or not field.user_confirmed,
        "user_confirmed": field.user_confirmed,
        "user_corrected_value": mask_pii(decrypt(field.user_corrected_value), field.name)
        if field.user_corrected_value is not None
        else None,
    }


def document_view(document):
    return {
        "document_id": document.id,
        "status": document.status,
        "document_type": document.document_type,
        "fields": [field_view(field) for field in document.fields],
    }


def all_fields(session: Session):
    return [field for document in session.documents for field in document.fields]


def invalidate_review(session: Session):
    session.review_confirmed = False
    if session.step == 6:
        session.step = 5


def require_review(session: Session):
    if not session.review_confirmed or session.step != 6:
        raise HTTPException(
            409,
            detail={
                "code": "REVIEW_REQUIRED",
                "message": "Review all details and confirm every field before continuing.",
            },
        )
    if any(not field.user_confirmed for field in all_fields(session)):
        raise HTTPException(
            409,
            detail={
                "code": "UNCONFIRMED_FIELDS",
                "message": "Confirm each extracted field before continuing.",
            },
        )


def official_url(session: Session):
    url = checklist(session.service)["official_url"]
    parts = urlparse(url)
    if (
        parts.scheme != "https"
        or parts.hostname not in ALLOWED_HOSTS
        or parts.username
        or parts.password
    ):
        raise HTTPException(
            409,
            detail={
                "code": "UNSAFE_OFFICIAL_LINK",
                "message": "This link needs checking. Please visit the official website yourself.",
            },
        )
    return url
