from core.ollama_client import OllamaClient
from core.prompt_builder import build_system_prompt


def generate_code(language: str, task: str, existing_code: str, expected_output: str, client: OllamaClient) -> str:
    prompt = (
        f"Language: {language}\nTask: {task}\n"
        f"Expected output: {expected_output or 'Not specified'}\n"
        f"Existing code:\n```{language.lower()}\n{existing_code or 'None'}\n```"
        "\nReturn the generated code, explanation, potential edge cases, and suggested tests."
    )
    return client.chat(prompt, build_system_prompt("Code Generation"))
