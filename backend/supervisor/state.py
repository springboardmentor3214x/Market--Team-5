
from typing import TypedDict, Any


class ResearchState(TypedDict, total=False):

    # Company information
    company_name: str
    symbol: str
    market: str
    period: str

    # Agent results
    fundamental_result: Any
    technical_result: Any
    news_result: Any
    risk_result: Any

    # Agent statuses
    fundamental_status: str
    technical_status: str
    news_status: str
    risk_status: str

    # Agent errors
    fundamental_error: str
    technical_error: str
    news_error: str
    risk_error: str

    # Agent attempt counters
    fundamental_attempts: int
    technical_attempts: int
    news_attempts: int
    risk_attempts: int

    # Output validation
    output_validation: dict

    # Final consolidated result
    final_result: dict
