from codeguard.agents.prompts import SINGLE_AGENT_PROMPT
from codeguard.agents.runner import run_agent


def run_single_agent(
    project_path: str,
    max_steps: int = 10
) -> dict:

    return run_agent(
        project_path=project_path,
        agent_name="single_agent",
        system_prompt=SINGLE_AGENT_PROMPT,
        task=(
            "Find bugs and code quality issues "
            "in this Python project."
        ),
        category=None,
        max_steps=max_steps
    )