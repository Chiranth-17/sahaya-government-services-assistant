"""Separate text-parser results from actual image OCR. Never report skipped work as accurate."""

import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.services.ocr import OCRError, extract_fields, extract_text  # noqa: E402


def main():
    samples = ROOT / "data/samples"
    manifest = json.loads((samples / "manifest.json").read_text(encoding="utf-8"))
    groups = defaultdict(
        lambda: {"correct": 0, "expected": 0, "extra": 0, "documents": 0, "skipped": 0}
    )
    notes = set()
    for sample in manifest:
        key = (sample["pipeline"], sample["document_type"], sample["language"])
        group = groups[key]
        try:
            path = samples / sample["file"]
            text, confidence = extract_text(path.read_bytes(), path.suffix, sample["language"])
        except OCRError as exc:
            group["skipped"] += 1
            notes.add(str(exc))
            continue
        actual = {
            f["name"]: f["value"] for f in extract_fields(text, sample["document_type"], confidence)
        }
        expected = json.loads((samples / sample["truth"]).read_text(encoding="utf-8"))
        group["documents"] += 1
        group["correct"] += sum(actual.get(key) == value for key, value in expected.items())
        group["expected"] += len(expected)
        group["extra"] += len(set(actual) - set(expected))
    lines = [
        "# Document extraction evaluation",
        "",
        "Automatically measured on synthetic fixtures only. "
        "Exact field/value matching; accuracy = correct expected fields / total expected fields. "
        "Text parsing is NOT image OCR. No production accuracy claim is made.",
        "",
        f"Tesseract on PATH: {bool(shutil.which('tesseract'))}. Kannada/Hindi raster accuracy is unmeasured; "
        "multilingual text-parser fixtures do not measure script recognition.",
        "",
        "| Pipeline | Document type | Language | Docs run | Skipped | Correct / expected | Extra fields | Accuracy |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for key, group in sorted(groups.items()):
        accuracy = (
            f"{group['correct'] / group['expected']:.1%}" if group["expected"] else "Not measured"
        )
        lines.append(
            f"| {' | '.join(key)} | {group['documents']} | {group['skipped']} | "
            f"{group['correct']} / {group['expected']} | {group['extra']} | {accuracy} |"
        )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            *[f"- {note}" for note in sorted(notes)],
            "- Small, clean synthetic samples are not representative of camera photos or real documents.",
            "- Real documents require explicit consent and an independently labelled evaluation set.",
        ]
    )
    (ROOT / "docs/OCR_EVAL.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Wrote docs/OCR_EVAL.md from measured runs.")


if __name__ == "__main__":
    main()
