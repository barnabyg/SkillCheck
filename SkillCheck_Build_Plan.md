# SkillCheck Build Plan

## 1. Objective

Build a local MVP web app that:

1. Loads benchmark JSON files.
2. Discovers selectable Claude Skill folders.
3. Runs the selected skill once per benchmark case through a configurable shell command.
4. Sends model answers plus the skill answer to a configurable ChatGPT judge model.
5. Stores a JSON result file per run.
6. Generates and displays a simple HTML report.

The implementation should stay deliberately simple: Python, FastAPI, Jinja2, JSON files, no database.

## 2. Delivery Approach

Build the app in thin vertical slices, but keep the core evaluation pipeline stable before spending time on UI polish.

Recommended order:

1. Project skeleton and configuration loading.
2. Benchmark discovery, parsing, and validation.
3. Skill discovery and validation.
4. Skill execution service.
5. Judge service integration.
6. Evaluation orchestration and result writing.
7. Report rendering.
8. Minimal web UI and run workflow.
9. Error handling hardening.
10. Sample data, docs, and test coverage.

## 3. Proposed Project Structure

```text
skillcheck/
  app/
    __init__.py
    main.py
    config.py
    models.py
    routes/
      __init__.py
      pages.py
    services/
      benchmark_loader.py
      skill_discovery.py
      skill_runner.py
      judge.py
      evaluator.py
      report_writer.py
    templates/
      base.html
      index.html
      report.html
    static/
      styles.css
  benchmarks/
    sample-benchmark.json
  results/
  skills/
  tests/
    test_benchmark_loader.py
    test_skill_discovery.py
    test_skill_runner.py
    test_judge.py
    test_evaluator.py
    test_routes.py
  config.example.json
  README.md
  pyproject.toml
```

This is enough structure for the MVP. Anything more elaborate is unnecessary this early.

## 4. Core Design Decisions

### 4.1 Configuration

Use a single local JSON config file. It should define:

1. `benchmark_dir`
2. `skill_dir`
3. `output_dir`
4. `judge_model`
5. `skill_command_template`
6. Optional timeouts for skill execution and judge calls

The command template should use placeholders rather than hard-coded shell strings scattered through the code. Example placeholder inputs:

1. Skill path
2. Question
3. Code

If command templating is too loose, it becomes fragile and hard to debug. Keep it explicit and documented.

### 4.2 Data Models

Use Pydantic models for:

1. Benchmark file structure
2. Review case
3. Run request
4. Per-case evaluation result
5. Full evaluation result

This gives validation at the app boundary and reduces avoidable JSON shape bugs.

### 4.3 Execution Model

For MVP, run evaluations synchronously in-process. Do not add background workers, queues, websockets, or a database.

That means:

1. User submits a run from the UI.
2. FastAPI executes the evaluation loop.
3. App writes outputs.
4. App returns the report page.

This is simple and aligned with the PRD. If runs become slow later, that is a post-MVP problem.

### 4.4 Judge Integration

Use the OpenAI Python SDK to call the configured judge model. The judge should receive only:

1. Model answer or answers
2. Skill answer

The prompt should force a single integer output from `1` to `5`. Parsing logic should still defend against bad responses.

## 5. Functional Build Plan

## Phase 1: Bootstrap

Deliverables:

1. `pyproject.toml` with FastAPI, Jinja2, uvicorn, pydantic, openai, pytest, and httpx/test dependencies.
2. App entry point in `app/main.py`.
3. Config loader with environment override support for the OpenAI API key.
4. README with local setup and run steps.

Checks:

1. App starts locally.
2. Root page renders without crashing.

## Phase 2: Benchmark Loading

Deliverables:

1. Benchmark directory scanning for `.json` files.
2. JSON parsing and schema validation.
3. Friendly errors for unreadable, invalid, or malformed benchmark files.

Implementation notes:

1. Validate required fields exactly as specified in the PRD.
2. Reject benchmarks with missing `id`, `question`, `code`, or empty `modelAnswers`.

Checks:

1. Valid benchmark loads successfully.
2. Invalid benchmark produces a clear error.

## Phase 3: Skill Discovery

Deliverables:

1. Scan the configured skills directory.
2. Only list directories containing `SKILL.md`.
3. Return stable display names and filesystem paths.

Implementation notes:

1. Do not attempt deep parsing of the skill content in MVP.
2. Presence of `SKILL.md` is the selection rule.

Checks:

1. Valid skill folders appear in the UI.
2. Invalid folders are excluded.

## Phase 4: Skill Runner

Deliverables:

1. Configurable shell invocation wrapper.
2. Per-case execution with question and code passed to the skill command.
3. Stdout capture as the skill answer.
4. Timeout and non-zero exit handling.

Implementation notes:

