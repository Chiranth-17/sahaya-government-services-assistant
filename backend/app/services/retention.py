from sqlalchemy import select

from ..core.db import SessionLocal
from ..models import Document, Session, now


def purge_expired(db=None):
    """Run at startup and every60 seconds; expired tokens are rejected immediately."""
    owns = db is None
    db = db or SessionLocal()
    try:
        for session in db.scalars(select(Session).where(Session.expires_at <= now())).all():
            db.delete(session)
        for document in db.scalars(select(Document).where(Document.expires_at <= now())).all():
            db.delete(document)
        db.commit()
    finally:
        if owns:
            db.close()
