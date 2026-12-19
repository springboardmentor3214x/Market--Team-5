# import os
# import json
# import logging
# import asyncio

# from dotenv import load_dotenv
# from google import genai
# from google.genai import types

# load_dotenv()

# logger = logging.getLogger(__name__)

# GEMINI_API_KEY = (
#     os.getenv("GEMINI_API_KEY")
#     or os.getenv("GOOGLE_API_KEY")
# )

# GEMINI_MODEL = os.getenv(
#     "GEMINI_MODEL",
#     "gemini-2.5-flash"
# )

# _client = None


# def get_gemini_client():

#     global _client

#     if not GEMINI_API_KEY:
#         raise RuntimeError(
#             "GEMINI_API_KEY is missing from the .env file."
#         )

#     if _client is None:
#         _client = genai.Client(
#             api_key=GEMINI_API_KEY
#         )

#     return _client


# def prepare_evidence(symbol: str, articles: list):

#     evidence = []

#     for index, article in enumerate(articles, start=1):

#         entities = article.get("entities") or []

#         entity_information = []

#         for entity in entities:
#             entity_information.append({
#                 "name": entity.get("name"),
#                 "symbol": entity.get("symbol"),
#                 "sentiment_score": entity.get("sentiment_score")
#             })

#         evidence.append({
#             "article_number": index,
#             "title": article.get("title"),
#             "description": article.get("description"),
#             "snippet": article.get("snippet"),
#             "source": article.get("source"),
#             "published_at": article.get("published_at"),
#             "url": article.get("url"),
#             "entities": entity_information
#         })

#     return {
#         "symbol": symbol,
#         "articles": evidence
#     }


# def parse_analysis(response_text: str):

#     try:
#         result = json.loads(response_text)

#     except json.JSONDecodeError as exc:
#         raise ValueError(
#             "Gemini returned invalid JSON."
#         ) from exc

#     required_fields = [
#         "overall_sentiment",
#         "summary",
#         "key_events",
#         "possible_impact",
#         "uncertainties",
#         "article_assessments"
#     ]

#     for field in required_fields:
#         if field not in result:
#             raise ValueError(
#                 f"Gemini response is missing '{field}'."
#             )

#     valid_sentiments = {
#         "positive",
#         "negative",
#         "neutral",
#         "mixed",
#         "insufficient_data"
#     }

#     if result["overall_sentiment"] not in valid_sentiments:
#         raise ValueError(
#             "Gemini returned an invalid sentiment."
#         )

#     if not isinstance(result["summary"], str):
#         raise ValueError("Invalid summary format.")

#     if not isinstance(result["possible_impact"], str):
#         raise ValueError("Invalid possible impact format.")

#     if not isinstance(result["key_events"], list):
#         raise ValueError("Invalid key_events format.")

#     if not isinstance(result["uncertainties"], list):
#         raise ValueError("Invalid uncertainties format.")

#     if not isinstance(result["article_assessments"], list):
#         raise ValueError("Invalid article_assessments format.")

#     return result


# async def generate_content(prompt: str):

#     client = get_gemini_client()

#     response = await client.aio.models.generate_content(
#         model=GEMINI_MODEL,
#         contents=prompt,
#         config=types.GenerateContentConfig(
#             response_mime_type="application/json",
#             temperature=0.2,
#             max_output_tokens=3000
#         )
#     )

#     if not response.text:
#         raise RuntimeError(
#             "Gemini returned an empty response."
#         )

#     return response.text


# async def analyze_news(symbol: str, articles: list):

#     if not articles:
#         return {
#             "overall_sentiment": "insufficient_data",
#             "summary": "No news articles are available for analysis.",
#             "key_events": [],
#             "possible_impact": "Insufficient information.",
#             "uncertainties": [
#                 "No recent news articles were found."
#             ],
#             "article_assessments": []
#         }

#     evidence = prepare_evidence(
#         symbol=symbol,
#         articles=articles
#     )

#     prompt = f"""
# You are a financial news and sentiment analysis assistant.

# Analyze the following stock-related news articles.

# Stock symbol: {symbol}

# News evidence:
# {json.dumps(evidence, indent=2)}

# Instructions:

# 1. Identify the overall news sentiment.
# 2. Summarize the important developments.
# 3. Identify key events affecting the company.
# 4. Explain the possible impact on the stock.
# 5. Identify uncertainty, conflicting information,
#    missing information, and limitations.
# 6. Assess each article separately.
# 7. Use only the supplied news evidence.
# 8. Do not invent facts or predict guaranteed stock movements.
# 9. Clearly distinguish reported facts from possible interpretations.

# Return valid JSON using exactly this structure:

