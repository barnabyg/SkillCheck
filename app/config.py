from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config.json"


class AppSettings(BaseModel):
    benchmark_dir: Path = Field(default=PROJECT_ROOT / "benchmarks")
    skill_dir: Path = Field(default=PROJECT_ROOT / "skills")
    output_dir: Path = Field(default=PROJECT_ROOT / "results")
    judge_model: str = "gpt-5.4-mini"
    skill_command_template: str = "python scripts/mock_skill.py"
    skill_timeout_seconds: int = 30
    judge_timeout_seconds: int = 60
    openai_api_key: str | None = None

    @field_validator("benchmark_dir", "skill_dir", "output_dir", mode="before")
    @classmethod
    def _coerce_path(cls, value: str | Path) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        return path.resolve()

    @classmethod
    def load(cls, config_path: Path | None = None) -> "AppSettings":
        path = config_path or Path(os.getenv("SKILLCHECK_CONFIG", DEFAULT_CONFIG_PATH))
        raw_data: dict[str, object] = {}
        if path.exists():
            raw_data = json.loads(path.read_text(encoding="utf-8"))

        api_key = os.getenv("OPENAI_API_KEY") or raw_data.get("openai_api_key")
        settings = cls(**raw_data, openai_api_key=api_key)
        settings.ensure_directories()
        return settings

    def ensure_directories(self) -> None:
        self.benchmark_dir.mkdir(parents=True, exist_ok=True)
        self.skill_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def load_settings() -> AppSettings:
    return AppSettings.load()
