import argparse
import time
from pathlib import Path

from codeguard.reporting.builder import build_report, save_reports
from codeguard.workflow.graph import create_workflow


def parse_args():

    parser = argparse.ArgumentParser(
        prog="codeguard",
        description="Multi-agent Python code review system"
    )

    parser.add_argument(
        "--project",
        type=str,
        default="sample_project",
        help="Path to the Python project"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="reports",
        help="Directory for generated reports"
    )

    parser.add_argument(
        "--max-revisions",
        type=int,
        default=1,
        help="Maximum number of revision rounds"
    )

    args = parser.parse_args()

    if args.max_revisions < 0:
        parser.error("--max-revisions must be non-negative")

    if not Path(args.project).is_dir():
        parser.error(f"Project not found: {args.project}")

    return args


def main():

    args = parse_args()

    start = time.perf_counter()

    project_path = str(Path(args.project).resolve())

    print("CodeGuard — Multi-Agent Code Review")
    print(f"Project: {project_path}")
    print(f"Max revisions: {args.max_revisions}")
    print()

    workflow = create_workflow()

    result = workflow.invoke(
        {
            "project_path": project_path,
            "pending": [],
            "findings": [],
            "rejected": [],
            "unverified": [],
            "revision_count": 0,
            "max_revisions": args.max_revisions,
            "metrics": []
        },
        config={
            "recursion_limit": 30 + args.max_revisions * 2
        }
    )

    report = build_report(result)

    save_reports(report, args.output)

    execution_time = time.perf_counter() - start

    print("\nAnalysis completed.")
    print("Findings:", report["summary"]["total"])
    print("Rejected:", len(report["rejected"]))
    print("Unverified:", len(report["unverified"]))
    print(f"Execution time: {execution_time:.2f}s")
    print(f"Reports saved to: {args.output}")


if __name__ == "__main__":
    main()