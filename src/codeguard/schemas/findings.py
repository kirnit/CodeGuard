from typing import Literal

from pydantic import BaseModel, Field


class Finding(BaseModel):
    file_path: str = Field(
        description="Relative path to the Python file"
    )

    start_line: int = Field(
        ge=1,
        description="First line of the issue"
    )

    end_line: int = Field(
        ge=1,
        description="Last line of the issue"
    )

    category: Literal["bug", "quality", "security"]

    severity: Literal["low", "medium", "high", "critical"]

    title: str = Field(
        description="Short title of the issue"
    )

    description: str = Field(
        description="Explanation of the problem"
    )

    evidence: str = Field(
        description="Code fragment demonstrating the issue"
    )

    suggestion: str = Field(
        description="Recommended way to fix the issue"
    )


class AgentResult(BaseModel):
    findings: list[Finding] = Field(
        description="List of detected issues. Empty if none found."
    )