# PRD: SkillCheck

## 1. Product Summary

**SkillCheck** is a local web app for evaluating a Claude Skill that performs Java code reviews.

The app reads benchmark data containing Java code review cases, runs a selected Claude Skill against each case, sends the skill output and model answers to a ChatGPT API judge, and produces both a machine-readable JSON result file and a visual HTML report.

The MVP is intended for ongoing evaluation of the skill as Claude models, skill prompts, and benchmark sets change over time. The goal is to determine whether the skill is good enough to be worth using by a highly skilled Java developer.

## 2. Goals

### 2.1 Primary Goal

Provide a repeatable local evaluation harness for a Java code review Claude Skill.

### 2.2 MVP Goals

SkillCheck must allow a user to:

1. Select a benchmark from a list of available benchmark files.
2. Select a Claude Skill folder containing a `SKILL.md` file.
3. Run the skill against all cases in the selected benchmark.
4. Judge each skill answer using a configurable ChatGPT API model.
5. Generate a JSON result file.
6. Generate and display a simple HTML report showing the evaluation results.

## 3. Non-Goals for MVP

The MVP must not attempt to solve the following:

1. Historical result tracking.
2. Trend analysis across runs.
3. Benchmark metadata such as difficulty, topic, bug type, or category.
4. Detailed analytics by defect type or review theme.
5. Human review override.
6. Multiple judge runs for reliability checking.
7. Judge calibration or inter-rater reliability analysis.
8. API cost tracking.
9. Privacy or security controls around submitted benchmark data.
10. CI/CD integration.
11. Evaluation of full Java repositories.
12. Comparison across multiple skills or multiple skill versions in a single run.
13. Pass/fail thresholding.

## 4. Primary User

The primary user is a highly skilled Java developer who wants to evaluate whether a Claude Skill gives useful Java code review answers.

This user is expected to understand Java code review quality and will use SkillCheck as a support tool, not as a final authority.

## 5. Product Context

The skill under evaluation is a Claude Skill that reviews Java code snippets.

Each benchmark contains multiple review cases. Each case includes a code review question, relevant Java code, and one or more model answers that represent what a good answer would be expected to cover.

SkillCheck does not judge the skill answer directly itself. Instead, it uses a ChatGPT API model as an LLM judge. The judge receives only:

1. The model answer or answers.
2. The answer produced by the Claude Skill.

The judge does not receive the original Java code or review question in the MVP.

## 6. Recommended MVP Stack

The MVP should use the following stack:

1. **Python + FastAPI** for the local web app backend.
2. **Jinja2 server-rendered HTML** for the UI and report pages.
3. **Plain JSON files** for benchmark input and result output.
4. **No database**.
5. A simple local configuration file for skill definitions, shell command templates, and ChatGPT judge model selection.

This stack is intentionally simple and should be straightforward for an AI coding agent to implement.

## 7. User Workflow

### 7.1 Main Evaluation Workflow

1. User opens SkillCheck locally in a browser.
2. User selects a benchmark from a list of available benchmarks.
3. User selects a skill folder from a list of available skills.
4. User starts the evaluation run.
5. SkillCheck runs the selected skill once per benchmark case.
6. SkillCheck captures the skill output for each case.
7. SkillCheck sends the skill output and model answers for each case to the configured ChatGPT judge model.
8. SkillCheck records a score for each case.
9. SkillCheck writes a JSON result file.
10. SkillCheck generates and displays an HTML report.

## 8. Functional Requirements

### 8.1 Benchmark Selection

SkillCheck must display a list of available benchmark files.

The user must be able to select one benchmark before starting an evaluation.

Each benchmark must contain multiple review cases.

### 8.2 Skill Selection

SkillCheck must display a list of available skill folders.

Each selectable skill folder must contain a `SKILL.md` file.

The user must be able to select one skill before starting an evaluation.

### 8.3 Skill Invocation

SkillCheck must invoke the selected skill using a local shell command.

