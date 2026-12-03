import json
import time
from pathlib import Path

from codeguard.reporting.builder import build_report
from codeguard.workflow.graph import create_workflow
from evaluation.matcher import match_findings
from evaluation.metrics import calculate_metrics

PROJECT_PATH = "evaluation/dataset/project"

GROUND_TRUTH_PATH = Path(
    "evaluation/dataset/ground_truth.json"
)


def main():

    ground_truth = json.loads(
        GROUND_TRUTH_PATH.read_text(encoding="utf-8")
    )

    start = time.perf_counter()

    workflow = create_workflow()

    state = workflow.invoke(
        {
            "project_path": PROJECT_PATH,
            "pending": [],
            "findings": [],
            "rejected": [],
            "unverified": [],
            "revision_count": 0,
            "max_revisions": 1,
            "metrics": []
        },
        config={
            "recursion_limit": 30
        }
    )

    execution_time = time.perf_counter() - start

    report = build_report(state)

    predictions = report["findings"]

    matching = match_findings(
        predictions,
        ground_truth
    )

    metrics = calculate_metrics(
        tp=matching["tp"],
        fp=matching["fp"],
        fn=matching["fn"]
    )

    result = {
        "approach": "multi_agent",

        "metrics": {
            **metrics,
            **report["metrics"]["total"],
            "execution_time": round(execution_time, 4)
        },

        "predictions": predictions,
        "matching": matching,

        "rejected": report["rejected"],
        "unverified": report["unverified"],

        "revision_count": state["revision_count"],

        "agent_metrics": report["metrics"]["by_agent"]
    }

    output_dir = Path("evaluation/results")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = output_dir / "multi_agent.json"

    output_path.write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print(json.dumps(
        result["metrics"],
        indent=4
    ))


if __name__ == "__main__":
    main()