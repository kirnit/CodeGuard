import json
import time

from langchain_core.messages import HumanMessage, SystemMessage

from codeguard.agents.prompts import REVIEW_AGENT_PROMPT
from codeguard.llm.client import get_llm
from codeguard.llm.retry import invoke_with_retry
from codeguard.schemas.findings import Finding
from codeguard.schemas.review import ReviewDecision
from codeguard.tools.file_tools import list_files, read_file
from codeguard.tools.lint_tools import run_ruff
from codeguard.validation.evidence import validate_evidence
from codeguard.validation.resolver import resolve_evidence
from codeguard.validation.ruff_validator import confirm_with_ruff


def run_review_agent(
    project_path: str,
    findings: list[dict],
    ruff_findings: list[dict] | None = None
) -> dict:

    start_time = time.perf_counter()

    if ruff_findings is None:
        ruff_findings = run_ruff(project_path)

    model = get_llm().with_structured_output(
        ReviewDecision,
        method="json_schema",
        include_raw=True
    )

    accepted = []
    rejected = []
    unverified = []

    input_tokens = 0
    output_tokens = 0
    llm_calls = 0
    ruff_confirmed = 0
    lines_corrected = 0

    allowed_files = set(list_files(project_path))

    for item in findings:

        finding = Finding.model_validate(item)

        resolved = resolve_evidence(
            project_path,
            finding
        )

        if resolved is not None:

            if (
                resolved.start_line != finding.start_line
                or resolved.end_line != finding.end_line
            ):
                lines_corrected += 1

                print(
                    f"Lines corrected: "
                    f"{finding.start_line}-{finding.end_line} "
                    f"-> "
                    f"{resolved.start_line}-{resolved.end_line}"
                )

            finding = resolved

        confirmed = confirm_with_ruff(
            project_path,
            finding,
            ruff_findings
        )

        if confirmed is not None:

            print("Confirmed by Ruff:", confirmed.title)

            accepted.append(confirmed.model_dump())
            ruff_confirmed += 1

            continue

        if finding.file_path not in allowed_files:

            rejected.append({
                "finding": item,
                "reason": "File not found in project"
            })

            continue

        file = read_file(
            project_path,
            finding.file_path
        )

        lines = file["content"].splitlines()

        if not 1 <= finding.start_line <= finding.end_line <= len(lines):

            unverified.append({
                "finding": item,
                "reason": "Invalid line numbers"
            })

            continue

        start = max(0, finding.start_line - 9)
        end = min(len(lines), finding.end_line + 8)

        numbered_code = "\n".join(
            f"{i + 1}: {lines[i]}"
            for i in range(start, end)
        )

        if len(numbered_code) > 6000:

            unverified.append({
                "finding": item,
                "reason": "Source fragment too large"
            })

            continue

        llm_calls += 1

        messages = [
            SystemMessage(content=REVIEW_AGENT_PROMPT),
            HumanMessage(content=f"""
            Proposed finding:
            {finding.model_dump_json()}

            Source code:
            {numbered_code}
            """)
        ]

        response = invoke_with_retry(
            lambda messages=messages: model.invoke(messages)
        )

        usage = response["raw"].usage_metadata or {}

        input_tokens += usage.get("input_tokens", 0)
        output_tokens += usage.get("output_tokens", 0)

        decision = response["parsed"]

        if response["parsing_error"] or decision is None:

            unverified.append({
                "finding": item,
                "reason": "Structured output error"
            })

            continue

        if decision.verdict == "reject":

            rejected.append({
                "finding": item,
                "reason": decision.reason
            })

            continue

        reviewed = decision.finding

        if (
            reviewed is not None
            and reviewed.file_path == finding.file_path
        ):

            resolved = resolve_evidence(
                project_path,
                reviewed
            )

            if resolved is not None:

                if (
                    resolved.start_line != reviewed.start_line
                    or resolved.end_line != reviewed.end_line
                ):
                    lines_corrected += 1

                reviewed = resolved

        if (
            reviewed is None
            or reviewed.file_path != finding.file_path
            or not validate_evidence(project_path, reviewed)
        ):

            unverified.append({
                "finding": item,
                "reason": "Invalid reviewed evidence"
            })

            continue

        accepted.append(reviewed.model_dump())

    unique_findings = {
        json.dumps(item, sort_keys=True): item
        for item in accepted
    }

    return {
        "agent": "review_agent",
        "findings": list(unique_findings.values()),
        "rejected": rejected,
        "unverified": unverified,
        "metrics": {
            "llm_calls": llm_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "ruff_confirmed": ruff_confirmed,
            "duplicates_removed": (
                len(accepted) - len(unique_findings)
            ),
            "execution_time": round(
                time.perf_counter() - start_time, 2
            ),
            "lines_corrected": lines_corrected,
        }
    }