1. Use `subprocess.run` with explicit timeout.
2. Record stderr and exit failures as error details.
3. Failed execution must yield score `0`.

Checks:

1. Successful command returns captured answer.
2. Timeout case is handled.
3. Non-zero exit case is handled.

## Phase 5: Judge Service

Deliverables:

1. Prompt builder for the LLM judge.
2. OpenAI API call wrapper.
3. Score parser and validation.

Implementation notes:

1. Keep the prompt strict: integer only, range `1` to `5`.
2. If parsing fails, record a judge failure and assign `0` for MVP.
3. Preserve raw judge output in logs or error details for debugging.

Checks:

1. Valid judge response parses cleanly.
2. Invalid judge response becomes a recorded failure.
3. API exception becomes a recorded failure.

## Phase 6: Evaluation Orchestrator

Deliverables:

1. Service that loops through benchmark cases.
2. Skill execution then judge execution per case.
3. Aggregation of scores and average.
4. Timestamped result object.

Implementation notes:

1. Keep orchestration logic separate from FastAPI routes.
2. Always store per-case success state and error details.
3. Average score should include zero-score failures.

Checks:

1. Full run with mixed successes and failures produces correct totals.
2. Output matches the PRD result shape.

## Phase 7: Result Writer and Report Renderer

Deliverables:

1. JSON result file writer.
2. HTML report generator using Jinja2.
3. Report page that shows summary and case table.
4. Raw JSON visible through an expandable section or separate block.

Implementation notes:

1. Use timestamp-based filenames to avoid collisions.
2. Write report artifacts into the configured output directory.

Checks:

1. JSON file is written and readable.
2. Report renders benchmark, skill, judge model, case count, average, and case scores.

## Phase 8: Web UI

Deliverables:

1. Home page with benchmark selector.
2. Skill selector.
3. Run button.
4. Status/error display.
5. Redirect or render to final report page after completion.

Implementation notes:

1. Keep the UI plain and server-rendered.
2. Do not add client-side framework complexity.

Checks:

1. User can complete the full workflow in the browser.
2. Bad input states are shown clearly.

## Phase 9: Hardening

Deliverables:

1. Consistent error formatting in UI and JSON outputs.
2. Defensive handling for output write failures.
3. Logging for run-level and case-level failures.

Checks:

1. All PRD-listed error scenarios fail cleanly.
2. The app does not crash on a single bad case.

## Phase 10: Documentation and Samples

Deliverables:

1. Sample benchmark file.
2. Example config file.
3. README instructions for setup, configuration, and running an evaluation.

Checks:

1. A new user can run the app locally without reading source code.

## 6. Testing Plan

The PRD is simple, so the tests should focus on the brittle areas rather than trying to be clever.

Recommended automated coverage:

1. Benchmark schema validation.
2. Skill folder discovery.
3. Skill runner success, timeout, and failure paths.
4. Judge response parsing.
5. Evaluator aggregation logic.
6. FastAPI route smoke tests.

Recommended manual checks:

1. Run the app with a valid sample benchmark and a test skill command.
2. Verify a successful run writes JSON and shows the HTML report.
3. Force a skill timeout and confirm score `0`.
4. Force a malformed judge response and confirm failure recording.

## 7. Key Risks and Mitigations

### Risk 1: Command templating is too flexible

Problem:
An overly generic shell template will be fragile and unsafe.

Mitigation:
Define a narrow template contract with explicit placeholders and document it.

### Risk 2: Judge output is inconsistent

Problem:
LLM judge responses may include extra text instead of a clean score.

Mitigation:
Use a strict prompt, validate parsing, and treat invalid output as a case-level failure.

### Risk 3: Long-running evaluations block the request

Problem:
Synchronous execution can make the browser wait.

Mitigation:
Accept this for MVP. Keep the status messaging honest. Do not over-engineer async infrastructure yet.

### Risk 4: Result format drifts from the PRD

Problem:
It is easy to let internal model shapes diverge from the required JSON output.

Mitigation:
Write tests directly against the expected output structure.

## 8. MVP Exit Criteria

The build is ready when all of the following are true:

1. The app launches locally via FastAPI.
2. The browser UI can select one benchmark and one skill.
3. The skill is executed once per case through the configured command.
4. Skill failures receive score `0`.
5. The judge returns a score from `1` to `5` or the case is recorded as failed.
6. A JSON results file is produced.
7. An HTML report is produced and displayed.
8. The average score is calculated correctly.
9. Core failure paths are covered by tests.

## 9. Recommended First Implementation Milestone

The first milestone should stop before LLM judging:

1. App skeleton
2. Config loading
3. Benchmark loading
4. Skill discovery
5. Skill runner
6. JSON result stub generation with placeholder scores

That milestone proves the local harness works. After that, add the judge integration and report rendering.
