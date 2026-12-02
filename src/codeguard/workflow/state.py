from typing import TypedDict


class WorkflowState(TypedDict):

    project_path: str

    pending: list[dict]

    findings: list[dict]
    rejected: list[dict]
    unverified: list[dict]

    revision_count: int
    max_revisions: int

    metrics: list[dict]