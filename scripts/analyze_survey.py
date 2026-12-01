"""Analyse supplied responses only. Missing input creates an EMPTY template, never fake rows."""

import argparse
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES = {
    "welfare": [
        "application_experience",
        "eligibility_clarity",
        "document_difficulty",
        "reason_for_stopping",
    ],
    "tax": [
        "terms_understanding",
        "tax_applicability",
        "estimate_confidence",
        "deadline_awareness",
        "payment_steps",
    ],
    "loans": [
        "interest_emi_understanding",
        "fees_understanding",
        "document_readiness",
        "repayment_clarity",
        "comparison_difficulty",
    ],
    "digital": [
        "preferred_language",
        "online_comfort",
        "help_sources",
        "trust",
        "privacy_concerns",
    ],
}
COLUMNS = [f"{theme}_{question}" for theme, questions in THEMES.items() for question in questions]


def analyse(input_path: Path, output_dir: Path):
    input_path.parent.mkdir(parents=True, exist_ok=True)
    if not input_path.exists():
        with input_path.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerow(COLUMNS)
    with input_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing survey columns: " + ", ".join(sorted(missing)))
        rows = []
        for number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Row {number} has extra CSV cells. Check commas and quoting.")
            normalised = {column: (row.get(column) or "").strip() for column in COLUMNS}
            if any(normalised.values()):
                rows.append(normalised)
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "SURVEY_FINDINGS.md"
    if not rows:
        output.write_text(
            "# Survey findings\n\nNo real response rows have been supplied. The CSV contains column headers only. "
            "Counts, percentages, charts and research insights are unavailable. "
            "Run this script again after adding consented, anonymised responses.\n",
            encoding="utf-8",
        )
        return {"responses": 0}
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    charts = output_dir / "survey-charts"
    charts.mkdir(exist_ok=True)
    result = [
        "# Survey findings",
        "",
        f"Real supplied response rows: {len(rows)}. "
        "Each percentage uses non-empty responses to that question as its denominator.",
        "",
    ]
    insights = []
    features = {
        "welfare": ("Clear preparation steps", "Rule explanations and checklist"),
        "tax": ("Understand terminology before decisions", "Source-linked tax explanations"),
        "loans": ("See the cost of borrowing", "EMI and fee comparison"),
        "digital": (
            "Accessible, understandable assistance",
            "Language, voice and consent controls",
        ),
    }
    for theme, questions in THEMES.items():
        result.extend(
            [
                f"## {theme.title()}",
                "",
                "| Question | Answer | Count | Non-empty n | Percent |",
                "| --- | --- | ---: | ---: | ---: |",
            ]
        )
        for question in questions:
            column = f"{theme}_{question}"
            counts = Counter(row[column].strip() for row in rows if row[column].strip())
            n = sum(counts.values())
            for answer, count in counts.most_common():
                safe = answer.replace("|", "\\|").replace("\n", " ")
                result.append(f"| {question} | {safe} | {count} | {n} | {count / n * 100:.1f}% |")
            if counts:
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.barh(list(counts), list(counts.values()), color="#176b54")
                ax.set_xlabel("Response count")
                ax.set_title(column.replace("_", " "))
                fig.tight_layout()
                fig.savefig(charts / f"{column}.png", dpi=140)
                plt.close(fig)
                if not any(insight[0] == theme for insight in insights):
                    top, count = counts.most_common(1)[0]
                    insights.append(
                        (
                            theme,
                            f"Most frequent answer to {question}: '{top}' ({count}/{n}).",
                            *features[theme],
                        )
                    )
        result.append("")
    result.extend(
        [
            "## Descriptive observations (not causal findings)",
            "",
            "| Theme | Observation from actual responses | Proposed user need | Related feature |",
            "| --- | --- | --- | --- |",
        ]
    )
    result.extend(
        "| " + " | ".join(str(v).replace("|", "\\|") for v in insight) + " |"
        for insight in insights
    )
    output.write_text("\n".join(result) + "\n", encoding="utf-8")
    return {"responses": len(rows), "observations": len(insights)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "data/survey/responses.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "docs")
    args = parser.parse_args()
    print(analyse(args.input, args.output))
