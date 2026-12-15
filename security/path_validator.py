from pathlib import Path


def validate_project_directory(folder: str) -> tuple[Path | None, str | None]:
    try:
        path = Path(folder).expanduser()
        if not path.exists():
            return None, "The selected project directory does not exist."
        if not path.is_dir():
            return None, "The selected path is not a directory."
        return path.resolve(), None
    except (OSError, ValueError) as exc:
        return None, f"Invalid project directory: {exc}"


def resolve_inside_project(project_root: Path, candidate: str) -> Path:
    root = project_root.resolve()
    resolved = (root / candidate).resolve()
    if resolved != root and root not in resolved.parents:
        raise PermissionError("Access outside the selected project directory is not allowed.")
    return resolved
