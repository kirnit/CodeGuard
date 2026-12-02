from langgraph.graph import StateGraph, START, END

from codeguard.workflow.state import WorkflowState

from codeguard.workflow.nodes import (
    bug_node,
    quality_node,
    review_node,
    revision_node
)

from codeguard.workflow.router import route_review


def create_workflow():

    builder = StateGraph(WorkflowState)

    builder.add_node("bug", bug_node)
    builder.add_node("quality", quality_node)
    builder.add_node("review", review_node)
    builder.add_node("revision", revision_node)

    builder.add_edge(START, "bug")
    builder.add_edge("bug", "quality")
    builder.add_edge("quality", "review")

    builder.add_conditional_edges(
        "review",
        route_review,
        {
            "revise": "revision",
            "finish": END
        }
    )

    builder.add_edge("revision", "review")

    return builder.compile()