from pathlib import Path
from config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[dict]:
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        content = text[start:end]
        line_start = text.count("\n", 0, start) + 1
        line_end = text.count("\n", 0, end) + 1
        chunks.append({"text": content, "start_line": line_start, "end_line": line_end})
        if end == len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def chunk_file(path: Path, relative_path: str) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    chunks = chunk_text(text)
    for chunk in chunks:
        chunk.update({"file_path": str(path.resolve()), "relative_path": relative_path})
    return chunks
