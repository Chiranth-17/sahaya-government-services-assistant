from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Language = Literal["en", "kn", "hi"]
Service = Literal["welfare", "tax", "loan"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class SessionCreate(StrictModel):
    language: Language = "en"


class ConsentCreate(StrictModel):
    accepted: bool
    purpose: Literal["document_assistance"] = "document_assistance"
    language: Language = "en"


class FieldUpdate(StrictModel):
    user_confirmed: bool
    user_corrected_value: str | None = Field(default=None, max_length=300)


class ExplainRequest(StrictModel):
    question: str = Field(min_length=1, max_length=500)
    language: Language = "en"


class Source(StrictModel):
    title: str
    url: str
    last_verified: str | None


class Explanation(StrictModel):
    simple_answer: str
    example: str
    steps: list[str]
    sources: list[Source]
    confidence: Literal["High", "Medium", "Low"]
    needs_official_check: bool
    needs_native_review: bool = False
    provider: str = "grounded-local"
    latency_ms: float = 0


class EMIInput(StrictModel):
    principal: float = Field(gt=0, le=1_000_000_000)
    annual_rate: float = Field(ge=0, le=100)
    months: int = Field(ge=1, le=600, strict=True)
    processing_fee: float = Field(default=0, ge=0, le=1_000_000_000)
    other_charges: float = Field(default=0, ge=0, le=1_000_000_000)


class Offer(EMIInput):
    name: str = Field(min_length=1, max_length=60)


class CompareInput(StrictModel):
    offers: list[Offer] = Field(min_length=1, max_length=3)


class TaxInput(StrictModel):
    income: float = Field(ge=0, le=1_000_000_000)
    deductions: float = Field(default=0, ge=0, le=1_000_000_000)
    financial_year: Literal["2026-27"] = "2026-27"
    regime: Literal["old", "new"] = "new"


class Profile(StrictModel):
    age: int | None = Field(default=None, ge=0, le=120, strict=True)
    unorganised_worker: bool | None = None
    epfo_member: bool | None = None
    esic_member: bool | None = None
    income_tax_payer: bool | None = None


class MatchRequest(StrictModel):
    profile: Profile


class JourneyUpdate(StrictModel):
    service: Service
    step: int = Field(ge=0, le=6)
    review_confirmed: bool = False


class ProceedRequest(StrictModel):
    review_confirmed: bool


class FeedbackCreate(StrictModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=2000)
    report_wrong_information: bool = False

    @model_validator(mode="after")
    def report_needs_detail(self):
        if self.report_wrong_information and not self.comment.strip():
            raise ValueError("Please describe the information that needs checking.")
        return self
