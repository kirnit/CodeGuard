from codeguard.tools.file_tools import read_file, list_files
from codeguard.schemas.findings import Finding


def validate_evidence(
    project_path: str,
    finding: Finding
) -> bool:

    if finding.file_path not in list_files(project_path):
        return False

    file = read_file(
        project_path,
        finding.file_path
    )

    lines = file["content"].splitlines()

    start = finding.start_line
    end = finding.end_line

    if not 1 <= start <= end <= len(lines):
        return False

    fragment = "\n".join(lines[start - 1:end])

    evidence = finding.evidence.strip()

    return bool(evidence) and evidence in fragment