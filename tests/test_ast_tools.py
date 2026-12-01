import pytest
from codeguard.tools.ast_tools import extract_symbols
from codeguard.tools.ast_tools import extract_symbols, find_symbol


def test_extract_function():
    code = "def add(a, b):\n    return a + b"

    assert extract_symbols(code) == [
        {
            "name": "add",
            "type": "function",
            "start_line": 1,
            "end_line": 2
        }
    ]

def test_extract_class():
    code = """class Calculator:
    def add(self, a, b):
        return a + b
"""

    result = extract_symbols(code)

    assert len(result) == 2
    assert result[0]["name"] == "Calculator"
    assert result[0]["type"] == "class"
    assert result[1]["name"] == "add"
    assert result[1]["type"] == "function"

def test_extract_async_function():
    code = """async def fetch_data():
    pass
"""

    result = extract_symbols(code)

    assert len(result) == 1
    assert result[0]["type"] == "async_function"
    assert result[0]["name"] == "fetch_data"

def test_extract_empty():
    assert extract_symbols("") == []

def test_extract_invalid_code():
    code = "def add("

    with pytest.raises(SyntaxError):
        extract_symbols(code)

def test_extract_sorted():
    code = """class Calculator:
    def add(self):
        pass

def main():
    pass
"""

    result = extract_symbols(code)

    assert [symbol["name"] for symbol in result] == [
        "Calculator", "add", "main"
    ]

## для извлечения функций
def test_find_symbol_basic(tmp_path):
    code = "def add(a, b):\n    return a + b"

    (tmp_path / "main.py").write_text(code, encoding="utf-8")

    result = find_symbol(str(tmp_path), "add")

    assert result == [
        {
            "name": "add",
            "type": "function",
            "file_path": "main.py",
            "start_line": 1,
            "end_line": 2,
            "content": code
        }
    ]

def test_find_symbol_not_found(tmp_path):
    (tmp_path / "main.py").write_text(
        "def add(): pass", encoding="utf-8"
    )

    assert find_symbol(str(tmp_path), "unknown") == []

def test_find_symbol_multiple(tmp_path):
    code = "def calculate(): pass"

    (tmp_path / "first.py").write_text(code, encoding="utf-8")
    (tmp_path / "second.py").write_text(code, encoding="utf-8")

    result = find_symbol(str(tmp_path), "calculate")

    assert len(result) == 2

    assert result[0]["file_path"] == "first.py"
    assert result[1]["file_path"] == "second.py"

def test_find_symbol_invalid_code(tmp_path):
    (tmp_path / "broken.py").write_text(
        "def broken(", encoding="utf-8"
    )

    (tmp_path / "main.py").write_text(
        "def add(): pass", encoding="utf-8"
    )

    result = find_symbol(str(tmp_path), "add")

    assert len(result) == 1
    assert result[0]["name"] == "add"