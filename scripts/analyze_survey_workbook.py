"""Summarise the supplied Google Forms workbook without publishing row-level data.

The repeated full-response fingerprint is quarantined, not silently dropped. The
remaining rows are called 'unflagged', not verified humans or target users.
"""

import argparse
import hashlib
from collections import Counter
from datetime import datetime
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/survey/source_responses.xlsx"
REPORT = ROOT / "docs/SURVEY_FINDINGS.md"
CHARTS = ROOT / "docs/survey-charts"

QUESTIONS = {
    "welfare": [4, 5, 6, 7],
    "tax": [8, 9, 10, 11, 12, 17],
    "loans": [],  # This workbook asks no direct loan/EMI or lender-fee questions.
    "digital access and trust": [13, 14, 15, 16, 18, 19, 20, 21],
}
MULTI = {6, 9, 13, 18, 21}


def load_rows(path: Path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    if len(book.worksheets) != 1:
        raise ValueError("Expected one Forms response sheet.")
    sheet = book.worksheets[0]
    rows = sheet.values
    headers = next(rows)
    if len(headers) != 23 or headers[0] != "Timestamp" or headers[2] != "What is your occupation?":
        raise ValueError("The form columns changed. Review the analysis mapping first.")
    responses = [tuple(row[:23]) for row in rows if any(value is not None for value in row)]
    book.close()
    return headers, responses


def fingerprint(row):
    return tuple(str(value or "").strip() for value in row[2:23])


def split_answers(value, multi):
    text = str(value or "").strip()
    return (
        [part.strip() for part in text.split(",") if part.strip()]
        if multi
        else ([text] if text else [])
    )


def distribution(rows, index):
    answers = [split_answers(row[index], index in MULTI) for row in rows]
    denominator = sum(bool(items) for items in answers)
    counts = Counter(item for items in answers for item in set(items))
    return denominator, counts


def fmt_count(count, denominator):
    return (
        f"{count}/{denominator} ({count / denominator * 100:.1f}%)"
        if denominator
        else "not measured"
    )


def publishable_counts(counts):
    # Avoid publishing rare free-text selections that could identify a person.
    shown = Counter({answer: count for answer, count in counts.items() if count >= 3})
    hidden = sum(count for count in counts.values() if count < 3)
    if hidden:
        shown["Other / low-count answers (<3 each)"] = hidden
    return shown


def chart(rows, name, index):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    _, counts = distribution(rows, index)
    counts = publishable_counts(counts)
    top = counts.most_common(6)
    if not top:
        return
    labels, values = zip(*reversed(top), strict=True)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.barh(range(len(labels)), values, color="#176b54")
    ax.set_yticks(
        range(len(labels)),
        labels=[label if len(label) <= 50 else label[:47] + "…" for label in labels],
    )
    ax.set_xlabel("Unflagged responses selecting answer")
    ax.set_xlim(0, max(values) * 1.12)
    ax.set_title(name)
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(CHARTS / (name.lower().replace(" ", "_") + ".png"), dpi=150)
    plt.close(fig)


def main(path: Path = SOURCE, report: Path = REPORT):
    headers, rows = load_rows(path)
    if not rows:
        raise ValueError("Workbook has no response rows.")
    patterns = Counter(fingerprint(row) for row in rows)
    largest, largest_n = patterns.most_common(1)[0]
    # Several variants share the same junk occupation and language. Quarantine
    # this full campaign, while retaining all rows in the source for audit.
    campaign = [
        row
        for row in rows
        if str(row[2] or "").strip().casefold() == "your mom"
        and str(row[19] or "").strip().casefold() == "yo mom"
    ]
    suspicious = largest_n >= 100 and largest_n / len(rows) > 0.5 and len(campaign) > len(rows) / 2
    flagged = campaign if suspicious else []
    usable = [row for row in rows if row not in flagged]
    if not usable:
        raise ValueError("No unflagged responses remain; report must not imply findings.")
    dates = [row[0] for row in rows if isinstance(row[0], datetime)]
    flag_dates = [row[0] for row in flagged if isinstance(row[0], datetime)]
    n = len(usable)
    occ_n, occupation = distribution(usable, 2)

    def combined(index, options):
        denominator, counts = distribution(usable, index)
        return sum(counts[option] for option in options), denominator

    welfare_stop = combined(7, ["Yes", "Maybe"])
    form_hard = combined(5, ["Moderate", "Difficult", "Very difficult"])
    tax_hard = combined(8, ["Somewhat difficult", "Sometimes difficult", "Very difficult"])
    scan_help = combined(15, ["Useful", "Very useful"])
    trust_source = combined(21, ["Information from official government sources"])
    language = combined(19, ["Regional Language", "Kannada"])
    chart(usable, "Welfare form difficulty", 5)
    chart(usable, "Tax information difficulty", 8)
    chart(usable, "Online service comfort", 14)
    chart(usable, "Preferred language", 19)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    lines = [
        "# Survey findings from supplied response workbook",
        "",
        "Source: local `data/survey/source_responses.xlsx`; sheet `Form Responses 1`. "
        "The source workbook is kept locally and ignored by Git. This report contains only aggregate counts.",
        f"Source SHA-256: `{digest}`.",
        "The separately supplied chart document is reviewed in [SURVEY_DOCUMENT_REVIEW.md](SURVEY_DOCUMENT_REVIEW.md); its 105–111-answer snapshot is not pooled with this workbook.",
        "",
        f"- Total non-empty response rows: **{len(rows):,}**. Date range: {min(dates):%Y-%m-%d} to {max(dates):%Y-%m-%d}.",
        f"- Quarantined repeated campaign: **{len(flagged):,}** ({len(flagged) / len(rows) * 100:.1f}% of rows). "
        + (
            f"Those rows arrived between {min(flag_dates):%Y-%m-%d %H:%M} and {max(flag_dates):%H:%M} "
            "and repeated an implausible occupation/language answer across the questionnaire. "
            if flagged
            else ""
        )
        + "They are retained in the source workbook for audit but excluded from the descriptive tables below.",
        f"- Unflagged rows analysed: **{n}**. These are **not verified unique people**, a representative sample, or evidence of informed consent. "
        "The form records no consent field or recruitment method. Email cells are empty; timestamps and free text are not published.",
        f"- Occupation among unflagged rows: students {occupation['Student']}/{occ_n}; only "
        f"{occ_n - occupation['Student']} gave other occupation labels. This does not validate the target gig-worker persona.",
        "",
        "Percentages below use non-empty answers to each question. Multiple-choice questions can total above 100% "
        "because a person may select several options. Counts are descriptive only.",
        "",
        "## Four cautious insights and design implications",
        "",
        "| Observation from unflagged rows | User need suggested | Relevant prototype feature |",
        "| --- | --- | --- |",
        f"| {fmt_count(*form_hard)} described welfare forms as at least moderately difficult; "
        f"{fmt_count(*welfare_stop)} said they had stopped or maybe stopped because the process was complex. | "
        "Clear, paced preparation and explicit rule explanations. | Seven-step welfare guide and document checklist. |",
        f"| {fmt_count(*tax_hard)} found tax information sometimes, somewhat or very difficult. | "
        "Plain language and links to current official tax rules. | Source-linked glossary; estimate stays disabled until rules are verified. |",
        f"| {fmt_count(*scan_help)} considered document scanning useful or very useful. | "
        "Save typing while retaining control over errors. | OCR with per-field correction and explicit confirmation. |",
        f"| {fmt_count(*language)} chose Kannada or regional language; {fmt_count(*trust_source)} selected official sources as a trust factor. | "
        "Language choice and visible provenance. | English/Kannada/Hindi interface, official source/date/confidence, native-review flag. |",
        "",
        "## Question distributions",
        "",
        "![Welfare form difficulty](survey-charts/welfare_form_difficulty.png)",
        "",
        "![Tax information difficulty](survey-charts/tax_information_difficulty.png)",
        "",
        "![Online service comfort](survey-charts/online_service_comfort.png)",
        "",
        "![Preferred language](survey-charts/preferred_language.png)",
        "",
    ]
    for theme, indices in QUESTIONS.items():
        lines.extend([f"### {theme.title()}", ""])
        if not indices:
            lines.append(
                "**No direct loan questions were asked.** This workbook cannot support claims about loan interest, "
                "EMI, processing fees, repayment or offer comparison. Those module requirements came from the project brief, "
                "not this survey.\n"
            )
            continue
        for index in indices:
            denominator, counts = distribution(usable, index)
            counts = publishable_counts(counts)
            lines.extend(
                [
                    f"**{headers[index].strip()}** — answered n={denominator}",
                    "",
                    "| Answer | Count | Percent of answered |",
                    "| --- | ---: | ---: |",
                ]
            )
            for answer, count in counts.most_common():
                safe = answer.replace("|", "\\|").replace("\n", " ")
                lines.append(f"| {safe} | {count} | {count / denominator * 100:.1f}% |")
            lines.append("")
    lines.extend(
        [
            "## Method and limits",
            "",
            "A full-response fingerprint excludes timestamp and email. A large repeated fingerprint and shared junk "
            "occupation/language values identify an anomalous campaign. All rows with both junk values are quarantined "
            "only when the leading fingerprint occurs at least 100 times, covers more than half the workbook, and the "
            "shared-value campaign also covers more than half. The 6,737-row campaign is therefore removed; no other row is silently excluded. "
            "This rule identifies a pattern, not the identity or intent of a respondent.",
            "",
            "The remaining 38 rows are mostly students, are self-reported, and have no recorded sampling or consent method. "
            "The same person could submit more than once. Avoid population claims, causal conclusions and claims about gig workers. "
            "Some questions ask about usefulness rather than actual task success. Welfare 'Maybe' is distinct from a confirmed stop.",
            "",
            "No direct questions covered whether tax applies, actual deadlines, payment steps or loans/EMI. "
            "Do not treat unanswered themes as measured. Free-text suggestions were omitted to avoid identifying or "
            "inappropriate content. Charts use only unflagged rows.",
        ]
    )
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(
        f"Analysed {len(rows)} rows; quarantined {len(flagged)} repeated rows; reported {n} unflagged rows."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=REPORT)
    args = parser.parse_args()
    main(args.input, args.output)
