from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .core.db import Base


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Session(Base):
    __tablename__ = "sessions"
    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    language: Mapped[str] = mapped_column(String(2), default="en")
    service: Mapped[str | None] = mapped_column(String(20), nullable=True)
    step: Mapped[int] = mapped_column(Integer, default=0)
    review_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    profile: Mapped[str | None] = mapped_column(Text, nullable=True)  # Fernet ciphertext
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    consents: Mapped[list["Consent"]] = relationship(cascade="all, delete-orphan")
    documents: Mapped[list["Document"]] = relationship(cascade="all, delete-orphan")
    estimates: Mapped[list["Estimate"]] = relationship(cascade="all, delete-orphan")
    feedback: Mapped[list["FeedbackEvent"]] = relationship(cascade="all, delete-orphan")


class Consent(Base):
    __tablename__ = "consents"
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"))
    purpose: Mapped[str] = mapped_column(String(80))
    language: Mapped[str] = mapped_column(String(2))
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=now)


class Document(Base):
    __tablename__ = "documents"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"))
    document_type: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(40), default="needs_review")
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    encrypted_raw: Mapped[str | None] = mapped_column(Text, nullable=True)
    fields: Mapped[list["ExtractedField"]] = relationship(cascade="all, delete-orphan")


class ExtractedField(Base):
    __tablename__ = "extracted_fields"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(80))
    value: Mapped[str] = mapped_column(Text)  # Fernet ciphertext
    confidence: Mapped[float] = mapped_column(Float)
    user_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    user_corrected_value: Mapped[str | None] = mapped_column(Text, nullable=True)


class Estimate(Base):
    __tablename__ = "estimates"
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"))
    type: Mapped[str] = mapped_column(String(20))
    inputs: Mapped[str] = mapped_column(Text)  # Fernet ciphertext
    formula: Mapped[str] = mapped_column(Text)
    assumptions: Mapped[str] = mapped_column(Text)
    result: Mapped[str] = mapped_column(Text)  # Fernet ciphertext


class FeedbackEvent(Base):
    __tablename__ = "feedback_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("sessions.id", ondelete="CASCADE"))
    rating: Mapped[int] = mapped_column(Integer)
    comment: Mapped[str] = mapped_column(Text)  # Fernet ciphertext
    report_wrong_information: Mapped[bool] = mapped_column(Boolean, default=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=now)
