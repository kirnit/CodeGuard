import json
import subprocess
import sys
from pathlib import Path

from codeguard.tools.file_tools import list_files


def run_ruff(project_path: str) -> list[dict]:
    root = Path(project_path).resolve()
    files = list_files(str(root))

    if not files:
        return []

    command = [
        sys.executable,
        "-m",
        "ruff",
        "check",
        "--isolated",
        "--no-cache",
        "--output-format=json"
    ]

    command.extend([str(root / file) for file in files])

    process = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30
    )

    if process.returncode not in (0, 1):
        raise RuntimeError(process.stderr)

    issues = json.loads(process.stdout)
    result = []

    for issue in issues:
        file = Path(issue["filename"]).resolve()

        result.append({
            "file_path": file.relative_to(root).as_posix(),
            "code": issue["code"],
            "message": issue["message"],
            "line": issue["location"]["row"],
            "column": issue["location"]["column"]
        })

    return result

if __name__ == "__main__":
    for issue in run_ruff("."):
        print(issue)