from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from app.models import Benchmark


class BenchmarkError(Exception):
    """Raised when a benchmark cannot be loaded or validated."""


def list_benchmarks(directory: Path) -> list[str]:
    if not directory.exists():
        return []
    return sorted(path.name for path in directory.glob("*.json") if path.is_file())


def load_benchmark(directory: Path, filename: str) -> Benchmark:
    path = (directory / filename).resolve()
    if path.parent != directory.resolve():
        raise BenchmarkError("Benchmark path is outside the configured directory")
    if not path.exists() or not path.is_file():
        raise BenchmarkError(f"Benchmark file not found: {filename}")

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise BenchmarkError(f"Benchmark file cannot be read: {filename}") from exc
    except json.JSONDecodeError as exc:
        raise BenchmarkError(f"Benchmark file is invalid JSON: {filename}") from exc

    try:
        return Benchmark.model_validate(payload)
    except ValidationError as exc:
        raise BenchmarkError(f"Benchmark file is invalid: {filename}") from exc
