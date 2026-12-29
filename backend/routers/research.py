# import math
# from datetime import datetime, timezone
# from urllib.parse import urlparse

# from fastapi import APIRouter, HTTPException, Depends
# from pydantic import BaseModel, Field, field_validator
# from sqlalchemy.orm import Session

# from database import get_db
# from models import (
#     ResearchTask,
#     AgentResult,
#     SourceDocument,
#     ResearchReport,
# )
# from auth import get_current_user
# from models import User

# from supervisor.workflow import run_research

# from routers.report_generator import (
#     generate_research_report,
#     generate_markdown_report,
# )


# router = APIRouter(
#     prefix="/api",
#     tags=["Multi-Agent Research"]
# )


# # ==========================================
# # REQUEST MODEL
# # ==========================================

# class ResearchRequest(BaseModel):

#     company_name: str = Field(min_length=1)
#     symbol: str = Field(min_length=1)
#     market: str
#     period: str = "1y"

#     @field_validator("company_name", "symbol")
#     @classmethod
#     def validate_text(cls, value):
#         if not value.strip():
#             raise ValueError("Field cannot be empty")
#         return value.strip()

#     @field_validator("market")
#     @classmethod
#     def validate_market(cls, value):
#         value = value.strip().lower()

#         if value not in ["india", "us"]:
#             raise ValueError("Market must be india or us")

#         return value

#     @field_validator("period")
#     @classmethod
#     def validate_period(cls, value):
#         allowed_periods = [
#             "1mo", "3mo", "6mo", "1y", "2y", "5y"
#         ]

#         if value not in allowed_periods:
#             raise ValueError(
#                 "Period must be 1mo, 3mo, 6mo, 1y, 2y or 5y"
#             )

#         return value


# # ==========================================
# # JSON SERIALIZATION HELPER
# # ==========================================

# def to_json_safe(value):
#     """Convert agent output into values supported by PostgreSQL JSON."""

#     if value is None:
#         return None

#     if hasattr(value, "model_dump"):
#         return to_json_safe(value.model_dump())

#     if isinstance(value, dict):
#         return {
#             str(key): to_json_safe(item)
#             for key, item in value.items()
#         }

#     if isinstance(value, (list, tuple)):
#         return [to_json_safe(item) for item in value]

#     if isinstance(value, (datetime,)):
#         return value.isoformat()

#     if isinstance(value, float):
#         return value if math.isfinite(value) else None

#     if isinstance(value, (str, int, bool)):
#         return value

#     # Handle NumPy and similar scalar values.
#     if hasattr(value, "item"):
#         try:
#             return to_json_safe(value.item())
#         except (ValueError, TypeError):
#             pass

#     # Handle other date/time objects.
#     if hasattr(value, "isoformat"):
#         try:
#             return value.isoformat()
#         except (ValueError, TypeError):
#             pass

#     return str(value)


# # ==========================================
# # SOURCE DOCUMENT HELPERS
# # ==========================================

# def parse_published_date(value):
#     if not value:
#         return None

#     try:
#         parsed = datetime.fromisoformat(
#             str(value).replace("Z", "+00:00")
#         )

#         if parsed.tzinfo is None:
#             parsed = parsed.replace(tzinfo=timezone.utc)

#         return parsed

#     except (ValueError, TypeError):
#         return None


# def extract_source_documents(agent_results):
#     """Extract real article URLs from the agent outputs."""

#     documents = []
#     seen_urls = set()

#     def scan(value, agent_name):

#         if isinstance(value, dict):

#             url = (
#                 value.get("url")
#                 or value.get("source_url")
#                 or value.get("link")
#             )

#             if isinstance(url, str):
#                 url = url.strip()
#                 parsed = urlparse(url)

#                 if (
#                     parsed.scheme in ("http", "https")
#                     and parsed.netloc
#                     and url not in seen_urls
#                 ):
#                     seen_urls.add(url)