# {{
#     "overall_sentiment": "positive | negative | neutral | mixed | insufficient_data",
#     "summary": "Overall news summary",
#     "key_events": [
#         "Important event"
#     ],
#     "possible_impact": "Possible impact on the company or stock",
#     "uncertainties": [
#         "Uncertainty or limitation"
#     ],
#     "article_assessments": [
#         {{
#             "title": "Article title",
#             "assessment": "Article assessment"
#         }}
#     ]
# }}
# """

#     last_error = None

#     for attempt in range(3):

#         try:
#             response_text = await generate_content(prompt)

#             return parse_analysis(response_text)

#         except Exception as exc:

#             last_error = exc

#             logger.warning(
#                 "Gemini analysis attempt %s failed: %s",
#                 attempt + 1,
#                 exc
#             )

#             if attempt < 2:
#                 await asyncio.sleep(2 ** attempt)

#     raise RuntimeError(
#         f"Gemini news analysis failed: {last_error}"
#     )

import os
import json
import logging

from dotenv import load_dotenv
from groq import AsyncGroq

load_dotenv()

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

_client = None


def get_groq_client():

    global _client

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing from the .env file."
        )

    if _client is None:
        _client = AsyncGroq(
            api_key=GROQ_API_KEY
        )

    return _client


def prepare_evidence(symbol: str, articles: list):

    evidence = []

    for index, article in enumerate(articles, start=1):

        entities = article.get("entities") or []

        entity_information = []

        for entity in entities:
            entity_information.append({
                "name": entity.get("name"),
                "symbol": entity.get("symbol"),
                "sentiment_score": entity.get("sentiment_score")
            })

        evidence.append({
            "article_number": index,
            "title": article.get("title"),
            "description": article.get("description"),
            "snippet": article.get("snippet"),
            "source": article.get("source"),
            "published_at": article.get("published_at"),
            "url": article.get("url"),
            "entities": entity_information
        })

    return {
        "symbol": symbol,
        "articles": evidence
    }


def parse_analysis(response_text: str):

    try:
        result = json.loads(response_text)

    except json.JSONDecodeError as exc:
        raise ValueError(
            "Groq returned invalid JSON."
        ) from exc

    required_fields = [
        "overall_sentiment",
        "summary",
        "key_events",
        "possible_impact",
        "uncertainties",
        "article_assessments"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"Groq response is missing '{field}'."
            )

    valid_sentiments = {
        "positive",
        "negative",
        "neutral",
        "mixed",
        "insufficient_data"
    }

    if result["overall_sentiment"] not in valid_sentiments:
        raise ValueError("Groq returned an invalid sentiment.")

    if not isinstance(result["summary"], str):
        raise ValueError("Invalid summary format.")

    if not isinstance(result["possible_impact"], str):
        raise ValueError("Invalid possible impact format.")

    if not isinstance(result["key_events"], list):
        raise ValueError("Invalid key_events format.")

    if not isinstance(result["uncertainties"], list):
        raise ValueError("Invalid uncertainties format.")

    if not isinstance(result["article_assessments"], list):
        raise ValueError("Invalid article_assessments format.")

    return result


async def analyze_news(symbol: str, articles: list):

    if not articles:
        return {
            "overall_sentiment": "insufficient_data",
            "summary": "No news articles are available for analysis.",
            "key_events": [],
            "possible_impact": "Insufficient information.",
            "uncertainties": [
                "No recent news articles were found."
            ],
            "article_assessments": []
        }

    evidence = prepare_evidence(
        symbol=symbol,
        articles=articles
    )

    prompt = f"""
You are a financial news and sentiment analysis assistant.

Analyze the following stock-related news articles.

Stock symbol: {symbol}

News evidence:
{json.dumps(evidence, indent=2)}

Instructions:
1. Identify overall news sentiment.
2. Summarize important developments.
3. Identify key events affecting the company.
4. Explain possible impact on the stock.
5. Identify conflicting information, missing information,
   uncertainties and limitations.
6. Assess each article separately.
7. Use only the supplied evidence.
8. Never invent facts or guarantee stock movements.
9. Distinguish reported facts from interpretations.

Return valid JSON with exactly these fields:

{{
    "overall_sentiment": "positive | negative | neutral | mixed | insufficient_data",
    "summary": "Overall news summary",
    "key_events": ["Important event"],
    "possible_impact": "Possible impact",
    "uncertainties": ["Uncertainty or limitation"],
    "article_assessments": [
        {{
            "title": "Article title",
            "assessment": "Article assessment"
        }}
    ]
}}
"""

    client = get_groq_client()

    response = await client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You analyze financial news using only supplied evidence. "
                    "Return valid JSON without markdown."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=3000,
        response_format={"type": "json_object"}
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise RuntimeError("Groq returned an empty response.")

    return parse_analysis(response_text)
