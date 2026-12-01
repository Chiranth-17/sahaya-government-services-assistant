import hashlib

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session as DBSession

from ..models import Session, now
from .db import get_db


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def require_session(x_session_id: str = Header(default=""), db: DBSession = Depends(get_db)):
    session = db.get(Session, token_digest(x_session_id)) if x_session_id else None
    if session is None or session.expires_at <= now():
        raise HTTPException(
            401, detail={"code": "SESSION_REQUIRED", "message": "Start a new session to continue."}
        )
    return session


def require_consent(session: Session = Depends(require_session)):
    if not session.consents:
        raise HTTPException(
            403,
            detail={
                "code": "CONSENT_REQUIRED",
                "message": "Please review and accept the data-use notice first.",
            },
        )
    return session
