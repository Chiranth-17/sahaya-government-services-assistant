from datetime import date

import pytest
from app.core.security import mask_pii
from app.schemas import EMIInput, Profile
from app.services.calculators import emi_estimate
from app.services.knowledge import knowledge_files, six_months_ago, stale, validate_path
from app.services.ocr import extract_fields, valid_field
from app.services.schemes import match_scheme


@pytest.mark.parametrize(
    "principal,rate,months,expected",
    [(12000, 0, 12, 1000), (1000, 12, 1, 1010), (100000, 12, 12, 8884.88)],
)
def test_known_emi_values(principal, rate, months, expected):
    result = emi_estimate(EMIInput(principal=principal, annual_rate=rate, months=months))
    assert result["emi"] == expected
    assert result["amortization"][-1]["balance"] == 0
    assert sum(row["principal"] for row in result["amortization"]) == pytest.approx(
        principal, abs=0.05
    )


def test_large_and_tiny_rate_no_cancellation():
    data = EMIInput(principal=100000, annual_rate=0.000001, months=600)
    result = emi_estimate(data)
    assert result["emi"] == 166.67 and result["total_interest"] >= 0
    result = emi_estimate(EMIInput(principal=1e9, annual_rate=100, months=600))
    assert result["amortization"][-1]["balance"] == 0
    for rate in (1e-100, 5e-324):
        result = emi_estimate(EMIInput(principal=12000, annual_rate=rate, months=12))
        assert result["emi"] == 1000 and result["total_interest"] == 0


def test_fee_cost():
    result = emi_estimate(
        EMIInput(principal=12000, annual_rate=0, months=12, processing_fee=500, other_charges=200)
    )
    assert result["effective_cost"] == 12700 and result["total_payable"] == 12000


@pytest.mark.parametrize("field", ["epfo_member", "esic_member", "income_tax_payer"])
def test_each_exclusion_rule(field):
    profile = {
        "age": 32,
        "unorganised_worker": True,
        "epfo_member": False,
        "esic_member": False,
        "income_tax_payer": False,
    }
    profile[field] = True
    assert match_scheme(Profile(**profile))["result"] == "Does not appear to match"


def test_non_worker_rule():
    assert (
        match_scheme(Profile(age=32, unorganised_worker=False))["result"]
        == "Does not appear to match"
    )


def test_knowledge_dates():
    assert six_months_ago(date(2026, 8, 31)) == date(2026, 2, 28)
    assert stale({"last_verified": "2026-05-30"}, date(2026, 11, 30)) is False
    assert stale({"last_verified": "2026-05-29"}, date(2026, 11, 30))
    assert stale({"last_verified": "2027-01-01"}, date(2026, 11, 30))
    assert stale({})
    assert not [error for path in knowledge_files() for error in validate_path(path)]


@pytest.mark.parametrize(
    "name,value,valid",
    [
        ("pan", "ABCDE1234F", True),
        ("pan", "bad", False),
        ("ifsc", "TEST0000001", True),
        ("ifsc", "TEST1000001", False),
        ("date", "2026-02-29", False),
        ("date", "2024-02-29", True),
        ("principal", "1,00,000.50", True),
        ("pincode", "560001", True),
        ("pincode", "000000", False),
    ],
)
def test_field_validators(name, value, valid):
    assert valid_field(name, value) == valid


def test_duplicate_field_is_uncertain():
    field = extract_fields("Name: A\nName: B", "id_proof", 0.99)[0]
    assert field["confidence"] < 0.8


def test_pii_masking():
    text = mask_pii("ABCDE1234F 0000 0000 0000 9876543210")
    assert "ABCDE1234F" not in text and "9876543210" not in text and "0000 0000 0000" not in text


def test_cached_explanation_freshness_rechecked(monkeypatch):
    from app.services import explainer

    explainer.cached_glossary.cache_clear()
    assert explainer.explain("EMI", "en").confidence == "Medium"
    monkeypatch.setattr(explainer, "stale", lambda entry: True)
    assert explainer.explain("EMI", "en").confidence == "Low"
