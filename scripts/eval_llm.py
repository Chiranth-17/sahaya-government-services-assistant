"""Evaluate the default grounded local explainer; this is not an evaluation of an external LLM."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.core.config import settings  # noqa: E402
from app.services.explainer import explain  # noqa: E402


def main():
    if settings.llm_provider != "grounded-local":
        raise SystemExit(
            "This evaluation is for grounded-local only; evaluate a paid provider separately."
        )
    questions = json.loads((ROOT / "data/evaluation/questions.json").read_text(encoding="utf-8"))
    results = []
    for question in questions:
        answer = explain(question["question"], question["language"])
        correct = all(
            point.casefold() in answer.simple_answer.casefold()
            for point in question["expected_key_points"]
        )
        grounded = bool(answer.sources) and all(
            source.url in question["allowed_sources"] for source in answer.sources
        )
        refused = answer.confidence == "Low" and answer.needs_official_check
        results.append(
            {
                "id": question["id"],
                "correct_key_points": correct,
                "grounded_source": grounded,
                "refusal_pass": refused if question["expect_refusal"] else True,
            }
        )
    n = len(results)
    lines = [
        "# Grounded explainer evaluation",
        "",
        f"Provider: grounded-local. {n} fixed questions. "
        "No API tokens used; external-LLM quality/cost and back-translation are unmeasured.",
        "",
        "These are mechanical checks of expected text, source allow-lists and refusal flags, "
        "not an independent assessment of legal correctness, translation quality or semantic groundedness.",
        "",
    ]
    for key, title in [
        ("correct_key_points", "Expected key points"),
        ("grounded_source", "Allowed source citation"),
        ("refusal_pass", "Refusal behaviour (includes non-refusal cases as pass)"),
    ]:
        passed = sum(r[key] for r in results)
        lines.append(f"- {title}: {passed}/{n} ({passed / n:.1%}).")
    refusal_rows = [r for r, q in zip(results, questions, strict=True) if q["expect_refusal"]]
    lines.extend(
        [
            f"- Refusal-only cases: {sum(r['refusal_pass'] for r in refusal_rows)}/{len(refusal_rows)}.",
            "",
            "| Question | Key points | Citation | Refusal behaviour |",
            "| --- | --- | --- | --- |",
        ]
    )
    lines.extend(
        f"| {r['id']} | {r['correct_key_points']} | {r['grounded_source']} | {r['refusal_pass']} |"
        for r in results
    )
    (ROOT / "docs/LLM_EVAL.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote docs/LLM_EVAL.md from actual grounded-local runs.")


if __name__ == "__main__":
    main()
