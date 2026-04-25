from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class ReviewCase(BaseModel):
    id: str
    question: str
    code: str
    model_answers: list[str] = Field(alias="modelAnswers")

    @field_validator("model_answers")
    @classmethod
    def _validate_model_answers(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("modelAnswers must contain at least one answer")
        return value


class Benchmark(BaseModel):
    benchmark_name: str = Field(alias="benchmarkName")
    cases: list[ReviewCase]

    @field_validator("cases")
    @classmethod
    def _validate_cases(cls, value: list[ReviewCase]) -> list[ReviewCase]:
        if not value:
            raise ValueError("Benchmark must contain at least one case")
        return value


class SkillDescriptor(BaseModel):
    name: str
    path: str


class SkillExecutionResult(BaseModel):
    succeeded: bool
    answer: str = ""
    error: str | None = None


class JudgeResult(BaseModel):
    score: int
    raw_response: str


class CaseResult(BaseModel):
    id: str
    score: int
    skill_execution_succeeded: bool = Field(alias="skillExecutionSucceeded")
    skill_answer: str = Field(alias="skillAnswer")
    error: str | None = None


class EvaluationResult(BaseModel):
    benchmark_name: str = Field(alias="benchmarkName")
    skill_name: str = Field(alias="skillName")
    judge_model: str = Field(alias="judgeModel")
    timestamp: datetime
    total_cases: int = Field(alias="totalCases")
    average_score: float = Field(alias="averageScore")
    cases: list[CaseResult]


class RunArtifacts(BaseModel):
    result: EvaluationResult
    json_path: str
    html_path: str
