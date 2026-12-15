import sqlite3
import json
from datetime import datetime
from pathlib import Path
from config import DB_PATH


class DatabaseManager:
    def __init__(self, db_path: Path = DB_PATH):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self.init_db()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    root_path TEXT UNIQUE NOT NULL,
                    file_count INTEGER DEFAULT 0,
                    chunk_count INTEGER DEFAULT 0,
                    last_indexed TEXT
                );
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_root TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    relative_path TEXT NOT NULL,
                    start_line INTEGER NOT NULL,
                    end_line INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    UNIQUE(project_root, file_path, start_line, end_line)
                );
                """
            )

    def clear_project(self, root: str):
        with self.connect() as conn:
            conn.execute("DELETE FROM chunks WHERE project_root = ?", (root,))
            conn.execute("DELETE FROM projects WHERE root_path = ?", (root,))

    def replace_index(self, root: str, chunks: list[dict]):
        self.clear_project(root)
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO projects(root_path, file_count, chunk_count, last_indexed) VALUES (?, ?, ?, ?)",
                (root, len({c["file_path"] for c in chunks}), len(chunks), datetime.now().isoformat(timespec="seconds")),
            )
            conn.executemany(
                "INSERT OR IGNORE INTO chunks(project_root, file_path, relative_path, start_line, end_line, text) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                [(root, c["file_path"], c["relative_path"], c["start_line"], c["end_line"], c["text"]) for c in chunks],
            )

    def get_project(self, root: str):
        with self.connect() as conn:
            row = conn.execute(
                "SELECT file_count, chunk_count, last_indexed FROM projects WHERE root_path = ?", (root,)
            ).fetchone()
        return {"file_count": row[0], "chunk_count": row[1], "last_indexed": row[2]} if row else None

    def get_chunks(self, root: str) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT file_path, relative_path, start_line, end_line, text FROM chunks WHERE project_root = ?",
                (root,),
            ).fetchall()
        return [
            {"file_path": r[0], "relative_path": r[1], "start_line": r[2], "end_line": r[3], "text": r[4]}
            for r in rows
        ]
