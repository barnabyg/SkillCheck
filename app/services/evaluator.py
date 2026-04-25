from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from app.config import AppSettings
from app.models import Benchmark, CaseResult, EvaluationResult, SkillDescriptor
from app.services.judge import JudgeError, judge_answer
from app.services.skill_runner import run_skill_case


def evaluate_benchmark(
    settings: AppSettings,
    benchmark: Benchmark,
    skill: SkillDescriptor,
) -> EvaluationResult:
    case_results: list[CaseResult] = []

    for case in benchmark.cases:
        execution = run_skill_case(
            command_template=settings.skill_command_template,
            skill_path=Path(skill.path),
            case=case,
            timeout_seconds=settings.skill_timeout_seconds,
        )

        if not execution.succeeded:
            case_results.append(
                CaseResult(
                    id=case.id,
                    score=0,
                    skillExecutionSucceeded=False,
                    skillAnswer=execution.answer,
                    error=execution.error,
                )
            )
            continue

        try:
            judge_result = judge_answer(
                api_key=settings.openai_api_key,
                judge_model=settings.judge_model,
                model_answers=case.model_answers,
                skill_answer=execution.answer,
                timeout_seconds=settings.judge_timeout_seconds,
            )
            score = judge_result.score
            error = None
        except JudgeError as exc:
            score = 0
            error = str(exc)

        case_results.append(
            CaseResult(
                id=case.id,
                score=score,
                skillExecutionSucceeded=True,
                skillAnswer=execution.answer,
                error=error,
            )
        )

    total_cases = len(case_results)
    average_score = sum(case.score for case in case_results) / total_cases if total_cases else 0.0

    return EvaluationResult(
        benchmarkName=benchmark.benchmark_name,
        skillName=skill.name,
        judgeModel=settings.judge_model,
        timestamp=datetime.now(UTC),
        totalCases=total_cases,
        averageScore=round(average_score, 2),
        cases=case_results,
    )
