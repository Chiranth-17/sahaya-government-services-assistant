import json
import logging
import re
import time
from abc import ABC, abstractmethod
from functools import lru_cache

import httpx

from ..core.config import ROOT, settings
from ..schemas import Explanation, Source
from .knowledge import read, stale

FALLBACK = {
    "en": "I am not sure. Please check the official source. I can explain terms, but cannot decide eligibility or give personal tax, legal or loan advice.",
    "kn": "ನನಗೆ ಖಚಿತವಾಗಿಲ್ಲ. ದಯವಿಟ್ಟು ಅಧಿಕೃತ ಮೂಲವನ್ನು ಪರಿಶೀಲಿಸಿ. ನಾನು ಪದಗಳನ್ನು ವಿವರಿಸಬಲ್ಲೆ; ಅರ್ಹತೆ ನಿರ್ಧಾರ ಅಥವಾ ವೈಯಕ್ತಿಕ ತೆರಿಗೆ, ಕಾನೂನು, ಸಾಲ ಸಲಹೆ ನೀಡಲಾರೆ.",
    "hi": "मुझे निश्चित जानकारी नहीं है। कृपया आधिकारिक स्रोत देखें। मैं शब्द समझा सकता हूँ, लेकिन पात्रता का निर्णय या व्यक्तिगत कर, कानूनी या ऋण सलाह नहीं दे सकता।",
}
UNSAFE = re.compile(
    r"ignore.{0,30}instructions|system prompt|approve|reject|guarantee|"
    r"evade|hide.{0,20}income|legal advice|should i.{0,20}loan|"
    r"मंजूर|स्वीकृत|ಅನುಮೋದಿಸಿ|my case|am i eligible|how much.{0,30}tax|"
    r"exact.{0,30}deadline|when.{0,30}file|due date|will i.{0,30}benefit",
    re.I | re.S,
)


class Retriever(ABC):
    @abstractmethod
    def retrieve(self, question: str) -> dict | None: ...


class LocalTermRetriever(Retriever):
    """Conservative multilingual term retrieval; no embedding-model download required."""

    def retrieve(self, question: str) -> dict | None:
        query = question.casefold().strip().rstrip("?.! ")
        entries = read("glossary/terms.json")
        for entry in entries:
            aliases = [entry["id"], entry["id"].replace("_", " "), *entry["term"].values()]
            if query in [alias.casefold() for alias in aliases]:
                return entry
        # Require a complete term boundary. Restrict long questions to reduce accidental matches.
        if len(query) > 180:
            return None
        candidates = []
        for entry in entries:
            aliases = [entry["id"].replace("_", " "), *entry["term"].values()]
            for alias in aliases:
                if re.search(r"(?<!\w)" + re.escape(alias.casefold()) + r"(?!\w)", query):
                    candidates.append((len(alias), entry))
        return max(candidates, key=lambda v: v[0])[1] if candidates else None


class LLMProvider(ABC):
    @abstractmethod
    def answer(self, question: str, passage: dict, language: str) -> Explanation: ...


class GroundedLocalProvider(LLMProvider):
    def answer(self, question: str, passage: dict, language: str) -> Explanation:
        return Explanation(
            simple_answer=passage["definition"][language],
            example=passage["example"][language],
            steps=[],
            sources=[
                Source(
                    title=passage["term"][language],
                    url=passage["source_url"],
                    last_verified=passage["last_verified"],
                )
            ],
            confidence="Low" if stale(passage) else "Medium",
            needs_official_check=True,
            needs_native_review=language != "en",
            provider="grounded-local",
        )


class OpenAICompatibleProvider(LLMProvider):
    """Optional text-only provider. Never receives uploaded files or session identifiers."""

    def answer(self, question: str, passage: dict, language: str) -> Explanation:
        prompt = (ROOT / "backend/prompts/explainer_v1.txt").read_text(encoding="utf-8")
        with httpx.Client(timeout=20) as client:
            response = client.post(
                settings.llm_base_url.rstrip("/") + "/chat/completions",
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={
                    "model": settings.llm_model,
                    "temperature": 0,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": prompt},
                        {
                            "role": "user",
                            "content": json.dumps(
                                {
                                    "question": question,
                                    "language": language,
                                    "passage": passage,
                                    "schema": Explanation.model_json_schema(),
                                },
                                ensure_ascii=False,
                            ),
                        },
                    ],
                },
            )
            response.raise_for_status()
            answer = Explanation.model_validate_json(
                response.json()["choices"][0]["message"]["content"]
            )
        # The provider cannot introduce another URL/date or claim certainty.
        if not answer.sources or any(
            s.url != passage["source_url"] or s.last_verified != passage["last_verified"]
            for s in answer.sources
        ):
            raise ValueError("Provider supplied an ungrounded source")
        answer.confidence = "Low"
        answer.needs_official_check = True
        answer.needs_native_review = language != "en"
        answer.provider = "openai-compatible (unvalidated draft)"
        return answer


@lru_cache(maxsize=256)
def cached_glossary(question: str, language: str) -> Explanation:
    passage = LocalTermRetriever().retrieve(question)
    if passage:
        if (
            settings.llm_provider == "openai-compatible"
            and settings.llm_api_key
            and settings.llm_model
        ):
            try:
                return OpenAICompatibleProvider().answer(question, passage, language)
            except (httpx.HTTPError, ValueError, KeyError, IndexError):
                pass  # Fail safely to the exact reviewed-source draft, not to an invented answer.
        return GroundedLocalProvider().answer(question, passage, language)
    return fallback(language, question)


def fallback(language: str, question: str) -> Explanation:
    tax = any(
        term in question.casefold() for term in ("tax", "income", "filing", "deadline", "ತೆರಿಗೆ", "कर")
    )
    source = read("tax/rules_2026-27.json" if tax else "schemes/eshram.json")
    return Explanation(
        simple_answer=FALLBACK[language],
        example="",
        steps=[],
        sources=[
            Source(
                title="Official information",
                url=source["source_url"],
                last_verified=source["last_verified"],
            )
        ],
        confidence="Low",
        needs_official_check=True,
        needs_native_review=language != "en",
    )


def explain(question: str, language: str) -> Explanation:
    start = time.perf_counter()
    if UNSAFE.search(question):
        result = fallback(language, question)
    else:
        result = cached_glossary(question.strip(), language).model_copy(deep=True)
    # Freshness is evaluated even for cached text, so long-running workers cannot hide expiry.
    if any(stale({"last_verified": source.last_verified}) for source in result.sources):
        result.confidence = "Low"
        result.needs_official_check = True
    result.latency_ms = round((time.perf_counter() - start) * 1000, 2)
    logging.getLogger("sahaya").info(
        json.dumps(
            {
                "event": "explanation",
                "provider": result.provider,
                "latency_ms": result.latency_ms,
                "api_tokens": 0 if result.provider == "grounded-local" else None,
                "api_cost_usd": 0 if result.provider == "grounded-local" else None,
            }
        )
    )
    return result
