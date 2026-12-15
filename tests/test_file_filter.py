from pathlib import Path
from security.file_filter import is_safe_file


def test_supported_source_is_safe(tmp_path: Path):
    source = tmp_path / "main.py"
    source.write_text("print('ok')", encoding="utf-8")
    assert is_safe_file(source)


def test_env_file_is_excluded(tmp_path: Path):
    env = tmp_path / ".env"
    env.write_text("TOKEN=secret", encoding="utf-8")
    assert not is_safe_file(env)


def test_git_directory_is_excluded(tmp_path: Path):
    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    source = git_dir / "config.py"
    source.write_text("value = 1", encoding="utf-8")
    assert not is_safe_file(source)
