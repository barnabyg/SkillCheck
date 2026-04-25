from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse

from app.config import AppSettings
from app.services.benchmark_loader import BenchmarkError, list_benchmarks, load_benchmark
from app.services.evaluator import evaluate_benchmark
from app.services.report_writer import write_run_artifacts
from app.services.skill_discovery import SkillError, get_skill, list_skills

router = APIRouter()


def _settings_from_request(request: Request) -> AppSettings:
    return request.app.state.settings


def _render_index(
    request: Request,
    *,
    error: str | None = None,
    selected_benchmark: str | None = None,
    selected_skill: str | None = None,
) -> HTMLResponse:
    settings = _settings_from_request(request)
    templates = request.app.state.templates
    context = {
        "request": request,
        "benchmarks": list_benchmarks(settings.benchmark_dir),
        "skills": list_skills(settings.skill_dir),
        "error": error,
        "selected_benchmark": selected_benchmark,
        "selected_skill": selected_skill,
    }
    return templates.TemplateResponse(request, "index.html", context)


@router.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return _render_index(request)


@router.post("/runs", response_class=HTMLResponse)
def run_evaluation(
    request: Request,
    benchmark_name: str = Form(...),
    skill_name: str = Form(...),
) -> HTMLResponse:
    settings = _settings_from_request(request)
    templates = request.app.state.templates

    try:
        benchmark = load_benchmark(settings.benchmark_dir, benchmark_name)
        skill = get_skill(settings.skill_dir, skill_name)
    except (BenchmarkError, SkillError) as exc:
        return _render_index(
            request,
            error=str(exc),
            selected_benchmark=benchmark_name,
            selected_skill=skill_name,
        )

    try:
        result = evaluate_benchmark(settings, benchmark, skill)
        artifacts = write_run_artifacts(settings.output_dir, result)
    except Exception as exc:  # noqa: BLE001
        return _render_index(
            request,
            error=f"Evaluation failed: {exc}",
            selected_benchmark=benchmark_name,
            selected_skill=skill_name,
        )

    json_rel_path = Path(artifacts.json_path).name
    html_rel_path = Path(artifacts.html_path).name
    json_text = json.dumps(result.model_dump(mode="json", by_alias=True), indent=2)

    return templates.TemplateResponse(
        request,
        "report.html",
        {
            "request": request,
            "result": result,
            "json_text": json_text,
            "json_filename": json_rel_path,
            "html_filename": html_rel_path,
            "standalone": False,
            "inline_css": "",
        },
    )
