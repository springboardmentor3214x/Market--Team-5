
from typing import Any
from pydantic import BaseModel, Field
from technical_indicators import TechnicalAnalysisOutput  # pyright: ignore[reportMissingImports]


class TechnicalAgentResponse(BaseModel):
    """Validate the output returned by the Technical Agent."""

    success: bool
    ticker: str
    period: str
    total_records: int = Field(gt=0)
    technical_analysis: TechnicalAnalysisOutput
    historical_data: list[dict[str, Any]] = Field(min_length=1)