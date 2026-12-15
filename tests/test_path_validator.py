from security.path_validator import validate_project_directory, resolve_inside_project


def test_validate_existing_directory(tmp_path):
    resolved, error = validate_project_directory(str(tmp_path))
    assert error is None
    assert resolved == tmp_path.resolve()


def test_validate_missing_directory(tmp_path):
    resolved, error = validate_project_directory(str(tmp_path / "missing"))
    assert resolved is None
    assert error


def test_resolve_rejects_path_traversal(tmp_path):
    try:
        resolve_inside_project(tmp_path, "../outside.txt")
    except PermissionError:
        return
    raise AssertionError("Path traversal should be rejected")
