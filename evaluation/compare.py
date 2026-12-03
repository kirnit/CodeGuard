import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

RESULTS_DIR = Path("evaluation/results")

EXPERIMENTS = {
    "Ruff": "ruff_baseline.json",
    "Single Agent": "single_baseline.json",
    "Multi-Agent": "multi_agent.json"
}


def load_results() -> dict:

    results = {}

    for name, filename in EXPERIMENTS.items():

        path = RESULTS_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Experiment result not found: {path}"
            )

        result = json.loads(
            path.read_text(encoding="utf-8")
        )

        results[name] = result["metrics"]

    return results


def build_table(results: dict) -> str:

    metrics = {
        "TP": "tp",
        "FP": "fp",
        "FN": "fn",
        "Precision": "precision",
        "Recall": "recall",
        "F1-score": "f1",
        "Execution time (s)": "execution_time",
        "LLM calls": "llm_calls",
        "Total tokens": "total_tokens"
    }

    lines = [
        "| Metric | Ruff | Single Agent | Multi-Agent |",
        "|---|---:|---:|---:|"
    ]

    for label, key in metrics.items():

        values = []

        for result in results.values():

            value = result[key]

            if key in {"precision", "recall", "f1"}:
                value = f"{value:.2%}"

            elif key == "execution_time":
                value = f"{value:.2f}"

            else:
                value = str(value)

            values.append(value)

        lines.append(
            f"| {label} | "
            + " | ".join(values)
            + " |"
        )

    return "\n".join(lines)


def plot_quality(results: dict):

    names = list(results.keys())

    x = np.arange(len(names))
    width = 0.25

    fig, ax = plt.subplots(figsize=(9, 5))

    for i, metric in enumerate(
        ["precision", "recall", "f1"]
    ):

        values = [
            result[metric] * 100
            for result in results.values()
        ]

        bars = ax.bar(
            x + (i - 1) * width,
            values,
            width,
            label=metric.upper()
        )

        ax.bar_label(
            bars,
            fmt="%.1f%%",
            padding=3
        )

    ax.set_xticks(x, names)
    ax.set_ylim(0, 115)
    ax.set_ylabel("Score (%)")
    ax.set_title("CodeGuard — Detection Quality")
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        RESULTS_DIR / "quality.png",
        dpi=200
    )

    plt.close(fig)


def plot_metric(
    results: dict,
    metric: str,
    title: str,
    ylabel: str,
    filename: str
):

    names = list(results.keys())

    values = [
        result[metric]
        for result in results.values()
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(names, values)

    ax.bar_label(
        bars,
        fmt="%.2f" if metric == "execution_time" else "%.0f",
        padding=4
    )

    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.margins(y=0.15)

    fig.tight_layout()

    fig.savefig(
        RESULTS_DIR / filename,
        dpi=200
    )

    plt.close(fig)


def main():

    results = load_results()

    table = build_table(results)

    report = (
        "# CodeGuard Evaluation\n\n"
        + table
        + "\n"
    )

    output_path = RESULTS_DIR / "comparison.md"

    output_path.write_text(
        report,
        encoding="utf-8"
    )

    plot_quality(results)

    plot_metric(
        results,
        metric="execution_time",
        title="Execution Time",
        ylabel="Seconds",
        filename="execution_time.png"
    )

    plot_metric(
        results,
        metric="total_tokens",
        title="Token Consumption",
        ylabel="Tokens",
        filename="tokens.png"
    )

    print(report)

    print(
        "\nComparison saved to evaluation/results/"
    )


if __name__ == "__main__":
    main()