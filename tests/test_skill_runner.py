from app.models import ReviewCase
from app.services.skill_runner import run_skill_case


def test_run_skill_case_captures_stdout(tmp_path):
    skill_path = tmp_path / "skill"
    skill_path.mkdir()

    case = ReviewCase(
        id="case-1",
        question="q",
        code="c",
        modelAnswers=["a"],
    )

    result = run_skill_case(
        command_template="Write-Output 'hello world'",
        skill_path=skill_path,
        case=case,
        timeout_seconds=5,
    )

    assert result.succeeded is True
    assert result.answer == "hello world"


def test_run_skill_case_handles_non_zero_exit(tmp_path):
    skill_path = tmp_path / "skill"
    skill_path.mkdir()
    case = ReviewCase(id="case-1", question="q", code="c", modelAnswers=["a"])

    result = run_skill_case(
        command_template="Write-Error 'bad'; exit 1",
        skill_path=skill_path,
        case=case,
        timeout_seconds=5,
    )

    assert result.succeeded is False
    assert "bad" in result.error
