import pytest

from codeguard.tools.lint_tools import run_ruff


def test_run_ruff_clean(tmp_path):
    code = "def add(a, b):\n    return a + b\n"

    (tmp_path / "main.py").write_text(code, encoding="utf-8")

    assert run_ruff(str(tmp_path)) == []


def test_run_ruff_unused_import(tmp_path):
    (tmp_path / "main.py").write_text(
        "import os\n", encoding="utf-8"
    )

    result = run_ruff(str(tmp_path))

    assert len(result) == 1
    assert result[0]["code"] == "F401"
    assert result[0]["file_path"] == "main.py"
    assert result[0]["line"] == 1


def test_run_ruff_undefined_name(tmp_path):
    (tmp_path / "main.py").write_text(
        "print(total)\n", encoding="utf-8"
    )

    result = run_ruff(str(tmp_path))

    assert any(issue["code"] == "F821" for issue in result)


def test_run_ruff_empty(tmp_path):
    assert run_ruff(str(tmp_path)) == []


def test_run_ruff_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        run_ruff(str(tmp_path / "unknown"))