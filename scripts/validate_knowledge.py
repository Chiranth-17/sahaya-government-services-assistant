import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.services.knowledge import knowledge_files, validate_path  # noqa: E402


def main():
    errors = [error for path in knowledge_files() for error in validate_path(path)]
    if errors:
        print("\n".join(errors))
        return 1
    print(
        "Metadata/schema/freshness validation passed. Tax values remain TODO; native review pending."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
