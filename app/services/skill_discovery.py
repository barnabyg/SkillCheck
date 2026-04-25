from __future__ import annotations

from pathlib import Path

from app.models import SkillDescriptor


class SkillError(Exception):
    """Raised when a skill folder is invalid."""


def list_skills(directory: Path) -> list[SkillDescriptor]:
    if not directory.exists():
        return []

    skills: list[SkillDescriptor] = []
    for path in sorted(directory.iterdir()):
        if path.is_dir() and (path / "SKILL.md").exists():
            skills.append(SkillDescriptor(name=path.name, path=str(path.resolve())))
    return skills


def get_skill(directory: Path, name: str) -> SkillDescriptor:
    selected = (directory / name).resolve()
    if selected.parent != directory.resolve():
        raise SkillError("Skill path is outside the configured directory")
    if not selected.exists() or not selected.is_dir():
        raise SkillError(f"Skill folder not found: {name}")
    if not (selected / "SKILL.md").exists():
        raise SkillError(f"Skill folder does not contain SKILL.md: {name}")
    return SkillDescriptor(name=selected.name, path=str(selected))
