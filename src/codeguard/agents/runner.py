import time

from typing import Literal
from langchain_core.messages import SystemMessage, HumanMessage

from codeguard.agents.base import create_agent
from codeguard.tools.registry import create_tools
from codeguard.llm.client import get_llm
from codeguard.schemas.findings import AgentResult


def run_agent(
    project_path: str,
    agent_name: str,
    system_prompt: str,
    task: str,
    category: Literal["bug", "quality", "security"],
    max_steps: int = 5
) -> dict:

    start_time = time.perf_counter()

    tools = create_tools(project_path)

    agent = create_agent(
        system_prompt=system_prompt,
        tools=tools,
        max_steps=max_steps
    )

    state = agent.invoke(
        {
            "messages": [
                HumanMessage(content=task)
            ],
            "steps": 0,
            "limit_reached": False
        },
        config={
            "recursion_limit": max_steps * 2 + 5
        }
    )

    analysis = state["messages"][-1].content

    structured_model = get_llm().with_structured_output(
        AgentResult,
        method="json_schema",
        include_raw=True
    )

    response = structured_model.invoke([
        SystemMessage(
            content=f"""
            Convert the code analysis into structured findings.

            Include only findings of category: {category}.
            Preserve exact file paths, line numbers and evidence.
            Do not add new findings.
            """
        ),
        HumanMessage(content=analysis)
    ])

    if response["parsing_error"] is not None:
        raise RuntimeError(
            f"Structured output error: "
            f"{response['parsing_error']}"
        )

    result = response["parsed"]

    if result is None:
        raise RuntimeError("No structured result returned")

    input_tokens = 0
    output_tokens = 0

    messages = state["messages"] + [response["raw"]]

    for message in messages:

        usage = getattr(message, "usage_metadata", None)

        if usage:
            input_tokens += usage.get("input_tokens", 0)
            output_tokens += usage.get("output_tokens", 0)

    findings = [
        finding.model_dump()
        for finding in result.findings
        if finding.category == category
    ]

    return {
        "agent": agent_name,
        "findings": findings,
        "metrics": {
            "llm_calls": state["steps"] + 1,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "execution_time": round(
                time.perf_counter() - start_time, 2
            ),
            "limit_reached": state["limit_reached"],
            "filtered_findings": len(result.findings) - len(findings)
        }
    }