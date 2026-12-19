
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from supervisor.workflow import run_research


router = APIRouter(
    prefix="/api",
    tags=["Multi-Agent Research"]
)


# ==========================================
# REQUEST MODEL
# ==========================================

class ResearchRequest(BaseModel):

    company_name: str = Field(min_length=1)
    symbol: str = Field(min_length=1)
    market: str
    period: str = "1y"

    @field_validator("company_name", "symbol")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Field cannot be empty")

        return value.strip()

    @field_validator("market")
    @classmethod
    def validate_market(cls, value):

        value = value.strip().lower()

        if value not in ["india", "us"]:
            raise ValueError("Market must be india or us")

        return value

    @field_validator("period")
    @classmethod
    def validate_period(cls, value):

        allowed_periods = [
            "1mo", "3mo", "6mo", "1y", "2y", "5y"
        ]

        if value not in allowed_periods:
            raise ValueError(
                "Period must be 1mo, 3mo, 6mo, 1y, 2y or 5y"
            )

        return value


# ==========================================
# MULTI-AGENT RESEARCH API
# ==========================================

@router.post("/research")
async def perform_research(request: ResearchRequest):

    try:

        initial_state = {
            "company_name": request.company_name,
            "symbol": request.symbol,
            "market": request.market,
            "period": request.period
        }

        result = await run_research(initial_state)

        final_result = result.get("final_result")

        if not final_result:
            raise HTTPException(
                status_code=500,
                detail="Supervisor did not produce a final result."
            )

        return {
            "success": True,
            "research": final_result
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Multi-agent research failed: {str(e)}"
        )
