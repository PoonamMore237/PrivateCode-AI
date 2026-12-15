from pathlib import PurePath

SUPPORTED_EXTENSIONS = {
    ".py", ".java", ".js", ".jsx", ".ts", ".tsx", ".html", ".css", ".sql",
    ".json", ".md", ".txt", ".yaml", ".yml",
}

EXCLUDED_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build",
    "coverage", ".idea", ".vscode",
}

SECRET_NAMES = {
    ".env", ".env.local", ".env.production", "credentials.json", "secrets.json",
}

SECRET_PATTERNS = ("id_rsa", "id_ed25519", ".pem", ".key", ".pfx", ".p12")


def is_safe_file(path, max_size: int = 750_000) -> bool:
    try:
        parts = {part.lower() for part in PurePath(str(path)).parts}
        if parts & {name.lower() for name in EXCLUDED_DIRS}:
            return False
        name = path.name.lower()
        if name in SECRET_NAMES or any(name.endswith(pat) for pat in SECRET_PATTERNS):
            return False
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return False
        return path.is_file() and path.stat().st_size <= max_size
    except (OSError, AttributeError):
        return False
