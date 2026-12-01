import calendar
import json
from datetime import date
from functools import lru_cache
from pathlib import Path

from ..core.config import ROOT

KNOWLEDGE = ROOT / "knowledge"


def six_months_ago(today: date) -> date:
    month = today.month - 6
    year = today.year
    if month <= 0:
        month += 12
        year -= 1
    return date(year, month, min(today.day, calendar.monthrange(year, month)[1]))


def stale(entry: dict, today: date | None = None) -> bool:
    today = today or date.today()
    try:
        verified = date.fromisoformat(entry["last_verified"])
        return verified < six_months_ago(today) or verified > today
    except (KeyError, ValueError, TypeError):
        return True


@lru_cache(maxsize=16)
def read(relative: str) -> dict | list:
    return json.loads((KNOWLEDGE / relative).read_text(encoding="utf-8"))


def all_knowledge():
    return {
        "scheme": read("schemes/eshram.json"),
        "tax": read("tax/rules_2026-27.json"),
        "loans": read("loans/terms.json"),
        "glossary": read("glossary/terms.json"),
    }


def knowledge_files():
    return [
        p
        for folder in ("schemes", "tax", "loans", "glossary", "forms")
        for p in (KNOWLEDGE / folder).glob("*.json")
    ]


def validate_path(path: Path):
    import jsonschema

    schema = json.loads((KNOWLEDGE / "schema.json").read_text(encoding="utf-8"))
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data if isinstance(data, list) else [data]
    errors = []
    for entry in entries:
        try:
            jsonschema.validate(entry, schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"{path.name}: {exc.message}")
        if stale(entry):
            errors.append(f"{path.name}: {entry.get('id', '')} has missing, future or stale date")
    return errors
