from core.ollama_client import OllamaClient
from core.prompt_builder import build_system_prompt


def debug_code(source_code: str, error_message: str, client: OllamaClient) -> str:
    prompt = (
        "Analyze the source and error evidence.\n"
        "Identify a likely problem, explain it, provide corrected code, debugging steps, and edge cases.\n"
        "Clearly label anything as likely versus verified.\n"
        f"Source code:\n```\n{source_code}\n```\n"
        f"Error/stack trace:\n```\n{error_message}\n```"
    )
    return client.chat(prompt, build_system_prompt("Debugging"))
