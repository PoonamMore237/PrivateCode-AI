from pathlib import Path
from rag.file_scanner import scan_project
from rag.chunker import chunk_file
from database.db_manager import DatabaseManager


def index_project(project_root: Path, db: DatabaseManager) -> dict:
    root = str(project_root.resolve())
    chunks = []
    for path in scan_project(project_root):
        try:
            relative = path.relative_to(project_root).as_posix()
            chunks.extend(chunk_file(path, relative))
        except (OSError, UnicodeDecodeError, ValueError):
            continue
    db.replace_index(root, chunks)
    return db.get_project(root) or {"file_count": 0, "chunk_count": 0, "last_indexed": None}