The shell command must be configurable.

For each benchmark case, SkillCheck must pass the review question and Java code snippet to the skill invocation mechanism.

SkillCheck must capture the skill answer from standard output.

SkillCheck must treat a failed skill execution as a failed case.

A failed skill execution must receive a score of `0`.

### 8.4 Judge Invocation

SkillCheck must use the ChatGPT API to judge each skill answer.

The ChatGPT API model must be configurable.

For each benchmark case, the judge prompt must include:

1. The model answer or answers.
2. The answer produced by the skill.

The judge prompt must not include the original Java code or review question in the MVP.

The judge must return a single numerical score.

### 8.5 Scoring

SkillCheck must use a numerical score from `1` to `5` for successful skill executions.

A failed skill execution must receive a score of `0`.

The score meaning should be:

| Score | Meaning |
|---:|---|
| 0 | Skill execution failed |
| 1 | Very poor answer; misses most or all important points |
| 2 | Weak answer; captures little of the expected substance |
| 3 | Adequate answer; captures some important points but has meaningful omissions |
| 4 | Good answer; captures most important points with minor omissions |
| 5 | Excellent answer; substantially covers what the model answers expect |

SkillCheck must calculate the average score across all benchmark cases.

There must be no pass/fail threshold in the MVP.

### 8.6 JSON Result File

SkillCheck must write a JSON result file after each evaluation run.

The result file must include:

1. Benchmark name.
2. Skill name.
3. Judge model used.
4. Evaluation timestamp.
5. Total number of cases.
6. Average score.
7. Per-case results.

Each per-case result must include:

1. Case ID.
2. Score.
3. Whether skill execution succeeded.
4. Skill answer.
5. Error details, if skill execution failed.

### 8.7 HTML Report

SkillCheck must generate and display a visual HTML report after each evaluation run.

The report must include:

1. Benchmark name.
2. Skill name.
3. Judge model used.
4. Total number of cases.
5. Average score.
6. A table containing case ID and score.
7. A link or expandable section showing the raw JSON result.

The report does not need charts or advanced analytics in the MVP.

## 9. Input Data Requirements

### 9.1 Benchmark File Format

Benchmark files should be JSON.

A benchmark must contain:

1. A benchmark name.
2. A list of review cases.

Each review case must contain:

1. A stable case ID.
2. A review question.
3. A Java code snippet.
4. One or more model answers.

### 9.2 Example Benchmark Structure

```json
{
  "benchmarkName": "Java Code Review Benchmark 1",
  "cases": [
    {
      "id": "case-001",
      "question": "Review this Java method for correctness and maintainability issues.",
      "code": "public String getName(User user) { return user.getName().trim(); }",
      "modelAnswers": [
        "A good answer should identify the possible NullPointerException if user is null, the possible NullPointerException if getName() returns null, and should suggest defensive null handling or clear preconditions."
      ]
    }
  ]
}
```

## 10. Output Data Requirements

### 10.1 Example Result Structure

```json
{
  "benchmarkName": "Java Code Review Benchmark 1",
  "skillName": "java-review-skill",
  "judgeModel": "configured-chatgpt-model",
  "timestamp": "2026-04-25T10:00:00Z",
  "totalCases": 1,
  "averageScore": 4.0,
  "cases": [
    {
      "id": "case-001",
      "score": 4,
      "skillExecutionSucceeded": true,
      "skillAnswer": "The method can throw a NullPointerException if user is null or if user.getName() returns null. Consider validating inputs or documenting the precondition.",
      "error": null
    }
  ]
}
```

## 11. Judge Behaviour Requirements

The judge must evaluate how well the skill answer covers the expected substance of the model answers.

The judge must not reward unsupported extra detail merely because it sounds sophisticated.

The judge must not require exact wording from the model answers.

The judge must treat the model answers as examples of expected coverage, not as exact strings to match.

The judge must return only a score from `1` to `5` for successful skill executions.

