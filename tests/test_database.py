from database.db_manager import DatabaseManager


def test_database_index_and_clear(tmp_path):
    db = DatabaseManager(tmp_path / "test.db")
    root = str(tmp_path / "project")
    chunks = [
        {
            "file_path": str(tmp_path / "project" / "main.py"),
            "relative_path": "main.py",
            "start_line": 1,
            "end_line": 2,
            "text": "print('hello')",
        }
    ]
    db.replace_index(root, chunks)
    project = db.get_project(root)
    assert project["file_count"] == 1
    assert project["chunk_count"] == 1
    assert db.get_chunks(root)[0]["relative_path"] == "main.py"
    db.clear_project(root)
    assert db.get_project(root) is None