#                     documents.append({
#                         "agent_name": agent_name,
#                         "title": (
#                             value.get("title")
#                             or value.get("source")
#                             or "Research source"
#                         ),
#                         "url": url,
#                         "published_at": parse_published_date(
#                             value.get("published_at")
#                             or value.get("publication_date")
#                             or value.get("date")
#                         )
#                     })

#             for child in value.values():
#                 if isinstance(child, (dict, list)):
#                     scan(child, agent_name)

#         elif isinstance(value, list):
#             for child in value:
#                 scan(child, agent_name)

#     for agent_name, agent_data in agent_results.items():
#         scan(agent_data, agent_name)

#     return documents[:50]


# # ==========================================
# # MULTI-AGENT RESEARCH API
# # ==========================================

# @router.post("/research")
# async def perform_research(
#     request: ResearchRequest,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):

#     # --------------------------------------
#     # 1. CREATE RESEARCH TASK
#     # --------------------------------------

#     task = ResearchTask(
#         user_id=current_user.id,
#         company_name=request.company_name,
#         symbol=request.symbol,
#         market=request.market,
#         period=request.period,
#         status="pending"
#     )

#     db.add(task)
#     db.commit()
#     db.refresh(task)

#     try:

#         # ----------------------------------
#         # 2. RUN SUPERVISOR WORKFLOW
#         # ----------------------------------

#         initial_state = {
#             "company_name": request.company_name,
#             "symbol": request.symbol,
#             "market": request.market,
#             "period": request.period
#         }

#         result = await run_research(initial_state)

#         final_result = result.get("final_result")

#         if not final_result:
#             raise RuntimeError(
#                 "Supervisor did not produce a final result."
#             )

#         agent_results = final_result.get("agent_results", {})
#         agent_status = final_result.get("agent_status", {})
#         agent_errors = final_result.get("errors", {})
#         agent_attempts = final_result.get("agent_attempts", {})

#         # ----------------------------------
#         # 3. SAVE FOUR AGENT RESULTS
#         # ----------------------------------

#         agent_names = [
#             "fundamental",
#             "technical",
#             "news",
#             "risk"
#         ]

#         for agent_name in agent_names:

#             saved_result = AgentResult(
#                 research_task_id=task.id,
#                 agent_name=agent_name,
#                 status=agent_status.get(
#                     agent_name, "not_started"
#                 ),
#                 result_json=to_json_safe({
#                     "result": agent_results.get(agent_name),
#                     "error": agent_errors.get(agent_name),
#                     "attempts": agent_attempts.get(agent_name, 0)
#                 })
#             )

#             db.add(saved_result)

#         # ----------------------------------
#         # 4. SAVE SOURCE DOCUMENTS
#         # ----------------------------------

#         source_documents = extract_source_documents(
#             agent_results
#         )

#         for source in source_documents:

#             document = SourceDocument(
#                 research_task_id=task.id,
#                 agent_name=source["agent_name"],
#                 title=source["title"],
#                 url=source["url"],
#                 published_at=source["published_at"]
#             )

#             db.add(document)

#         # ----------------------------------
#         # 5. UPDATE TASK STATUS
#         # ----------------------------------

#         overall_status = final_result.get(
#             "overall_status", "completed"
#         )

#         task.status = overall_status
#         task.completed_at = datetime.now(timezone.utc)

#         # Save agent results and sources first.
#         db.commit()

#         # ----------------------------------
#         # 6. GENERATE AND SAVE REPORT
#         # ----------------------------------

#         all_agents_completed = all(
#             agent_status.get(name) == "completed"
#             for name in agent_names
#         )

#         if all_agents_completed:

#             report_data = generate_research_report(
#                 final_result
#             )

#             markdown_content = generate_markdown_report(
#                 report_data
#             )

#             new_report = ResearchReport(
#                 research_task_id=task.id,
#                 report_json=to_json_safe(report_data),
#                 markdown_content=markdown_content
#             )

#             db.add(new_report)
#             db.flush()

