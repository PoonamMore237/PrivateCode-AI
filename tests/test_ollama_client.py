from unittest.mock import patch
from core.ollama_client import OllamaClient


@patch("core.ollama_client.requests.get")
def test_ollama_connection(mock_get):
    mock_get.return_value.raise_for_status.return_value = None
    mock_get.return_value.json.return_value = {"models": [{"name": "qwen2.5-coder:1.5b"}]}
    client = OllamaClient()
    status = client.status()
    assert status["connected"] is True
    assert status["model_loaded"] is True


@patch("core.ollama_client.requests.get")
def test_ollama_offline(mock_get):
    import requests
    mock_get.side_effect = requests.ConnectionError("offline")
    status = OllamaClient().status()
    assert status["connected"] is False
