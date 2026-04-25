from __future__ import annotations

from textwrap import dedent

from app.models import JudgeResult


class JudgeError(Exception):
    """Raised when the LLM judge fails or returns invalid output."""


def build_judge_prompt(model_answers: list[str], skill_answer: str) -> str:
    joined_answers = "\n".join(f"- {answer}" for answer in model_answers)
    return dedent(
        f"""
        You are scoring a Java code review answer against expected answer coverage.

        Score the skill answer on this scale:
        1 = very poor
        2 = weak
        3 = adequate
        4 = good
        5 = excellent

        Important rules:
        - Judge coverage of the expected substance.
        - Do not require exact wording.
        - Do not reward unsupported extra detail.
        - Return only a single integer from 1 to 5.

        Expected answer coverage:
        {joined_answers}

        Skill answer:
        {skill_answer}
        """
    ).strip()


def parse_judge_score(raw_response: str) -> int:
    cleaned = raw_response.strip()
    if cleaned in {"1", "2", "3", "4", "5"}:
        return int(cleaned)
    raise JudgeError(f"Judge response is not a valid score: {raw_response!r}")


def judge_answer(
    *,
    api_key: str | None,
    judge_model: str,
    model_answers: list[str],
    skill_answer: str,
    timeout_seconds: int,
) -> JudgeResult:
    if not api_key:
        raise JudgeError("OPENAI_API_KEY is not configured")

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise JudgeError("openai package is not installed") from exc

    client = OpenAI(api_key=api_key, timeout=timeout_seconds)
    prompt = build_judge_prompt(model_answers, skill_answer)

    try:
        response = client.responses.create(
            model=judge_model,
            input=prompt,
        )
    except Exception as exc:  # noqa: BLE001
        raise JudgeError(f"Judge API call failed: {exc}") from exc

    raw_response = getattr(response, "output_text", "").strip()
    if not raw_response:
        raise JudgeError("Judge API returned an empty response")

    score = parse_judge_score(raw_response)
    return JudgeResult(score=score, raw_response=raw_response)
