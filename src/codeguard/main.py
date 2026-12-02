from codeguard.workflow.graph import create_workflow
from codeguard.reporting.builder import (
    build_report,
    save_reports
)


def main():

    workflow = create_workflow()

    result = workflow.invoke(
        {
            "project_path": "sample_project",
            "pending": [],
            "findings": [],
            "rejected": [],
            "unverified": [],
            "revision_count": 0,
            "max_revisions": 1,
            "metrics": []
        },
        config={"recursion_limit": 30}
    )

    report = build_report(result)

    save_reports(report)

    print("\nAnalysis completed.")
    print("Findings:", report["summary"]["total"])
    print("Reports saved to reports/")


if __name__ == "__main__":
    main()