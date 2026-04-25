from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

from app.models import ReviewCase, SkillExecutionResult


def _to_powershell_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def run_skill_case(
    command_template: str,
    skill_path: Path,
    case: ReviewCase,
    timeout_seconds: int,
) -> SkillExecutionResult:
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as temp_file:
        json.dump(
            {
                "id": case.id,
                "question": case.question,
                "code": case.code,
                "modelAnswers": case.model_answers,
            },
            temp_file,
        )
        input_json_path = Path(temp_file.name)

    env = os.environ.copy()
    env["SKILLCHECK_CASE_ID"] = case.id
    env["SKILLCHECK_QUESTION"] = case.question
    env["SKILLCHECK_CODE"] = case.code
    env["SKILLCHECK_SKILL_PATH"] = str(skill_path)
    env["SKILLCHECK_INPUT_JSON_PATH"] = str(input_json_path)

    command = command_template.format(
        case_id=_to_powershell_literal(case.id),
        question=_to_powershell_literal(case.question),
        code=_to_powershell_literal(case.code),
        skill_path=_to_powershell_literal(str(skill_path)),
        input_json_path=_to_powershell_literal(str(input_json_path)),
    )

    try:
        completed = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                command,
            ],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            env=env,
            check=False,
        )
    except subprocess.TimeoutExpired:
        input_json_path.unlink(missing_ok=True)
        return SkillExecutionResult(succeeded=False, error="Skill command timed out")
    except OSError as exc:
        input_json_path.unlink(missing_ok=True)
        return SkillExecutionResult(succeeded=False, error=f"Skill command failed: {exc}")

    input_json_path.unlink(missing_ok=True)

    if completed.returncode != 0:
        stderr = completed.stderr.strip()
        error = stderr or f"Skill command exited with code {completed.returncode}"
        return SkillExecutionResult(succeeded=False, error=error)

    answer = completed.stdout.strip()
    return SkillExecutionResult(succeeded=True, answer=answer)
