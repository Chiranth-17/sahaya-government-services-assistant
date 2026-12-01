from decimal import ROUND_HALF_UP, Decimal, localcontext

from ..schemas import EMIInput
from .knowledge import read, stale


def money(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def emi_estimate(data: EMIInput) -> dict:
    """Unrounded Decimal schedule; round only values displayed, not running balances."""
    with localcontext() as ctx:
        ctx.prec = 40
        principal = Decimal(str(data.principal))
        rate = Decimal(str(data.annual_rate)) / Decimal(1200)
        if rate:
            # Preserve 1+r even for the smallest accepted finite float rate.
            ctx.prec = max(40, -rate.adjusted() + 30)
        n = data.months
        factor = (1 + rate) ** n
        emi = principal / n if rate == 0 else principal * rate * factor / (factor - 1)
        balance = principal
        schedule = []
        total_interest = Decimal(0)
        for month in range(1, n + 1):
            interest = balance * rate
            payment = balance + interest if month == n else emi
            capital = payment - interest
            balance = max(Decimal(0), balance - capital)
            total_interest += interest
            schedule.append(
                {
                    "month": month,
                    "payment": money(payment),
                    "principal": money(capital),
                    "interest": money(interest),
                    "balance": money(balance),
                }
            )
        payable = principal + total_interest
        fees = Decimal(str(data.processing_fee)) + Decimal(str(data.other_charges))
    source = read("loans/terms.json")
    return {
        "label": "Indicative estimate",
        "emi": money(emi),
        "total_interest": money(total_interest),
        "total_payable": money(payable),
        "effective_cost": money(payable + fees),
        "formula": "EMI = P × r × (1+r)^n / ((1+r)^n − 1); r = annual rate / 1200. At 0%: P/n.",
        "inputs": data.model_dump(),
        "amortization": schedule,
        "assumptions": [
            "INR; fixed rate; monthly reducing balance; payments at month end.",
            "Fees are paid once, separately, and are not financed.",
            "Total cost = principal + interest + entered fees; this is not APR.",
            "No prepayment, late fees, rate changes or unentered taxes/insurance.",
            "Displayed amounts rounded to paise; lender rounding may differ.",
        ],
        "source_url": source["source_url"],
        "last_verified": source["last_verified"],
        "confidence": "Low" if stale(source) else "High",
    }


def tax_estimate(data, rules: dict):
    """Deliberately fail closed until a reviewed, complete ruleset is implemented."""
    # A partially filled slab table cannot account for rebates, surcharge, cess or rounding.
    # Do not silently enable an incomplete tax calculation by changing a status field.
    raise ValueError(
        "Tax figures are TODO. No estimate is available until the complete "
        "financial-year rules and official worked examples are reviewed."
    )
