from pathlib import Path


def list_files(project_path: str) -> list[str]:
    root = Path(project_path).resolve()

    if not root.exists():
        raise FileNotFoundError
    if not root.is_dir():
        raise NotADirectoryError
    
    res = []
    files = root.rglob("*.py")
    excluded = {".venv", "venv", ".git", "__pycache__"}
    for file in files:
        relative = file.relative_to(root)
        if any(part in excluded for part in relative.parts) or not file.resolve().is_relative_to(root) or not file.is_file(): continue
        res.append(relative.as_posix())

    return sorted(res)

def read_file(project_path: str, file_path: str) -> dict:
    root = Path(project_path).resolve()

    if not root.exists():
        raise FileNotFoundError("Project not found")

    if not root.is_dir():
        raise NotADirectoryError("Invalid project directory")

    file = (root / file_path).resolve()

    if not file.is_relative_to(root):
        raise PermissionError("File is outside the project")

    if not file.exists():
        raise FileNotFoundError("File not found")

    if not file.is_file():
        raise IsADirectoryError("Expected a file")

    if file.suffix != ".py":
        raise ValueError("Only Python files are supported")

    if file.stat().st_size > 1024 * 1024:
        raise ValueError("File is too large")

    content = file.read_text(encoding="utf-8")

    return {
        "file_path": file.relative_to(root).as_posix(),
        "content": content,
        "line_count": len(content.splitlines())
    }

if __name__ == "__main__":
    print(read_file(".", "src/codeguard/tools/file_tools.py"))