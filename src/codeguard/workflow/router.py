from codeguard.workflow.state import WorkflowState


def route_review(state: WorkflowState) -> str:

    has_unverified = bool(state["unverified"])

    can_retry = (
        state["revision_count"]
        < state["max_revisions"]
    )

    if has_unverified and can_retry:
        return "revise"

    return "finish"