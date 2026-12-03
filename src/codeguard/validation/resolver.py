from codeguard.schemas.findings import Finding
from codeguard.tools.file_tools import list_files, read_file
from codeguard.validation.evidence import validate_evidence


def resolve_evidence(
    project_path: str,
    finding: Finding
) -> Finding | None:

    if validate_evidence(project_path, finding):
        return finding

    if finding.file_path not in list_files(project_path):
        return None

    file = read_file(
        project_path,
        finding.file_path
    )

    lines = file["content"].splitlines()

    evidence = finding.evidence.strip()

    if not evidence:
        return None

    evidence_lines = evidence.splitlines()

    window_size = len(evidence_lines)

    matches = []

    for i in range(len(lines) - window_size + 1):

        fragment = "\n".join(
            lines[i:i + window_size]
        )

        if evidence in fragment:
            matches.append({
                "start_line": i + 1,
                "end_line": i + window_size
            })

    if len(matches) != 1:
        return None

    corrected = finding.model_copy(
        update=matches[0]
    )

    if not validate_evidence(project_path, corrected):
        return None

    return corrected