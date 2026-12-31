
from pydantic import BaseModel
from typing import Any


class FundamentalAnalysisResponse(BaseModel):
    """Validate the output returned by the Fundamental Agent."""

    metrics: dict[str, Any]
    history: dict[str, Any]
    peers: dict[str, Any]
    data_issues: list[str]
    report: str
