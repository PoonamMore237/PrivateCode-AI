from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "privatecode.db"

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5-coder:1.5b"
EMBEDDING_MODEL = "all-minilm"

CHUNK_SIZE = 1400
CHUNK_OVERLAP = 160
MAX_FILE_SIZE = 750_000
TOP_K = 4

DATA_DIR.mkdir(parents=True, exist_ok=True)
