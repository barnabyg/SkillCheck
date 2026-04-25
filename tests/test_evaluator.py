from app.config import AppSettings
from app.models import Benchmark, SkillDescriptor
from app.services import evaluator


def test_evaluate_benchmark_aggregates_scores(monkeypatch, tmp_path):
    benchmark = Benchmark.model_validate(
        {
            "benchmarkName": "Bench",
            "cases": [
                {"id": "one", "question": "q1", "code": "c1", "modelAnswers": ["a1"]},
                {"id": "two", "question": "q2", "code": "c2", "modelAnswers": ["a2"]},
            ],
        }
    )
    settings = AppSettings(
        benchmark_dir=tmp_path / "benchmarks",
        skill_dir=tmp_path / "skills",
        output_dir=tmp_path / "results",
        judge_model="judge-model",
        skill_command_template="ignored",
        openai_api_key="key",
    )
    skill = SkillDescriptor(name="skill", path=str(tmp_path / "skills" / "skill"))

    monkeypatch.setattr(
        evaluator,
        "run_skill_case",
        lambda **kwargs: type(
            "Result",
            (),
            {"succeeded": True, "answer": "answer", "error": None},
        )(),
    )
    monkeypatch.setattr(
        evaluator,
        "judge_answer",
        lambda **kwargs: type("Judge", (), {"score": 4, "raw_response": "4"})(),
    )

    result = evaluator.evaluate_benchmark(settings, benchmark, skill)

    assert result.total_cases == 2
    assert result.average_score == 4.0
    assert all(case.score == 4 for case in result.cases)
