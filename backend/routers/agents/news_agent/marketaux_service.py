import os
import logging
import httpx

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

MARKETAUX_URL = "https://api.marketaux.com/v1/news/all"


async def fetch_stock_news(symbol: str, country: str, limit: int = 10):
    """
    Fetch stock-related news articles from Marketaux.
    """

    api_token = os.getenv("MARKETAUX_API_TOKEN")

    if not api_token:
        raise RuntimeError(
            "MARKETAUX_API_TOKEN is missing from the .env file."
        )

    params = {
        "api_token": api_token,
        "symbols": symbol,
        "filter_entities": "true",
        "must_have_entities": "true",
        "language": "en",
        "limit": min(max(limit, 1), 50),
        "countries": country
    }

    timeout = httpx.Timeout(30.0)

    async with httpx.AsyncClient(timeout=timeout) as client:

        response = await client.get(
            MARKETAUX_URL,
            params=params
        )

        if response.status_code == 429:
            raise RuntimeError(
                "Marketaux API rate limit reached."
            )

        if response.status_code != 200:
            logger.error(
                "Marketaux error: %s",
                response.text
            )

            raise RuntimeError(
                f"Marketaux API returned status {response.status_code}."
            )

        result = response.json()

        articles = result.get("data", [])

        # Retry without country restriction if no articles are found
        if not articles:

            fallback_params = params.copy()
            fallback_params.pop("countries", None)

            response = await client.get(
                MARKETAUX_URL,
                params=fallback_params
            )

            if response.status_code != 200:
                raise RuntimeError(
                    f"Marketaux fallback request failed: "
                    f"{response.status_code}"
                )

            result = response.json()
            articles = result.get("data", [])

        formatted_articles = []

        for article in articles:

            entities = article.get("entities") or []

            formatted_articles.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "snippet": article.get("snippet"),
                "source": article.get("source"),
                "published_at": article.get("published_at"),
                "url": article.get("url"),
                "entities": entities
            })

        return formatted_articles