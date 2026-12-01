from codeguard.tools.file_tools import list_files
import pytest
from codeguard.tools.file_tools import list_files, read_file

## list_files
def test_list_files_basic(tmp_path):
    (tmp_path / "main.py").touch()
    (tmp_path / "README.txt").touch()

    result = list_files(str(tmp_path))

    assert result == ["main.py"]


def test_list_files_nested(tmp_path):
    (tmp_path / "utils").mkdir()
    (tmp_path / "utils" / "helper.py").touch()
    (tmp_path / "main.py").touch()

    result = list_files(str(tmp_path))

    assert result == ["main.py", "utils/helper.py"]


def test_list_files_empty(tmp_path):
    result = list_files(str(tmp_path))

    assert result == []

def test_list_files_not_found(tmp_path):
    path = tmp_path / "unknown_folder"

    with pytest.raises(FileNotFoundError):
        list_files(str(path))


def test_list_files_not_directory(tmp_path):
    file = tmp_path / "main.py"
    file.touch()

    with pytest.raises(NotADirectoryError):
        list_files(str(file))

def test_list_files_excluded(tmp_path):
    excluded = {".venv", "venv", ".git", "__pycache__"}

    for name in excluded:
        folder = tmp_path / name
        folder.mkdir()
        (folder / "hidden.py").touch()

    (tmp_path / "main.py").touch()

    assert list_files(str(tmp_path)) == ["main.py"]

## read_file
def test_read_file_basic(tmp_path):
    content = "def add(a, b):\n    return a + b"
    file = tmp_path / "main.py"
    file.write_text(content, encoding="utf-8")

    result = read_file(str(tmp_path), "main.py")

    assert result == {
        "file_path": "main.py",
        "content": content,
        "line_count": 2
    }

def test_read_file_empty(tmp_path):
    (tmp_path / "main.py").touch()

    result = read_file(str(tmp_path), "main.py")

    assert result["content"] == ""
    assert result["line_count"] == 0

def test_read_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_file(str(tmp_path), "unknown.py")

def test_read_file_wrong_extension(tmp_path):
    (tmp_path / "notes.txt").touch()

    with pytest.raises(ValueError):
        read_file(str(tmp_path), "notes.txt")

def test_read_file_too_large(tmp_path):
    file = tmp_path / "large.py"
    file.write_bytes(b"a" * (1024 * 1024 + 1))

    with pytest.raises(ValueError):
        read_file(str(tmp_path), "large.py")

def test_read_file_outside_project(tmp_path):
    project = tmp_path / "project"
    project.mkdir()

    (tmp_path / "private.py").touch()

    with pytest.raises(PermissionError):
        read_file(str(project), "../private.py")