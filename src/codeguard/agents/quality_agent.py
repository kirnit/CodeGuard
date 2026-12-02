from codeguard.agents.runner import run_agent
from codeguard.agents.prompts import QUALITY_AGENT_PROMPT


def run_quality_agent(
    project_path: str,
    max_steps: int = 5
) -> dict:

    return run_agent(
        project_path=project_path,
        agent_name="quality_agent",
        system_prompt=QUALITY_AGENT_PROMPT,
        task="Find code quality issues in this Python project.",
        category="quality",
        max_steps=max_steps
    )