#             # Keep only the latest successful report for
#             # this user's company. Previous research tasks
#             # remain available in research history.
#             old_reports = db.query(ResearchReport).join(
#             ResearchTask,
#             ResearchReport.research_task_id == ResearchTask.id
#             ).filter(
#                 ResearchTask.user_id == current_user.id,
#                 ResearchTask.symbol == request.symbol,
#                 ResearchTask.market == request.market,
#                 ResearchTask.id != task.id
#             ).all()

#             for old_report in old_reports:
#                 db.delete(old_report)

#             db.commit()

#         # ----------------------------------
#         # 7. RETURN EXISTING API RESPONSE
#         # ----------------------------------

#         return {
#             "success": True,
#             "research": final_result
#         }

#     except Exception as e:

#         db.rollback()

#         # Mark this task as failed without touching
#         # the user's previous successful report.
#         failed_task = db.query(ResearchTask).filter(
#             ResearchTask.id == task.id,
#             ResearchTask.user_id == current_user.id
#         ).first()

#         if failed_task:
#             failed_task.status = "failed"
#             failed_task.completed_at = datetime.now(
#                 timezone.utc
#             )

#             db.commit()

#         if isinstance(e, HTTPException):
#             raise e

#         raise HTTPException(
#             status_code=500,
#             detail=f"Multi-agent research failed: {str(e)}"
#         )

import math
from datetime import datetime, timezone
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from database import get_db
from models import (
    ResearchTask,
    AgentResult,
    SourceDocument,
    ResearchReport,
    User,
)
from auth import get_current_user

from supervisor.workflow import run_research

from routers.report_generator import (
    generate_research_report,
    generate_markdown_report,
)


router = APIRouter(prefix="/api", tags=["Multi-Agent Research"])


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
        allowed_periods = ["1mo", "3mo", "6mo", "1y", "2y", "5y"]

        if value not in allowed_periods:
            raise ValueError("Period must be 1mo, 3mo, 6mo, 1y, 2y or 5y")

        return value


# ==========================================
# JSON SERIALIZATION
# ==========================================


def to_json_safe(value):

    if value is None:
        return None

    if hasattr(value, "model_dump"):
        return to_json_safe(value.model_dump())

    if isinstance(value, dict):
        return {str(key): to_json_safe(item) for key, item in value.items()}

    if isinstance(value, (list, tuple)):
        return [to_json_safe(item) for item in value]

    if isinstance(value, datetime):
        return value.isoformat()

    if isinstance(value, float):
        return value if math.isfinite(value) else None

    if isinstance(value, (str, int, bool)):
        return value

    if hasattr(value, "item"):
        try:
            return to_json_safe(value.item())
        except (ValueError, TypeError):
            pass

    if hasattr(value, "isoformat"):
        try:
            return value.isoformat()
        except (ValueError, TypeError):
            pass

    return str(value)


# ==========================================
# SOURCE DOCUMENT HELPERS
# ==========================================


def parse_published_date(value):

    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed

    except (ValueError, TypeError):
        return None


def extract_source_documents(agent_results):

    documents = []
    seen_urls = set()

    def scan(value, agent_name):

        if isinstance(value, dict):
            url = value.get("url") or value.get("source_url") or value.get("link")

            if isinstance(url, str):
                url = url.strip()
                parsed = urlparse(url)

                if (
                    parsed.scheme in ("http", "https")
                    and parsed.netloc
                    and url not in seen_urls
                ):
                    seen_urls.add(url)

                    documents.append(
                        {
                            "agent_name": agent_name,
                            "title": (
                                value.get("title")
                                or value.get("source")
                                or "Research source"
                            ),
                            "url": url,
                            "published_at": parse_published_date(
                                value.get("published_at")
                                or value.get("publication_date")
                                or value.get("date")
                            ),
                        }
                    )

            for child in value.values():
                if isinstance(child, (dict, list)):
                    scan(child, agent_name)

        elif isinstance(value, list):
            for child in value:
                scan(child, agent_name)

    for agent_name, agent_data in agent_results.items():
        scan(agent_data, agent_name)

    return documents[:50]


