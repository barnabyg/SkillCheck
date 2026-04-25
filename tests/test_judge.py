import pytest

from app.services.judge import JudgeError, build_judge_prompt, parse_judge_score


def test_build_judge_prompt_contains_inputs():
    prompt = build_judge_prompt(["expected"], "actual")

    assert "expected" in prompt
    assert "actual" in prompt


def test_parse_judge_score_accepts_valid_integer():
    assert parse_judge_score("4") == 4


def test_parse_judge_score_rejects_invalid_text():
    with pytest.raises(JudgeError):
        parse_judge_score("Score: 4")
