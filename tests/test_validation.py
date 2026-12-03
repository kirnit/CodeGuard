from codeguard.schemas.findings import Finding
from codeguard.tools.lint_tools import run_ruff
from codeguard.validation.deduplication import deduplicate_findings
from codeguard.validation.evidence import validate_evidence
from codeguard.validation.resolver import resolve_evidence
from codeguard.validation.ruff_validator import confirm_with_ruff


def create_finding(**updates):

    data = {
        "file_path": "example.py",
        "start_line": 2,
        "end_line": 2,
        "category": "bug",
        "severity": "high",
        "title": "Undefined variable result",
        "description": "Variable result is not defined.",
        "evidence": "return result",
        "suggestion": "Define result before returning it."
    }

    data.update(updates)

    return Finding(**data)


def test_valid_evidence(tmp_path):

    (tmp_path / "example.py").write_text(
        "def calculate():\n    return result\n",
        encoding="utf-8"
    )

    assert validate_evidence(
        str(tmp_path),
        create_finding()
    )


def test_invalid_evidence(tmp_path):

    (tmp_path / "example.py").write_text(
        "def calculate():\n    return 42\n",
        encoding="utf-8"
    )

    assert not validate_evidence(
        str(tmp_path),
        create_finding()
    )


def test_resolve_wrong_lines(tmp_path):

    (tmp_path / "example.py").write_text(
        "def calculate():\n    return result\n",
        encoding="utf-8"
    )

    finding = create_finding(
        start_line=500,
        end_line=500
    )

    resolved = resolve_evidence(
        str(tmp_path),
        finding
    )

    assert resolved is not None
    assert resolved.start_line == 2
    assert resolved.end_line == 2


def test_ambiguous_evidence(tmp_path):

    (tmp_path / "example.py").write_text(
        "def first():\n"
        "    return result\n\n"
        "def second():\n"
        "    return result\n",
        encoding="utf-8"
    )

    finding = create_finding(
        start_line=500,
        end_line=500
    )

    assert resolve_evidence(
        str(tmp_path),
        finding
    ) is None


def test_ruff_confirmation(tmp_path):

    (tmp_path / "example.py").write_text(
        "def calculate():\n    return result\n",
        encoding="utf-8"
    )

    finding = create_finding(category="quality")

    confirmed = confirm_with_ruff(
        str(tmp_path),
        finding,
        run_ruff(str(tmp_path))
    )

    assert confirmed is not None
    assert confirmed.category == "bug"
    assert confirmed.severity == "high"


def test_deduplication(tmp_path):

    (tmp_path / "example.py").write_text(
        "def calculate():\n    return result\n",
        encoding="utf-8"
    )

    entries = [
        {
            "source": "bug_agent",
            "finding": create_finding().model_dump()
        },
        {
            "source": "quality_agent",
            "finding": create_finding(
                category="quality",
                title="Undefined name result"
            ).model_dump()
        }
    ]

    result = deduplicate_findings(
        str(tmp_path),
        entries,
        run_ruff(str(tmp_path))
    )

    assert len(result) == 1