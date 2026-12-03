from langchain_core.messages import SystemMessage
from langchain_core.tools import BaseTool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from codeguard.llm.client import get_llm
from codeguard.llm.retry import invoke_with_retry


class AgentState(MessagesState):
    steps: int
    limit_reached: bool


def create_agent(
    system_prompt: str,
    tools: list[BaseTool],
    max_steps: int = 5
):

    if max_steps < 1:
        raise ValueError("max_steps must be positive")

    model = get_llm()
    model_with_tools = model.bind_tools(tools)

    def call_model(state: AgentState) -> dict:

        messages = [
            SystemMessage(content=system_prompt)
        ] + state["messages"]

        steps = state["steps"] + 1

        if steps >= max_steps:

            final_messages = messages + [
                SystemMessage(
                    content=(
                        "Finish the analysis using "
                        "the information already collected."
                    )
                )
            ]

            response = invoke_with_retry(
                lambda: model.invoke(final_messages)
            )

        else:

            response = invoke_with_retry(
                lambda: model_with_tools.invoke(messages)
            )

        return {
            "messages": [response],
            "steps": steps,
            "limit_reached": steps >= max_steps
        }

    def route(state: AgentState) -> str:

        if state["limit_reached"]:
            return END

        if state["messages"][-1].tool_calls:
            return "tools"

        return END

    builder = StateGraph(AgentState)

    builder.add_node("agent", call_model)

    builder.add_node(
        "tools",
        ToolNode(tools, handle_tool_errors=True)
    )

    builder.add_edge(START, "agent")

    builder.add_conditional_edges(
        "agent",
        route,
        {
            "tools": "tools",
            END: END
        }
    )

    builder.add_edge("tools", "agent")

    return builder.compile()