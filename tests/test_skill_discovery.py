import pytest

from app.services.skill_discovery import SkillError, get_skill, list_skills


def test_list_skills_only_returns_directories_with_skill_md(tmp_path):
    valid = tmp_path / "valid"
    valid.mkdir()
    (valid / "SKILL.md").write_text("# skill", encoding="utf-8")
    invalid = tmp_path / "invalid"
    invalid.mkdir()

    skills = list_skills(tmp_path)

    assert [skill.name for skill in skills] == ["valid"]


def test_get_skill_rejects_missing_skill_md(tmp_path):
    skill_dir = tmp_path / "missing"
    skill_dir.mkdir()

    with pytest.raises(SkillError):
        get_skill(tmp_path, "missing")
