from routers.risk import router as risk_router
from routers.technical import router as technical_router
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field, field_validator
from routers.fundamental import router as fundamental_router
import json
from pathlib import Path
from dotenv import load_dotenv
import os
from fastapi.security import OAuth2PasswordRequestForm

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)
from auth import create_access_token

print("Alpha Vantage key loaded:", bool(os.getenv("ALPHA_VANTAGE_API_KEY")))
from stock_data import get_historical_stock_data
from company_financials import get_company_financial_information
from routers.watchlist import router as watchlist_router
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from routers import research_history
from database import get_db, Base, engine

from models import (
    User,
    ResearchTask,
    AgentResult,
    SourceDocument,
    ResearchReport,
    SavedStock,
)

# Import Company Search Router
from routers.company import router as company_router

from dotenv import load_dotenv
from routers.news import router as news_router
from routers.research import router as research_router
from routers.report_generator import router as report_router

load_dotenv()
# PASSWORD HASHING

password_hash = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    hashed_password = password_hash.hash(plain_password)
    return hashed_password


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


# FASTAPI APPLICATION

app = FastAPI(
    title="AI-Powered Stock Research System",
    description="Backend API for AI-powered multi-agent stock market analysis and research",
    version="1.0.0",
)
# CREATE DATABASE TABLES
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")

# CORS CONFIGURATION

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# COMPANY SEARCH ROUTER

app.include_router(company_router)
app.include_router(risk_router)
app.include_router(technical_router)
app.include_router(news_router)
app.include_router(fundamental_router)
app.include_router(research_router)
app.include_router(report_router)
app.include_router(watchlist_router)
app.include_router(research_history.router, prefix="/api")
# HOME API


@app.get("/")
def home():
    return {"message": "Welcome to AI-Powered Stock Research System!"}


# HISTORICAL STOCK DATA API


@app.get("/historical/{ticker}")
def historical_stock_data(ticker: str, period: str = "1mo"):
    allowed_periods = ["1mo", "3mo", "6mo", "1y", "2y", "5y"]

    if period not in allowed_periods:
        raise HTTPException(
            status_code=400,
            detail="Invalid period. Choose 1mo, 3mo, 6mo, 1y, 2y or 5y.",
        )

    if not ticker.strip():
        raise HTTPException(status_code=400, detail="Ticker cannot be empty.")

    try:
        result = get_historical_stock_data(ticker.strip(), period)

        if result is None:
            raise HTTPException(
                status_code=404, detail="No valid historical stock data found."
            )

        records = json.loads(result["data"].to_json(orient="records"))

        return {
            "ticker": ticker.upper(),
            "period": period,
            "interval": "1d",
            "total_records": result["total_records"],
            "removed_records": result["removed_records"],
            "retrieved_at": result["retrieved_at"],
            "indicators": result["indicators"],
            "data": records,
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Unable to retrieve stock data: {str(e)}"
        )


# COMPANY FINANCIAL INFORMATION API


@app.get("/financials/{ticker}")
def company_financials(ticker: str):

    if not ticker.strip():
        raise HTTPException(status_code=400, detail="Ticker cannot be empty.")

    try:
        result = get_company_financial_information(ticker.strip())

        if not result.get("success"):
            raise HTTPException(
                status_code=404,
                detail=result.get(
                    "message", "Unable to retrieve company financial information."
                ),
            )

        return result

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve financial information: {str(e)}",
        )


# REGISTRATION REQUEST MODEL


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    confirmPassword: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        if not value.strip():
            raise ValueError("Username cannot be empty")
        return value.strip()

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain an uppercase letter")

        if not any(char.isdigit() for char in value):
            raise ValueError("Password must contain a number")

        return value


# LOGIN REQUEST MODEL


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


# REGISTRATION API


@app.post("/register", status_code=201)
def register_user(user: RegisterRequest, db: Session = Depends(get_db)):

    if user.password != user.confirmPassword:
        raise HTTPException(
            status_code=400, detail="Password and Confirm Password do not match"
        )

    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered")

    hashed_password = hash_password(user.password)

    new_user = User(
        username=user.username, email=user.email, hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "Registration successful!",
        "username": user.username,
        "email": user.email,
    }


# LOGIN API


@app.post("/login")
def login_user(user: LoginRequest, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    if not existing_user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    is_password_correct = verify_password(user.password, existing_user.hashed_password)

    if not is_password_correct:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    access_token = create_access_token(data={"sub": str(existing_user.id)})

    return {
        "message": "Login successful!",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": existing_user.id,
        "username": existing_user.username,
        "email": existing_user.email,
    }


# OAUTH2 TOKEN API FOR SWAGGER AUTHENTICATION


@app.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    # Swagger sends the email through the username field
    existing_user = db.query(User).filter(User.email == form_data.username).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    is_password_correct = verify_password(
        form_data.password, existing_user.hashed_password
    )

    if not is_password_correct:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(existing_user.id)})

    return {"access_token": access_token, "token_type": "bearer"}
