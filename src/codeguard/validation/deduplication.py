from codeguard.schemas.findings import Finding
from codeguard.validation.resolver import resolve_evidence
from codeguard.validation.ruff_validator import confirm_with_ruff


def normalize_text(text: str) -> str:
    return " ".join(text.lower().split())


def finding_key(finding: Finding) -> tuple:

    return (
        finding.file_path,
        finding.start_line,
        finding.end_line,
        finding.evidence.strip(),
        normalize_text(finding.title)
    )


def deduplicate_findings(
    project_path: str,
    entries: list[dict],
    ruff_findings: list[dict]
) -> list[dict]:

    unique = {}

    for entry in entries:

        finding = Finding.model_validate(
            entry["finding"]
        )

        resolved = resolve_evidence(
            project_path,
            finding
        )

        if resolved is not None:
            finding = resolved

        confirmed = confirm_with_ruff(
            project_path,
            finding,
            ruff_findings
        )

        if confirmed is not None:
            key = finding_key(confirmed)
        else:
            key = finding_key(finding)

        if key not in unique:
            unique[key] = {
                "source": entry["source"],
                "finding": finding.model_dump()
            }

    return list(unique.values())