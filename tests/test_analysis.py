import csv

from scripts.analyze_survey import COLUMNS, analyse


def test_missing_survey_creates_only_empty_template(tmp_path):
    source = tmp_path / "input/responses.csv"
    result = analyse(source, tmp_path / "output")
    assert result["responses"] == 0
    with source.open(encoding="utf-8") as stream:
        rows = list(csv.reader(stream))
    assert len(rows) == 1 and rows[0] == COLUMNS
    assert "No real response" in (tmp_path / "output/SURVEY_FINDINGS.md").read_text()
