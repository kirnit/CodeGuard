from codeguard.schemas.findings import Finding
from codeguard.tools.file_tools import read_file
from codeguard.validation.evidence import validate_evidence

RUFF_RULES = {
    "F401": {
        "category": "quality",
        "severity": "low",
        "keywords": [
            "unused import",
            "imported but unused"
        ],
        "suggestion": "Remove the import if it is unnecessary."
    },
    "F841": {
        "category": "quality",
        "severity": "low",
        "keywords": [
            "unused variable",
            "unused local variable",
            "never used"
        ],
        "suggestion": "Use the variable or remove the unnecessary assignment."
    },
    "F821": {
        "category": "bug",
        "severity": "high",
        "keywords": [
            "undefined variable",
            "undefined name",
            "not defined"
        ],
        "suggestion": "Define the name before using it or correct the reference."
    },
    "F823": {
        "category": "bug",
        "severity": "high",
        "keywords": [
            "before assignment",
            "unbound local"
        ],
        "suggestion": "Assign the local variable before referencing it."
    }
}


def confirm_with_ruff(
    project_path: str,
    finding: Finding,
    ruff_findings: list[dict]
) -> Finding | None:

    if not validate_evidence(project_path, finding):
        return None

    text = (
        finding.title + " " + finding.description
    ).lower()

    matches = []

    for issue in ruff_findings:

        rule = RUFF_RULES.get(issue["code"])

        if rule is None:
            continue

        if issue["file_path"] != finding.file_path:
            continue

        if not (
            finding.start_line
            <= issue["line"]
            <= finding.end_line
        ):
            continue

        if not any(
            keyword in text
            for keyword in rule["keywords"]
        ):
            continue

        matches.append(issue)

    if len(matches) != 1:
        return None

    issue = matches[0]
    rule = RUFF_RULES[issue["code"]]

    file = read_file(project_path, issue["file_path"])
    lines = file["content"].splitlines()

    return Finding(
        file_path=issue["file_path"],
        start_line=issue["line"],
        end_line=issue["line"],
        category=rule["category"],
        severity=rule["severity"],
        title=f"{issue['code']}: {issue['message']}",
        description=issue["message"],
        evidence=lines[issue["line"] - 1].strip(),
        suggestion=rule["suggestion"]
    )