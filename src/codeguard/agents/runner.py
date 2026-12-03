import time
from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage

from codeguard.agents.base import create_agent
from codeguard.agents.debug import save_agent_debug
from codeguard.llm.client import get_llm
from codeguard.llm.retry import invoke_with_retry
from codeguard.schemas.findings import AgentResult
from codeguard.tools.context import build_project_context
from codeguard.tools.registry import create_tools


def run_agent(
    project_path: str,
    agent_name: str,
    system_prompt: str,
    task: str,
    category: Literal["bug", "quality", "security"] | None,
    max_steps: int = 5
) -> dict:

    start_time = time.perf_counter()

    context = build_project_context(project_path)

    tools = create_tools(project_path)

    agent = create_agent(
        system_prompt=system_prompt,
        tools=tools,
        max_steps=max_steps
    )

    state = agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content=f"""
                    TASK:
                    {task}

                    PROJECT CONTEXT:
                    {context}
                    """
                )
            ],
            "steps": 0,
            "limit_reached": False
        },
        config={
            "recursion_limit": max_steps * 2 + 5
        }
    )

    analysis = state["messages"][-1].content

    if category is None:
        category_instruction = (
            "Include findings of all supported categories."
        )
    else:
        category_instruction = (
            f"Include only findings of category: {category}."
        )

    structured_model = get_llm().with_structured_output(
        AgentResult,
        method="json_schema",
        include_raw=True
    )

    response = invoke_with_retry(
        lambda: structured_model.invoke([
            SystemMessage(content=f"""
            Convert the code analysis into structured findings.
            Include only findings of category: {category_instruction}.
            Preserve exact file paths, line numbers and evidence.
            Do not add new findings.
            """),
            HumanMessage(content=analysis)
        ])
    )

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
        if category is None or finding.category == category
    ]

    save_agent_debug(
        agent_name=agent_name,
        data={
            "agent": agent_name,
            "project_path": project_path,
            "category": category,
            "task": task,

            "context": context,

            "messages": [
                message.model_dump(mode="json")
                for message in state["messages"]
            ],

            "raw_analysis": analysis,

            "structured_raw": (
                response["raw"].model_dump(mode="json")
            ),

            "structured_findings": [
                finding.model_dump()
                for finding in result.findings
            ],

            "filtered_findings": findings,

            "steps": state["steps"],
            "limit_reached": state["limit_reached"]
        }
    )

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