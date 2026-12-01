from ..schemas import Profile
from .knowledge import read, stale


def match_scheme(profile: Profile) -> dict:
    scheme = read("schemes/eshram.json")
    reasons = []
    for rule in scheme["eligibility_rules"]:
        value = getattr(profile, rule["field"])
        matched = None
        if value is not None and rule.get("status") != "conflicting":
            if rule["operator"] == "gte":
                matched = value >= rule["value"]
            elif rule["operator"] == "eq":
                matched = value == rule["value"]
        # A conflicting upper age criterion must never reject a person.
        if rule.get("status") == "conflicting" and value is not None and value <= rule["value"]:
            matched = True
        reason = rule["description"]
        if value is None:
            reason = "Please provide this detail. " + reason
        elif matched is None:
            reason = "Official sources differ; please check with e-Shram. " + reason
        reasons.append({"field": rule["field"], "rule": rule, "reason": reason, "matched": matched})
    states = [item["matched"] for item in reasons]
    if False in states:
        result, group = "Does not appear to match", "does_not_appear_to_match"
    elif None in states:
        result, group = "Needs more information", "needs_more_information"
    else:
        result, group = "Likely match", "likely_match"
    groups = {"likely_match": [], "needs_more_information": [], "does_not_appear_to_match": []}
    groups[group].append({"id": scheme["id"], "name": scheme["name"], "reasons": reasons})
    return {
        "result": result,
        "groups": groups,
        "reasons": reasons,
        "scheme": scheme,
        "confidence": "Low" if stale(scheme) or scheme["status"] != "verified" else "High",
        "needs_official_check": True,
    }


def checklist(service: str):
    if service == "welfare":
        source = read("schemes/eshram.json")
        documents, steps = source["required_documents"], source["apply_steps"]
    elif service == "tax":
        source = read("tax/rules_2026-27.json")
        documents, steps = source["required_documents"], source["payment_steps"]
    else:
        source = read("loans/terms.json")
        documents, steps = source["required_documents"], source["steps"]
    return {
        "service": service,
        "documents": documents,
        "steps": steps,
        "official_url": source["official_url"],
        "source_url": source["source_url"],
        "last_verified": source["last_verified"],
        "confidence": "Low" if stale(source) or source.get("status") != "verified" else "High",
    }
