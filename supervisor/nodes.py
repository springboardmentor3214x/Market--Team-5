
from pydantic import ValidationError

from agents.fundamental_agent.fundamental_service import (  # pyright: ignore[reportMissingImports]
    FundamentalAnalysisAgent
)

from stock_data import get_historical_stock_data

from agents.technical_agent.technical_indicators import (
    calculate_technical_indicators,
    interpret_technical_indicators
)

from schemas.fundamental_schema import FundamentalAnalysisResponse
from schemas.technical_schema import TechnicalAgentResponse


# Initialize Fundamental Agent
fundamental_agent = FundamentalAnalysisAgent()


# 1. Fundamental Agent Node
def fundamental_node(state: dict):

    attempts = state.get("fundamental_attempts", 0) + 1

    try:
        result = fundamental_agent.analyse(
            symbol=state["symbol"]
        )

        return {
            "fundamental_result": result,
            "fundamental_status": "completed",
            "fundamental_error": "",
            "fundamental_attempts": attempts
        }

    except Exception as e:
        return {
            "fundamental_status": "failed",
            "fundamental_error": str(e),
            "fundamental_attempts": attempts
        }


# 2. Technical Agent Node
def technical_node(state: dict):

    attempts = state.get("technical_attempts", 0) + 1

    try:
        symbol = state["symbol"]
        period = state.get("period", "1y")

        historical_data = get_historical_stock_data(
            symbol, period
        )

        if historical_data is None or historical_data.empty:
            raise ValueError("No historical stock data available.")

        calculated_data = calculate_technical_indicators(
            historical_data
        )

        analysis = interpret_technical_indicators(
            calculated_data, symbol
        )

        result = {
            "success": True,
            "ticker": symbol,
            "period": period,
            "total_records": len(calculated_data),
            "technical_analysis": analysis.model_dump(),
            "historical_data": (
                calculated_data.astype(object)
                .where(calculated_data.notna(), None)
                .to_dict(orient="records")
            )
        }

        return {
            "technical_result": result,
            "technical_status": "completed",
            "technical_error": "",
            "technical_attempts": attempts
        }

    except Exception as e:
        return {
            "technical_status": "failed",
            "technical_error": str(e),
            "technical_attempts": attempts
        }


# 3. Validate Agent Outputs
def validate_agent_outputs(results, statuses):

    validation = {}

    # Validate Fundamental Agent
    result = results.get("fundamental")

    if statuses.get("fundamental") != "completed":
        validation["fundamental"] = {
            "valid": False,
            "reason": "Fundamental Agent failed."
        }

    else:
        try:
            validated = FundamentalAnalysisResponse.model_validate(
                result
            )

            if not validated.metrics:
                raise ValueError("Fundamental metrics cannot be empty.")

            if not validated.report.strip():
                raise ValueError("Fundamental report cannot be empty.")

            validation["fundamental"] = {
                "valid": True,
                "reason": "Fundamental output is valid."
            }

        except (ValidationError, ValueError, AttributeError, TypeError) as e:
            validation["fundamental"] = {
                "valid": False,
                "reason": str(e)
            }

    # Validate Technical Agent
    result = results.get("technical")

    if statuses.get("technical") != "completed":
        validation["technical"] = {
            "valid": False,
            "reason": "Technical Agent failed."
        }

    else:
        try:
            TechnicalAgentResponse.model_validate(result)

            validation["technical"] = {
                "valid": True,
                "reason": "Technical output is valid."
            }

        except (ValidationError, ValueError, TypeError) as e:
            validation["technical"] = {
                "valid": False,
                "reason": str(e)
            }

    return validation


# 4. Supervisor Node
def supervisor_node(state: dict):

    results = {
        "fundamental": state.get("fundamental_result"),
        "technical": state.get("technical_result")
    }

    statuses = {
        "fundamental": state.get("fundamental_status", "not_started"),
        "technical": state.get("technical_status", "not_started")
    }

    errors = {
        "fundamental": state.get("fundamental_error"),
        "technical": state.get("technical_error")
    }

    validation = validate_agent_outputs(results, statuses)

    failed_agents = [
        agent for agent, item in validation.items()
        if not item["valid"]
    ]

    overall_status = (
        "completed" if not failed_agents else "partial"
    )

    return {
        "final_result": {
            "symbol": state.get("symbol"),
            "agent_results": results,
            "agent_status": statuses,
            "errors": errors,
            "output_validation": validation,
            "failed_agents": failed_agents,
            "overall_status": overall_status
        }
    }
