from fastapi import APIRouter, HTTPException, Query
import logging
import re

from agents.news_agent.marketaux_service import fetch_stock_news
from agents.news_agent.gemini_service import analyze_news

router = APIRouter(prefix="/api/news", tags=["News Agent"])

logger = logging.getLogger(__name__)

MARKET_COUNTRIES = {"india": "in", "us": "us"}


@router.get("/{symbol}")
async def get_stock_news(symbol: str, market: str = Query(...)):
    symbol = symbol.strip().upper()
    market = market.strip().lower()

    if not re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{0,19}", symbol):
        raise HTTPException(status_code=400, detail="Invalid stock symbol.")

    if market not in MARKET_COUNTRIES:
        raise HTTPException(status_code=400, detail="Market must be india or us.")

    country = MARKET_COUNTRIES[market]

    try:
        articles = await fetch_stock_news(symbol=symbol, country=country, limit=10)

    except Exception as exc:
        logger.exception("News fetching failed for %s", symbol)

        raise HTTPException(status_code=502, detail=f"Unable to fetch news: {str(exc)}")

    if not articles:
        return {
            "success": True,
            "symbol": symbol,
            "market": market,
            "article_count": 0,
            "articles": [],
            "ai_analysis": None,
            "status": "not_available",
            "message": "No recent news articles were found.",
        }

    ai_analysis = None
    analysis_status = "unavailable"

    try:
        ai_analysis = await analyze_news(symbol=symbol, articles=articles)

        analysis_status = "available"

    except Exception:
        logger.exception("Gemini news analysis failed for %s", symbol)

    return {
        "success": True,
        "symbol": symbol,
        "market": market,
        "article_count": len(articles),
        "articles": articles,
        "ai_analysis": ai_analysis,
        "status": analysis_status,
    }
