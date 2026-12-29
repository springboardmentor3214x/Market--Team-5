# from fastapi import APIRouter, Depends, HTTPException, Query
# from fastapi.encoders import jsonable_encoder
# from sqlalchemy.orm import Session
# from sqlalchemy import desc, func

# from database import get_db
# from auth import get_current_user
# from models import ResearchTask, ResearchReport


# router = APIRouter(
#     prefix="/research",
#     tags=["Research History"]
# )


# # ==========================================
# # 1. GET RECENT 5 UNIQUE RESEARCHED COMPANIES
# # ==========================================

# @router.get("/recent")
# def get_recent_research(
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):

#     tasks = (
#         db.query(ResearchTask)
#         .filter(ResearchTask.user_id == current_user.id)
#         .order_by(desc(ResearchTask.created_at))
#         .all()
#     )

#     unique_companies = {}

#     for task in tasks:

#         symbol = task.symbol.upper()

#         if symbol not in unique_companies:

#             unique_companies[symbol] = {
#                 "task_id": task.id,
#                 "company_name": task.company_name,
#                 "stock_symbol": task.symbol,
#                 "market": task.market,
#                 "research_date": task.created_at,
#                 "status": task.status
#             }

#         if len(unique_companies) >= 5:
#             break

#     return {
#         "total": len(unique_companies),
#         "recent_research": list(unique_companies.values())
#     }


# # ==========================================
# # 2. GET COMPLETE RESEARCH HISTORY
# # ==========================================

# @router.get("/history")
# def get_research_history(
#     skip: int = Query(0, ge=0),
#     limit: int = Query(20, ge=1, le=100),
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):

#     query = (
#         db.query(ResearchTask)
#         .filter(ResearchTask.user_id == current_user.id)
#         .order_by(desc(ResearchTask.created_at))
#     )

#     total = query.count()

#     tasks = (
#         query
#         .offset(skip)
#         .limit(limit)
#         .all()
#     )

#     history = []

#     for task in tasks:

#         history.append({
#             "task_id": task.id,
#             "company_name": task.company_name,
#             "stock_symbol": task.symbol,
#             "market": task.market,
#             "research_date": task.created_at,
#             "status": task.status
#         })

#     return {
#         "total": total,
#         "skip": skip,
#         "limit": limit,
#         "history": history
#     }


# # ==========================================
# # 3. GET RESEARCH DETAILS BY TASK ID
# # ==========================================

# @router.get("/history/{task_id}")
# def get_research_details(
#     task_id: int,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):

#     task = (
#         db.query(ResearchTask)
#         .filter(
#             ResearchTask.id == task_id,
#             ResearchTask.user_id == current_user.id
#         )
#         .first()
#     )

#     if not task:
#         raise HTTPException(
#             status_code=404,
#             detail="Research history not found"
#         )

#     return {
#         "task_id": task.id,
#         "company_name": task.company_name,
#         "stock_symbol": task.symbol,
#         "market": task.market,
#         "research_date": task.created_at,
#         "status": task.status
#     }


# # ==========================================
# # 4. GET LATEST SUCCESSFUL COMPANY REPORT
# # ==========================================

# @router.get("/reports/{stock_symbol}")
# def get_latest_report(
#     stock_symbol: str,
#     db: Session = Depends(get_db),
#     current_user=Depends(get_current_user)
# ):

#     task = (
#         db.query(ResearchTask)
#         .filter(
#             ResearchTask.user_id == current_user.id,
#             func.upper(ResearchTask.symbol) == stock_symbol.upper(),
#             ResearchTask.status == "completed"
#         )
#         .order_by(desc(ResearchTask.created_at))
#         .first()
#     )

#     if not task:
#         raise HTTPException(
#             status_code=404,
#             detail="Successful research report not found"
#         )

#     report = (
#         db.query(ResearchReport)
#         .filter(
#            ResearchReport.research_task_id == task.id
#         )
#         .first()
#     )

