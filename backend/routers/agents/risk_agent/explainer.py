
import os
import json

from dotenv import load_dotenv
from groq import Groq

from schemas.risk_schema import (
    RiskAnalysisResponse,
    RiskInterpretation
)


# -----------------------------------------
# 1. Load Groq Configuration
# -----------------------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")


# -----------------------------------------
# 2. Groq Risk Interpretation
# -----------------------------------------

def explain_risk_report(risk_report):

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing from the .env file."
        )

    if not GROQ_MODEL:
        raise ValueError(
            "GROQ_MODEL is missing from the .env file."
        )

    # Validate Python-generated report
    validated_report = RiskAnalysisResponse.model_validate(
        risk_report
    )

    report_data = validated_report.model_dump()

    client = Groq(api_key=GROQ_API_KEY)

    try:

        # ---------------------------------
        # Tool: Retrieve Validated Evidence
        # ---------------------------------

        def get_validated_risk_evidence():

            """
            Retrieves validated numerical risk results,
            company information and financial risk findings.
            """

            return json.dumps(
                report_data,
                default=str
            )

        # ---------------------------------
        # Groq Instructions
        # ---------------------------------

        prompt = """
        You are a professional financial risk analysis assistant.

        IMPORTANT:
        Return your final interpretation in valid JSON format.
        The JSON must match the RiskInterpretation Pydantic schema.
        Do not include Markdown code fences or additional text.

        First, call the get_validated_risk_evidence tool
        to retrieve the stock risk report.

        Analyze the evidence and return a structured interpretation.

        YOUR RESPONSIBILITIES:

        1. Identify relevant sector-related risks.
        2. Generate a positive scenario.
        3. Generate a neutral scenario.
        4. Generate a negative scenario.
        5. Identify conflicting findings if available.
        6. Explain missing information.
        7. Explain uncertainties and limitations.
        8. Provide a clear overall risk summary.

        IMPORTANT RULES:

        - Never invent stock prices or financial figures.
        - Never modify Python-calculated numerical metrics.
        - Do not assume that a company's sector automatically
          proves a particular risk exists.
        - Distinguish general sector risks from verified company risks.
        - Scenarios must be hypothetical possibilities, not predictions.
        - If evidence is unavailable, clearly mention it.
        - Do not claim that other agents' findings are available
          when they have not been supplied.
        - Do not provide guaranteed investment advice.
        - Explain everything in simple English.

        JSON REQUIREMENTS:

        Return exactly these top-level fields:

        {
            "sector_risks": [],
            "alternative_scenarios": [],
            "conflicting_findings": [],
            "uncertainties_and_limitations": [],
            "risk_summary": "Overall risk summary"
        }

        ALTERNATIVE SCENARIOS:

        The alternative_scenarios field MUST contain exactly
        three objects.

        Each object MUST contain these three fields:

        {
            "scenario": "Positive",
            "description": "Description of the scenario",
            "possible_impact": "Possible impact on the stock"
        }

        Generate these three scenario values:

        1. "Positive"
        2. "Neutral"
        3. "Negative"

        STRICT SCENARIO RULES:

        - Use the field name "scenario".
        - NEVER use "scenario_type".
        - Every scenario must contain "description".
        - Every scenario must contain "possible_impact".
        - Do not omit any of these fields.

        SECTOR RISK RULES:

        - sector_risks must contain objects matching the
          FinancialRisk Pydantic model.
        - Use the exact field names and allowed values
          from the supplied evidence/schema.
        - If no relevant sector risk is supported, return [].

        OTHER RULES:

        - conflicting_findings must always be a list of strings.
        - uncertainties_and_limitations must always be a list of strings.
        - risk_summary must be a non-empty string.
        - Do not add extra top-level fields.
        - Return valid JSON only.
        """

        # ---------------------------------
        # Tool Definition
        # ---------------------------------

        tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_validated_risk_evidence",
                    "description": (
                        "Retrieve validated Python-generated "
                        "stock risk analysis results."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            }
        ]

        messages = [
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": (
                    "Analyze the validated stock risk report "
                    "and return the interpretation in JSON format."
                )
            }
        ]

        # ---------------------------------
        # First Groq Call: Tool Calling
        # ---------------------------------

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            tools=tools,
            tool_choice="required",
            temperature=0.2
        )

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            raise ValueError(
                "Groq did not call the risk evidence tool."
            )

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # ---------------------------------
        # Execute Tool
        # ---------------------------------

        for tool_call in assistant_message.tool_calls:

            if (
                tool_call.function.name
                == "get_validated_risk_evidence"
            ):

                evidence = get_validated_risk_evidence()

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": evidence
                })

            else:
                raise ValueError(
                    "Groq requested an unknown tool."
                )

        # ---------------------------------
        # Second Groq Call: Interpretation
        # ---------------------------------

        final_response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            response_format={
                "type": "json_object"
            },
            temperature=0.2
        )

        # ---------------------------------
        # Parse Groq Response
        # ---------------------------------

        response_content = (
            final_response.choices[0].message.content
        )

        if not response_content:
            raise ValueError(
                "Groq returned an empty interpretation."
            )

        interpretation = json.loads(response_content)

        # ---------------------------------
        # Validate Groq Response with Pydantic
        # ---------------------------------

        validated_interpretation = (
            RiskInterpretation.model_validate(
                interpretation
            )
        )

        return validated_interpretation.model_dump()

    finally:
        client.close()