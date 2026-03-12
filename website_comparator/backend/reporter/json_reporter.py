"""Save a ComparisonResult as a JSON file."""

import json
from pathlib import Path

from backend.models.comparison import ComparisonResult


def save(result: ComparisonResult, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write(result.model_dump_json(indent=2))


def load(path: Path) -> ComparisonResult:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return ComparisonResult(**data)
