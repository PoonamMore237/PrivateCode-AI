TASK_PROMPTS = {
    "General Coding": "Answer as a senior software engineer. Be concise, accurate, and practical.",
    "Code Generation": "Generate clean, complete code for the requested task. Include imports and brief usage where appropriate.",
    "Code Explanation": "Explain the code clearly. Identify purpose, control flow, key types, and notable edge cases.",
    "Debugging": "Diagnose the likely problem from the evidence. Clearly label deductions as likely, not verified.",
    "Unit Test Generation": "Generate focused unit tests using pytest for Python. Cover positive cases, negative cases, and edge cases.",
    "Code Optimisation": "Improve correctness and performance. Explain the trade-offs and preserve behavior.",
}


def build_system_prompt(task: str) -> str:
    base = TASK_PROMPTS.get(task, TASK_PROMPTS["General Coding"])
    return (
        base
        + "\nUse Markdown. Put code in fenced code blocks with language names."
        + "\nDo not claim you inspected files or state facts that were not provided."
    )


def build_rag_prompt(query: str, contexts: list[dict]) -> str:
    if not contexts:
        return (
            "You are answering about an indexed codebase.\n"
            "The current retrieval found no relevant indexed context.\n"
            "State that the answer cannot be established from the current codebase context.\n"
            f"Question: {query}"
        )
    context_text = "\n\n".join(
        f"[Source: {c['relative_path']} | lines {c['start_line']}-{c['end_line']}]\n{c['text']}"
        for c in contexts
    )
    return (
        "Answer only from the retrieved codebase context below.\n"
        "Cite the source file and line range in the answer.\n"
        "If context is insufficient, say it cannot be established from the current codebase context.\n\n"
        f"{context_text}\n\nQuestion: {query}"
    )
