
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, field_validator

from database import get_db
from models import SavedStock, User
from auth import get_current_user



router = APIRouter(
    prefix="/api/watchlist",
    tags=["Watchlist"]
)


# Request model for adding a stock
class WatchlistRequest(BaseModel):
    company_name: str = Field(min_length=1, max_length=150)
    symbol: str = Field(min_length=1, max_length=20)
    market: str = Field(min_length=1, max_length=50)

    @field_validator("company_name", "symbol", "market")
    @classmethod
    def validate_fields(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be empty")
        return value

    @field_validator("symbol")
    @classmethod
    def uppercase_symbol(cls, value: str) -> str:
        return value.upper()


# Add stock to watchlist
@router.post("/", status_code=status.HTTP_201_CREATED)
def add_to_watchlist(
    request: WatchlistRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_stock = db.query(SavedStock).filter(
        SavedStock.user_id == current_user.id,
        SavedStock.symbol == request.symbol,
        SavedStock.market == request.market
    ).first()

    if existing_stock:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Stock is already in your watchlist"
        )

    saved_stock = SavedStock(
        user_id=current_user.id,
        company_name=request.company_name,
        symbol=request.symbol,
        market=request.market
    )

    db.add(saved_stock)
    db.commit()
    db.refresh(saved_stock)

    return {
        "message": "Stock added to watchlist successfully",
        "stock": {
            "id": saved_stock.id,
            "company_name": saved_stock.company_name,
            "symbol": saved_stock.symbol,
            "market": saved_stock.market
        }
    }


# Get logged-in user's watchlist
@router.get("/")
def get_watchlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stocks = db.query(SavedStock).filter(
        SavedStock.user_id == current_user.id
    ).order_by(SavedStock.created_at.desc()).all()

    return {
        "total_stocks": len(stocks),
        "watchlist": [
            {
                "id": stock.id,
                "company_name": stock.company_name,
                "symbol": stock.symbol,
                "market": stock.market,
                "created_at": stock.created_at
            }
            for stock in stocks
        ]
    }


# Remove stock from watchlist
@router.delete("/{stock_id}")
def remove_from_watchlist(
    stock_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stock = db.query(SavedStock).filter(
        SavedStock.id == stock_id,
        SavedStock.user_id == current_user.id
    ).first()

    if stock is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock not found in your watchlist"
        )

    db.delete(stock)
    db.commit()

    return {
        "message": "Stock removed from watchlist successfully"
    }
