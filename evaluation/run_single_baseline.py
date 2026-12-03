import json
import time
from pathlib import Path

from codeguard.agents.single_agent import run_single_agent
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

    agent_result = run_single_agent(
        project_path=PROJECT_PATH,
        max_steps=10
    )

    execution_time = time.perf_counter() - start

    predictions = agent_result["findings"]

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
        "approach": "single_agent",

        "metrics": {
            **metrics,
            **agent_result["metrics"],
            "execution_time": round(execution_time, 4)
        },

        "predictions": predictions,
        "matching": matching
    }

    output_dir = Path("evaluation/results")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = output_dir / "single_baseline.json"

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