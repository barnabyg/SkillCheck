# SkillCheck

SkillCheck is a local FastAPI web app for evaluating a Claude Skill that performs Java code reviews.

## What It Does

1. Lists available benchmark JSON files.
2. Lists available skill folders containing `SKILL.md`.
3. Runs the selected skill command once per benchmark case.
4. Judges each answer with a configured OpenAI model.
5. Writes a JSON result file and an HTML report.
6. Displays the report in the browser.

## Setup

1. Create and activate a Python 3.11 virtual environment.
2. Install dependencies:

```powershell
pip install -e .[dev]
```

3. Set the OpenAI API key:

```powershell
$env:OPENAI_API_KEY = "your-key"
```

4. Run the app:

```powershell
uvicorn app.main:app --reload
```

5. Open `http://127.0.0.1:8000`.

## Configuration

The app loads `config.json` by default. Override the path with `SKILLCHECK_CONFIG`.

Supported settings:

1. `benchmark_dir`
2. `skill_dir`
3. `output_dir`
4. `judge_model`
5. `skill_command_template`
6. `skill_timeout_seconds`
7. `judge_timeout_seconds`

The skill command is executed through PowerShell with these environment variables available:

1. `SKILLCHECK_CASE_ID`
2. `SKILLCHECK_QUESTION`
3. `SKILLCHECK_CODE`
4. `SKILLCHECK_SKILL_PATH`
5. `SKILLCHECK_INPUT_JSON_PATH`

The command template also supports PowerShell-safe placeholders:

1. `{case_id}`
2. `{question}`
3. `{code}`
4. `{skill_path}`
5. `{input_json_path}`

## Local Sample Run

The repository includes:

1. `benchmarks/sample-benchmark.json`
2. `skills/sample-java-review-skill/SKILL.md`
3. `scripts/mock_skill.py`

This sample flow is useful for verifying benchmark loading and skill execution. The judge step still requires a valid OpenAI API key.

## Testing

Run tests with:

```powershell
pytest
```

Run lint with:

```powershell
ruff check .
```
