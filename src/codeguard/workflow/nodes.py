import json

from codeguard.agents.bug_agent import run_bug_agent
from codeguard.agents.prompts import BUG_AGENT_PROMPT, QUALITY_AGENT_PROMPT
from codeguard.agents.quality_agent import run_quality_agent
from codeguard.agents.review_agent import run_review_agent
from codeguard.agents.runner import run_agent
from codeguard.tools.lint_tools import run_ruff
from codeguard.validation.deduplication import deduplicate_findings
from codeguard.workflow.state import WorkflowState


def bug_node(state: WorkflowState) -> dict:

    print("Running Bug Agent...", flush=True)

    result = run_bug_agent(state["project_path"])

    pending = [
        {
            "source": "bug_agent",
            "finding": item
        }
        for item in result["findings"]
    ]

    return {
        "pending": pending,
        "metrics": state["metrics"] + [
            {
                "agent": "bug_agent",
                **result["metrics"]
            }
        ]
    }


def quality_node(state: WorkflowState) -> dict:

    print("Running Quality Agent...", flush=True)

    result = run_quality_agent(state["project_path"])

    pending = [
        {
            "source": "quality_agent",
            "finding": item
        }
        for item in result["findings"]
    ]

    return {
        "pending": state["pending"] + pending,
        "metrics": state["metrics"] + [
            {
                "agent": "quality_agent",
                **result["metrics"]
            }
        ]
    }


def review_node(state: WorkflowState) -> dict:

    print("Running Review Agent...", flush=True)

    accepted = list(state["findings"])
    rejected = list(state["rejected"])
    unverified = list(state["unverified"])
    metrics = list(state["metrics"])

    ruff_findings = run_ruff(state["project_path"])

    pending = deduplicate_findings(
        project_path=state["project_path"],
        entries=state["pending"],
        ruff_findings=ruff_findings
    )

    duplicates_removed = (
        len(state["pending"]) - len(pending)
    )

    print(
        f"Duplicates removed before review: "
        f"{duplicates_removed}",
        flush=True
    )

    metrics.append({
        "agent": "deduplication",
        "duplicates_removed": duplicates_removed
    })

    for entry in pending:

        result = run_review_agent(
            project_path=state["project_path"],
            findings=[entry["finding"]],
            ruff_findings=ruff_findings
        )

        accepted.extend(result["findings"])

        for item in result["rejected"]:
            rejected.append({
                **item,
                "source": entry["source"]
            })

        for item in result["unverified"]:
            unverified.append({
                **item,
                "source": entry["source"]
            })

        metrics.append({
            "agent": "review_agent",
            **result["metrics"]
        })

    unique = {
        json.dumps(item, sort_keys=True): item
        for item in accepted
    }

    return {
        "findings": list(unique.values()),
        "rejected": rejected,
        "unverified": unverified,
        "pending": [],
        "metrics": metrics
    }

def revision_node(state: WorkflowState) -> dict:

    revision = state["revision_count"] + 1

    print(f"Revision round {revision}...", flush=True)

    pending = []
    unverified = []
    metrics = list(state["metrics"])

    for entry in state["unverified"]:

        source = entry["source"]
        finding = entry["finding"]
        reason = entry["reason"]

        if source == "bug_agent":
            prompt = BUG_AGENT_PROMPT
            category = "bug"
        else:
            prompt = QUALITY_AGENT_PROMPT
            category = "quality"

        task = f"""
        Reinvestigate this specific finding.

        Original finding:
        {json.dumps(finding, ensure_ascii=False)}

        Review problem:
        {reason}

        Read the relevant source code again.

        Correct the original finding and provide
        exact evidence and line numbers.

        Do not search for unrelated issues.
        Return at most one finding.
        """

        result = run_agent(
            project_path=state["project_path"],
            agent_name=source,
            system_prompt=prompt,
            task=task,
            category=category,
            max_steps=4
        )

        metrics.append({
            "agent": source,
            "revision": revision,
            **result["metrics"]
        })

        candidates = [
            item
            for item in result["findings"]
            if item["file_path"] == finding["file_path"]
        ]

        if len(candidates) == 1:

            pending.append({
                "source": source,
                "finding": candidates[0]
            })

        else:
            unverified.append(entry)

    return {
        "pending": pending,
        "unverified": unverified,
        "revision_count": revision,
        "metrics": metrics
    }