import os

question = os.getenv("SKILLCHECK_QUESTION", "")
code = os.getenv("SKILLCHECK_CODE", "")

response_parts = []

if "getName" in code:
    response_parts.append(
        "This can throw NullPointerException if user is null or user.getName() returns null."
    )
    response_parts.append("Clarify preconditions or add defensive null handling.")

if "SimpleDateFormat" in code:
    response_parts.append("SimpleDateFormat is not thread-safe and can fail under concurrency.")
    response_parts.append("Use DateTimeFormatter or avoid shared mutable formatter state.")

if not response_parts:
    response_parts.append(f"Review question received: {question}")
    response_parts.append("No heuristic findings were detected by the mock skill.")

print(" ".join(response_parts))
