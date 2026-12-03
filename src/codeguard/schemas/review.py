from typing import Literal

from pydantic import BaseModel, Field

from codeguard.schemas.findings import Finding


class ReviewDecision(BaseModel):

    verdict: Literal["confirm", "revise", "reject"]

    reason: str = Field(
        description="Explanation of the review decision"
    )

    finding: Finding | None = Field(
        description="Reviewed finding, or null if rejected"
    )