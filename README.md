# PrivateCode AI

PrivateCode AI is an independent, local, Streamlit-based proof-of-concept coding assistant.

> This is an educational prototype. It is not an official Planto.ai product and makes no claim of compatibility with certified Z workstation hardware or proprietary Planto.ai implementations.

## Overview

PrivateCode AI provides a coding chat, private codebase RAG, code generator, debugging assistant, unit-test generator, and privacy dashboard. It uses a locally running Ollama service for inference and a SQLite/TF-IDF index for local code retrieval.

## Privacy architecture

The application sends prompts and retrieved source context only to the configured localhost Ollama endpoint. It does not use cloud LLM APIs, telemetry, or external analytics. Secret files and excluded directories are not indexed.

This guarantee is limited to application inference traffic. It does not prove that the entire computer is disconnected from the internet.

```mermaid
flowchart LR
  D[Developer] --> S[Streamlit UI]
  S --> C[Python Application Layer]
  C --> I[Local Indexer]
  C --> R[TF-IDF Retriever]
  C --> P[Prompt Builder]
  P --> O[Ollama localhost:11434]
  O --> M[Qwen 2.5 Coder 1.5B]
  C --> DB[(SQLite Metadata)]
  R --> DB
```

## Requirements

- Windows
- Python 3.11 or newer
- 8 GB RAM is sufficient for the recommended lightweight model
- Ollama

## Installation

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If Ollama is not installed, download and install it from the official Ollama distribution for Windows. On a machine where Ollama is available:

```powershell
ollama serve
ollama pull qwen2.5-coder:1.5b
ollama pull all-minilm
```

The `all-minilm` pull is optional. TF-IDF indexing is the built-in fallback.

## Start

```powershell
streamlit run app.py
```

Open the URL printed by Streamlit, typically `http://localhost:8501`.

## Features

- **AI Coding Assistant:** general questions, code generation, explanations, debugging, tests, and optimisation.
- **Private Codebase Chat:** select a local project, index it, retrieve relevant chunks, and ask context-aware questions.
- **Code Generator:** generate code and download the model response.
- **Debugging Assistant:** analyze source code and error traces.
- **Unit Test Generator:** generate test suggestions without executing source code.
- **Privacy & Security:** inspect provider, model, connection, indexing, and privacy status.

## Testing

```powershell
pytest -q
```

The automated tests use mocks and temporary files; they do not require a running LLM.

## Known limitations

- Ollama must be installed and running for model-generated responses.
- CPU inference can be slow.
- TF-IDF fallback is lexical rather than semantic.
- A 1.5B parameter model has lower accuracy than larger coding models.
- Generated code is shown but never executed automatically.

## Security behavior

Excluded files and directories include `.git`, `node_modules`, virtual environments, build and coverage folders, `.env`, private keys, credential files, and unsupported/binary files. Indexing is limited to the selected project root and enforces a file-size limit.
