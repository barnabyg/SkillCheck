from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import PROJECT_ROOT
from app.models import EvaluationResult, RunArtifacts


def _template_environment() -> Environment:
    template_dir = PROJECT_ROOT / "app" / "templates"
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=select_autoescape(["html", "xml"]),
    )


def write_run_artifacts(output_dir: Path, result: EvaluationResult) -> RunArtifacts:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = result.timestamp.strftime("%Y%m%dT%H%M%SZ")
    safe_benchmark = result.benchmark_name.lower().replace(" ", "-")
    safe_skill = result.skill_name.lower().replace(" ", "-")
    base_name = f"{timestamp}-{safe_benchmark}-{safe_skill}"

    json_path = output_dir / f"{base_name}.json"
    html_path = output_dir / f"{base_name}.html"

    json_payload = result.model_dump(mode="json", by_alias=True)
    json_text = json.dumps(json_payload, indent=2)
    json_path.write_text(json_text, encoding="utf-8")

    css_text = (PROJECT_ROOT / "app" / "static" / "styles.css").read_text(encoding="utf-8")
    template = _template_environment().get_template("report.html")
    html_text = template.render(
        result=result,
        json_text=json_text,
        json_filename=json_path.name,
        html_filename=html_path.name,
        standalone=True,
        inline_css=css_text,
    )
    html_path.write_text(html_text, encoding="utf-8")

    return RunArtifacts(result=result, json_path=str(json_path), html_path=str(html_path))
