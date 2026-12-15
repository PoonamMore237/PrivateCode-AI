import os
from pathlib import Path
from security.file_filter import is_safe_file


def scan_project(project_root: Path) -> list[Path]:
    files = []
    for dirpath, dirnames, filenames in os.walk(project_root):
        dirnames[:] = [
            name for name in dirnames
            if name.lower() not in {".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build", "coverage", ".idea", ".vscode"}
        ]
        for filename in filenames:
            path = Path(dirpath) / filename
            if is_safe_file(path):
                files.append(path)
    return sorted(files)