If the judge response cannot be parsed as a valid score, SkillCheck must treat the judge step as failed for that case and record an error.

For the MVP, judge reliability is out of scope. SkillCheck does not need repeated judge calls, consensus judging, or calibration examples.

## 12. Error Handling Requirements

SkillCheck must handle the following errors gracefully:

1. Benchmark file cannot be read.
2. Benchmark file is invalid JSON.
3. Benchmark file does not match the expected structure.
4. Selected skill folder does not contain `SKILL.md`.
5. Skill command fails.
6. Skill command times out.
7. ChatGPT API call fails.
8. Judge response cannot be parsed as a numerical score.
9. Result file cannot be written.
10. HTML report cannot be generated.

For a failed skill execution, the case score must be `0`.

For a failed judge execution, SkillCheck must record the failure clearly in the JSON result and report. The MVP may assign a score of `0` for that case.

## 13. Configuration Requirements

SkillCheck must support local configuration for:

1. Available benchmark directory.
2. Available skill directory.
3. Shell command used to invoke the selected skill.
4. ChatGPT API model used as judge.
5. Output directory for JSON results and HTML reports.

The configuration format may be simple and file-based.

## 14. UX Requirements

The UI should be simple and functional.

The MVP UI must include:

1. Benchmark selection control.
2. Skill selection control.
3. Run evaluation button.
4. Evaluation progress or status display.
5. Final report display.

The UI should prioritise clarity over visual polish.

The report should make it easy for a skilled Java developer to quickly see:

1. Which benchmark was used.
2. Which skill was evaluated.
3. Which judge model was used.
4. How many cases were evaluated.
5. The average score.
6. Which individual cases scored poorly.

## 15. Acceptance Criteria

The MVP is complete when the following are true:

1. A user can launch SkillCheck locally and access it through a browser.
2. A user can select a benchmark from available benchmark JSON files.
3. A user can select a skill folder containing `SKILL.md`.
4. SkillCheck can run the selected skill against each benchmark case using a configurable shell command.
5. SkillCheck captures a skill answer for each successful case.
6. SkillCheck assigns score `0` to failed skill executions.
7. SkillCheck sends model answers and skill answers to the configured ChatGPT API judge model.
8. SkillCheck records a numerical score from `1` to `5` for each successfully judged case.
9. SkillCheck calculates the average score across all cases.
10. SkillCheck writes a JSON result file.
11. SkillCheck generates and displays an HTML report.
12. The HTML report includes benchmark name, skill name, judge model, total cases, average score, case ID, case score, and access to raw JSON results.
13. No database is required.
14. No historical tracking is required.

## 16. Suggested MVP Build Order for an AI Coding Agent

This section is guidance only. It should not expand the MVP scope.

1. Create the benchmark JSON loader and validator.
2. Create the skill folder discovery mechanism.
3. Create the local shell command invocation path.
4. Create the ChatGPT judge call.
5. Create the result JSON writer.
6. Create the HTML report renderer.
7. Create the minimal local web UI.
8. Add clear error handling and status messages.
9. Add a small sample benchmark for manual testing.

## 17. Open Questions Deferred Beyond MVP

The following questions should be revisited after the MVP exists:

1. Should SkillCheck track historical results over time?
2. Should benchmarks include metadata such as difficulty, topic, or defect type?
3. Should judge reliability be improved with repeated judging or multiple judge models?
4. Should humans be able to override or annotate scores?
5. Should the report include charts or category-level analytics?
6. Should SkillCheck compare multiple skills or skill versions in a single run?
7. Should SkillCheck integrate with CI/CD?
8. Should the judge inspect the original code and review question as well as the model answers?
9. Should the app track API usage and estimated cost?

## 18. Product Principle

SkillCheck should be boring, repeatable, and transparent.

The MVP should avoid cleverness. Its value comes from making skill evaluation easy to rerun, easy to inspect, and easy to explain.
