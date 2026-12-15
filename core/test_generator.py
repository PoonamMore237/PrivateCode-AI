from core.ollama_client import OllamaClient
from core.prompt_builder import build_system_prompt


def generate_tests(source_code: str, language: str, client: OllamaClient) -> str:
    framework = "pytest" if language.lower() == "python" else "the appropriate test framework"
    prompt = (
        f"Generate {framework} tests for the supplied source.\n"
        "Identify expected inputs, positive and negative cases, and edge cases.\n"
        "Do not execute the code.\n"
        f"Language: {language}\nSource:\n```\n{source_code}\n```"
    )
    return client.chat(prompt, build_system_prompt("Unit Test Generation"))
