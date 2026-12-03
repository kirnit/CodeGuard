from pathlib import Path

from langchain_core.tools import BaseTool, tool

from codeguard.tools.ast_tools import find_symbol
from codeguard.tools.file_tools import list_files, read_file
from codeguard.tools.lint_tools import run_ruff


def create_tools(project_path: str) -> list[BaseTool]:

    root = str(Path(project_path).resolve())

    @tool
    def list_project_files() -> list[str]:
        """List Python files in the analyzed project."""
        return list_files(root)

    @tool
    def read_project_file(file_path: str) -> dict:
        """Read a Python file using its relative project path."""

        if file_path not in list_files(root):
            raise PermissionError("File is not allowed")

        return read_file(root, file_path)

    @tool
    def find_project_symbol(symbol_name: str) -> list[dict]:
        """Find a function or class by its exact name."""
        return find_symbol(root, symbol_name)

    @tool
    def check_project_code() -> list[dict]:
        """Run Ruff static analysis on the project."""
        return run_ruff(root)

    return [
        list_project_files,
        read_project_file,
        find_project_symbol,
        check_project_code
    ]

if __name__ == "__main__":
    tools = create_tools(".")

    for t in tools:
        print("Name:", t.name)
        print("Description:", t.description)
        print("Arguments:", t.args)
        print()