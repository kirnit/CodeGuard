import json
import time
from pathlib import Path

from codeguard.tools.lint_tools import run_ruff
from codeguard.validation.ruff_validator import RUFF_RULES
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

    issues = run_ruff(PROJECT_PATH)

    execution_time = time.perf_counter() - start

    predictions = []

    for issue in issues:

        rule = RUFF_RULES.get(issue["code"])

        predictions.append({
            "file_path": issue["file_path"],
            "start_line": issue["line"],
            "end_line": issue["line"],
            "category": (
                rule["category"] if rule else "unknown"
            ),
            "title": issue["message"],
            "code": issue["code"]
        })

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
        "approach": "ruff",
        "metrics": {
            **metrics,
            "execution_time": round(execution_time, 4),
            "llm_calls": 0,
            "total_tokens": 0
        },
        "predictions": predictions,
        "matching": matching
    }

    output_dir = Path("evaluation/results")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "ruff_baseline.json"

    output_path.write_text(
        json.dumps(result, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(result["metrics"], indent=4))


if __name__ == "__main__":
    main()