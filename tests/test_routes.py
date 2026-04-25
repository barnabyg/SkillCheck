from pathlib import Path

from fastapi.testclient import TestClient

from app.config import AppSettings
from app.main import create_app


def build_settings(tmp_path: Path) -> AppSettings:
    benchmark_dir = tmp_path / "benchmarks"
    skill_dir = tmp_path / "skills"
    output_dir = tmp_path / "results"
    benchmark_dir.mkdir()
    skill_dir.mkdir()
    output_dir.mkdir()

    (benchmark_dir / "bench.json").write_text(
        '{"benchmarkName":"Bench","cases":[{"id":"one","question":"q","code":"c","modelAnswers":["a"]}]}',
        encoding="utf-8",
    )
    skill = skill_dir / "sample-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text("# skill", encoding="utf-8")

    return AppSettings(
        benchmark_dir=benchmark_dir,
        skill_dir=skill_dir,
        output_dir=output_dir,
        judge_model="judge-model",
        skill_command_template="Write-Output 'skill answer'",
        openai_api_key=None,
    )


def test_index_page_renders(tmp_path):
    app = create_app(build_settings(tmp_path))

    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Run Evaluation" in response.text


def test_run_route_renders_report_when_judge_fails(tmp_path):
    app = create_app(build_settings(tmp_path))

    with TestClient(app) as client:
        response = client.post(
            "/runs",
            data={"benchmark_name": "bench.json", "skill_name": "sample-skill"},
        )

    assert response.status_code == 200
    assert "Evaluation Report" in response.text
    assert "OPENAI_API_KEY is not configured" in response.text
