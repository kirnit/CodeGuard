from collections import Counter


def aggregate_metrics(metrics: list[dict]) -> dict:

    totals = {
        "llm_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "execution_time": 0.0,
        "ruff_confirmed": 0,
        "lines_corrected": 0,
        "duplicates_removed": 0
    }

    by_agent = {}

    for item in metrics:

        agent = item["agent"]

        if agent not in by_agent:
            by_agent[agent] = totals_template()

        for key in totals:

            value = item.get(key, 0)

            totals[key] += value
            by_agent[agent][key] += value

    totals["execution_time"] = round(
        totals["execution_time"], 2
    )

    for item in by_agent.values():
        item["execution_time"] = round(
            item["execution_time"], 2
        )

    return {
        "total": totals,
        "by_agent": by_agent
    }


def totals_template() -> dict:

    return {
        "llm_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "execution_time": 0.0,
        "ruff_confirmed": 0,
        "lines_corrected": 0,
        "duplicates_removed": 0
    }


def summarize_findings(findings: list[dict]) -> dict:

    return {
        "total": len(findings),
        "by_category": dict(
            Counter(item["category"] for item in findings)
        ),
        "by_severity": dict(
            Counter(item["severity"] for item in findings)
        )
    }