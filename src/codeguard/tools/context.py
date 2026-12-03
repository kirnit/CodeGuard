import json

from codeguard.tools.file_tools import list_files, read_file
from codeguard.tools.lint_tools import run_ruff


def build_project_context(
    project_path: str,
    max_chars: int = 6000
) -> str:

    files = list_files(project_path)
    ruff_findings = run_ruff(project_path)

    parts = [
        "PROJECT FILES:",
        json.dumps(files),
        "",
        "RUFF FINDINGS:",
        json.dumps(ruff_findings, indent=2),
        "",
        "SOURCE CODE:"
    ]

    used_chars = len("\n".join(parts))
    skipped_files = []

    for file_path in files:

        file = read_file(project_path, file_path)

        lines = file["content"].splitlines()

        numbered_code = "\n".join(
            f"{i}: {line}"
            for i, line in enumerate(lines, start=1)
        )

        fragment = (
            f"\nFILE: {file_path}\n"
            f"{numbered_code}\n"
        )

        if used_chars + len(fragment) + 1 > max_chars:
            skipped_files.append(file_path)
            continue

        parts.append(fragment)

        used_chars += len(fragment) + 1

    if skipped_files:
        parts.append(
            "\nFILES NOT INCLUDED IN SOURCE CONTEXT:\n"
            + "\n".join(skipped_files)
        )

        parts.append(
            "Use available tools to inspect these files."
        )

    return "\n".join(parts)