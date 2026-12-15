from typing import Iterator
import requests
from config import OLLAMA_BASE_URL, DEFAULT_MODEL


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = DEFAULT_MODEL, timeout: int = 90):
        if base_url != "http://localhost:11434" and base_url != "http://127.0.0.1:11434":
            raise OllamaError("Only localhost Ollama endpoints are permitted.")
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def status(self) -> dict:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            data = response.json()
            names = [item.get("name", "") for item in data.get("models", [])]
            return {"connected": True, "models": names, "model_loaded": self.model in names}
        except requests.RequestException as exc:
            return {"connected": False, "models": [], "model_loaded": False, "error": str(exc)}

    def chat(self, prompt: str, system: str = "", stream: bool = False) -> str:
        payload = {
            "model": self.model,
            "messages": ([{"role": "system", "content": system}] if system else [])
            + [{"role": "user", "content": prompt}],
            "stream": stream,
            "options": {"num_ctx": 4096, "temperature": 0.2},
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/chat", json=payload, timeout=self.timeout, stream=stream
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise OllamaError(
                "Cannot reach the local Ollama service. Start it with 'ollama serve', "
                f"or verify it is installed. Details: {exc}"
            ) from exc

        if not stream:
            data = response.json()
            content = data.get("message", {}).get("content", "")
            if not content:
                raise OllamaError("Ollama returned an empty response.")
            return content

        chunks = []
        for line in response.iter_lines():
            if not line:
                continue
            import json
            data = json.loads(line)
            chunk = data.get("message", {}).get("content", "")
            if chunk:
                chunks.append(chunk)
        return "".join(chunks)

    def embed(self, text: str) -> list[float] | None:
        try:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={"model": EMBEDDING_MODEL_FALLBACK, "prompt": text},
                timeout=20,
            )
            if response.status_code != 200:
                return None
            return response.json().get("embedding")
        except requests.RequestException:
            return None


EMBEDDING_MODEL_FALLBACK = "all-minilm"