# ==========================================
# CHECK WHETHER USABLE RESULTS EXIST
# ==========================================


def has_usable_agent_result(agent_results, agent_status):

    for agent_name in ["fundamental", "technical", "news", "risk"]:
        if agent_status.get(agent_name) != "completed":
            continue

        result = agent_results.get(agent_name)

        if isinstance(result, dict) and result:
            return True

    return False


# ==========================================
# MULTI-AGENT RESEARCH API
# ==========================================


@router.post("/research")
async def perform_research(
    request: ResearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    # --------------------------------------
    # 1. CREATE RESEARCH TASK
    # --------------------------------------

    task = ResearchTask(
        user_id=current_user.id,
        company_name=request.company_name,
        symbol=request.symbol,
        market=request.market,
        period=request.period,
        status="pending",
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    try:
        # ----------------------------------
        # 2. RUN SUPERVISOR WORKFLOW
        # ----------------------------------

        initial_state = {
            "company_name": request.company_name,
            "symbol": request.symbol,
            "market": request.market,
            "period": request.period,
        }

        result = await run_research(initial_state)

        final_result = result.get("final_result")

        if not final_result:
            raise RuntimeError("Supervisor did not produce a final result.")

        agent_results = final_result.get("agent_results", {})

        agent_status = final_result.get("agent_status", {})

        agent_errors = final_result.get("errors", {})

        agent_attempts = final_result.get("agent_attempts", {})

        agent_names = ["fundamental", "technical", "news", "risk"]

        # ----------------------------------
        # 3. SAVE AGENT RESULTS
        # ----------------------------------

        for agent_name in agent_names:
            saved_result = AgentResult(
                research_task_id=task.id,
                agent_name=agent_name,
                status=agent_status.get(agent_name, "not_started"),
                result_json=to_json_safe(
                    {
                        "result": agent_results.get(agent_name),
                        "error": agent_errors.get(agent_name),
                        "attempts": agent_attempts.get(agent_name, 0),
                    }
                ),
            )

            db.add(saved_result)

        # ----------------------------------
        # 4. SAVE SOURCE DOCUMENTS
        # ----------------------------------

        source_documents = extract_source_documents(agent_results)

        for source in source_documents:
            document = SourceDocument(
                research_task_id=task.id,
                agent_name=source["agent_name"],
                title=source["title"],
                url=source["url"],
                published_at=source["published_at"],
            )

            db.add(document)

        # ----------------------------------
        # 5. UPDATE TASK STATUS
        # ----------------------------------

        overall_status = final_result.get("overall_status", "completed")

        task.status = overall_status

        task.completed_at = datetime.now(timezone.utc)

        db.commit()

        # ----------------------------------
        # 6. GENERATE REPORT
        # ----------------------------------

        usable_results = has_usable_agent_result(agent_results, agent_status)

        report_saved = False

        if usable_results:
            report_data = generate_research_report(final_result)

            markdown_content = generate_markdown_report(report_data)

            new_report = ResearchReport(
                research_task_id=task.id,
                report_json=to_json_safe(report_data),
                markdown_content=markdown_content,
            )

            db.add(new_report)

            db.commit()

            report_saved = True

        # ----------------------------------
        # 7. RETURN RESPONSE
        # ----------------------------------

        return {
            "success": True,
            "task_id": task.id,
            "report_saved": report_saved,
            "status": overall_status,
            "research": final_result,
        }

    except Exception as e:
        db.rollback()

        failed_task = (
            db.query(ResearchTask)
            .filter(ResearchTask.id == task.id, ResearchTask.user_id == current_user.id)
            .first()
        )

        if failed_task:
            failed_task.status = "failed"

            failed_task.completed_at = datetime.now(timezone.utc)

            db.commit()

        if isinstance(e, HTTPException):
            raise e

        raise HTTPException(
            status_code=500, detail=f"Multi-agent research failed: {str(e)}"
        )
