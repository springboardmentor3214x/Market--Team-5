
from typing import Any

from pydantic import BaseModel, Field

from agents.technical_agent.technical_indicators import TechnicalAnalysisOutput

class TechnicalAgentResponse(BaseModel):
    """Validate the output returned by the Technical Agent."""

    success: bool
    ticker: str
    period: str
    total_records: int = Field(gt=0)

    technical_analysis: TechnicalAnalysisOutput

    historical_data: list[dict[str, Any]] = Field(
        min_length=1
    )
