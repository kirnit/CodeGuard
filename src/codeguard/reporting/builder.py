import json

from pathlib import Path
from datetime import datetime, timezone

from codeguard.reporting.metrics import (
    aggregate_metrics,
    summarize_findings
)


def build_report(state: dict) -> dict:

    findings = state["findings"]

    severity_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3
    }

    findings = sorted(
        findings,
        key=lambda item: severity_order[item["severity"]]
    )

    return {
        "project": Path(state["project_path"]).name,

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "summary": summarize_findings(findings),

        "findings": findings,
        "rejected": state["rejected"],
        "unverified": state["unverified"],

        "revision_count": state["revision_count"],

        "metrics": aggregate_metrics(state["metrics"])
    }


def save_json(report: dict, output_path: Path) -> None:

    output_path.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

def save_markdown(report: dict, output_path: Path) -> None:

    summary = report["summary"]
    metrics = report["metrics"]["total"]

    lines = [
        "# CodeGuard Analysis Report",
        "",
        f"**Project:** {report['project']}",
        f"**Generated at:** {report['generated_at']}",
        "",
        "## Summary",
        "",
        f"- Reviewed findings: {summary['total']}",
        f"- Rejected findings: {len(report['rejected'])}",
        f"- Unverified findings: {len(report['unverified'])}",
        f"- Revision rounds: {report['revision_count']}",
        "",
        "## Severity distribution",
        "",
        "| Severity | Count |",
        "|---|---:|"
    ]

    for severity in ["critical", "high", "medium", "low"]:

        count = summary["by_severity"].get(severity, 0)

        lines.append(f"| {severity} | {count} |")

    lines.extend(["", "## Findings", ""])

    for index, finding in enumerate(report["findings"], start=1):

        lines.extend([
            f"### {index}. {finding['title']}",
            "",
            f"**File:** `{finding['file_path']}`",
            f"**Lines:** {finding['start_line']}"
            f"-{finding['end_line']}",
            f"**Severity:** {finding['severity']}",
            f"**Category:** {finding['category']}",
            "",
            "**Description:**",
            "",
            finding["description"],
            "",
            "**Evidence:**",
            "",
            "```python",
            finding["evidence"],
            "```",
            "",
            "**Suggestion:**",
            "",
            finding["suggestion"],
            "",
            "---",
            ""
        ])

    lines.extend(["## Unverified findings", ""])

    for item in report["unverified"]:

        lines.append(
            f"- {item['finding']['title']}: {item['reason']}"
        )

    lines.extend([
        "",
        "## Performance metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| LLM calls | {metrics['llm_calls']} |",
        f"| Input tokens | {metrics['input_tokens']} |",
        f"| Output tokens | {metrics['output_tokens']} |",
        f"| Total tokens | {metrics['total_tokens']} |",
        f"| Agent execution time | {metrics['execution_time']} s |",
        ""
    ])

    output_path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


def save_reports(
    report: dict,
    output_dir: str = "reports"
) -> None:

    directory = Path(output_dir)

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    save_json(report, directory / "report.json")

    save_markdown(report, directory / "report.md")