#     if not report:
#         raise HTTPException(
#             status_code=404,
#             detail="Research report not found"
#         )

#     return {
#         "task_id": task.id,
#         "company_name": task.company_name,
#         "stock_symbol": task.symbol,
#         "market": task.market,
#         "research_date": task.created_at,
#         "status": task.status,
#       "report": {
#     "report_json": report.report_json,
#     "markdown_content": report.markdown_content,
#     "pdf_file_path": report.pdf_file_path,
#     "generated_at": report.generated_at
# }
#     }

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from database import get_db
from auth import get_current_user
from models import ResearchTask, ResearchReport


router = APIRouter(prefix="/research", tags=["Research History"])


# ==========================================
# 1. GET RECENT 10 UNIQUE RESEARCHED COMPANIES
# ==========================================


@router.get("/recent")
def get_recent_research(
    db: Session = Depends(get_db), current_user=Depends(get_current_user)
):

    tasks = (
        db.query(ResearchTask)
        .filter(ResearchTask.user_id == current_user.id)
        .order_by(desc(ResearchTask.created_at))
        .all()
    )

    unique_companies = {}

    for task in tasks:
        symbol = task.symbol.upper()

        if symbol not in unique_companies:
            unique_companies[symbol] = {
                "task_id": task.id,
                "company_name": task.company_name,
                "stock_symbol": task.symbol,
                "market": task.market,
                "research_date": task.created_at,
                "status": task.status,
            }

        if len(unique_companies) >= 10:
            break

    return {
        "total": len(unique_companies),
        "recent_research": list(unique_companies.values()),
    }


# ==========================================
# 2. GET COMPLETE RESEARCH HISTORY
# ==========================================


@router.get("/history")
def get_research_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):

    query = (
        db.query(ResearchTask)
        .filter(ResearchTask.user_id == current_user.id)
        .order_by(desc(ResearchTask.created_at))
    )

    total = query.count()

    tasks = query.offset(skip).limit(limit).all()

    history = []

    for task in tasks:
        history.append(
            {
                "task_id": task.id,
                "company_name": task.company_name,
                "stock_symbol": task.symbol,
                "market": task.market,
                "research_date": task.created_at,
                "status": task.status,
            }
        )

    return {"total": total, "skip": skip, "limit": limit, "history": history}


# ==========================================
# 3. GET RESEARCH DETAILS BY TASK ID
# ==========================================


@router.get("/history/{task_id}")
def get_research_details(
    task_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)
):

    task = (
        db.query(ResearchTask)
        .filter(ResearchTask.id == task_id, ResearchTask.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Research history not found")

    return {
        "task_id": task.id,
        "company_name": task.company_name,
        "stock_symbol": task.symbol,
        "market": task.market,
        "research_date": task.created_at,
        "status": task.status,
    }


# ==========================================
# 4. GET LATEST SUCCESSFUL COMPANY REPORT
# ==========================================


@router.get("/reports/{stock_symbol}")
def get_latest_report(
    stock_symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):

    task = (
        db.query(ResearchTask)
        .filter(
            ResearchTask.user_id == current_user.id,
            func.upper(ResearchTask.symbol) == stock_symbol.upper(),
            ResearchTask.status == "completed",
        )
        .order_by(desc(ResearchTask.created_at))
        .first()
    )

    if not task:
        raise HTTPException(
            status_code=404, detail="Successful research report not found"
        )

    report = (
        db.query(ResearchReport)
        .filter(ResearchReport.research_task_id == task.id)
        .first()
    )

    if not report:
        raise HTTPException(status_code=404, detail="Research report not found")

    return {
        "task_id": task.id,
        "company_name": task.company_name,
        "stock_symbol": task.symbol,
        "market": task.market,
        "research_date": task.created_at,
        "status": task.status,
        "report": {
            "report_json": report.report_json,
            "markdown_content": report.markdown_content,
            "pdf_file_path": report.pdf_file_path,
            "generated_at": report.generated_at,
        },
    }
