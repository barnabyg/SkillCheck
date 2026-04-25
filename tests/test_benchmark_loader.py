import json

import pytest

from app.services.benchmark_loader import BenchmarkError, list_benchmarks, load_benchmark


def test_list_benchmarks_filters_json_files(tmp_path):
    (tmp_path / "one.json").write_text("{}", encoding="utf-8")
    (tmp_path / "two.txt").write_text("x", encoding="utf-8")

    assert list_benchmarks(tmp_path) == ["one.json"]


def test_load_benchmark_reads_valid_file(tmp_path):
    payload = {
        "benchmarkName": "Bench",
        "cases": [
            {
                "id": "case-1",
                "question": "q",
                "code": "c",
                "modelAnswers": ["a"],
            }
        ],
    }
    (tmp_path / "bench.json").write_text(json.dumps(payload), encoding="utf-8")

    benchmark = load_benchmark(tmp_path, "bench.json")

    assert benchmark.benchmark_name == "Bench"
    assert benchmark.cases[0].model_answers == ["a"]


def test_load_benchmark_rejects_invalid_structure(tmp_path):
    (tmp_path / "bench.json").write_text(
        '{"benchmarkName": "Bench", "cases": []}',
        encoding="utf-8",
    )

    with pytest.raises(BenchmarkError):
        load_benchmark(tmp_path, "bench.json")
