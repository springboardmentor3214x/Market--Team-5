# import os
# import requests
# from datetime import datetime, timezone


# ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")

# ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"


# def clean_value(value):


#     if value is None or value == "" or value == "None" or value == "-":
#         return None

#     try:
#         number = float(value)

#         if number.is_integer():
#             return int(number)

#         return number

#     except (ValueError, TypeError):
#         return value


# def fetch_alpha_vantage_data(function, ticker):
#     """
#     Fetch information from Alpha Vantage API.
#     """

#     if not ALPHA_VANTAGE_API_KEY:
#         raise ValueError("Alpha Vantage API key is not configured")

#     params = {
#         "function": function,
#         "symbol": ticker,
#         "apikey": ALPHA_VANTAGE_API_KEY
#     }

#     response = requests.get(
#         ALPHA_VANTAGE_URL,
#         params=params,
#         timeout=30
#     )

#     response.raise_for_status()

#     result = response.json()

#     if "Error Message" in result:
#         raise ValueError(result["Error Message"])

#     if "Note" in result:
#         raise ValueError("Alpha Vantage API rate limit reached: " + result["Note"])

#     if "Information" in result:
#         raise ValueError(result["Information"])

#     return result


# def get_company_profile(ticker: str):
#     """
#     Retrieve company profile information using Alpha Vantage.
#     """

#     try:
#         result = fetch_alpha_vantage_data(
#             "OVERVIEW",
#             ticker
#         )

#         if not result or not result.get("Name"):
#             return {
#                 "success": False,
#                 "message": "Company profile information is unavailable.",
#                 "data": None
#             }

#         profile = {
#             "symbol": result.get("Symbol"),
#             "company_name": result.get("Name"),
#             "short_name": result.get("Name"),
#             "sector": result.get("Sector"),
#             "industry": result.get("Industry"),
#             "country": result.get("Country"),
#             "website": None,
#             "business_summary": result.get("Description"),
#             "exchange": result.get("Exchange"),
#             "currency": result.get("Currency"),
#             "employees": clean_value(result.get("FullTimeEmployees")),
#             "market_cap": clean_value(result.get("MarketCapitalization")),
#             "current_price": None,
#             "52_week_high": clean_value(result.get("52WeekHigh")),
#             "52_week_low": clean_value(result.get("52WeekLow")),
#             "dividend_yield": clean_value(result.get("DividendYield")),
#             "pe_ratio": clean_value(result.get("PERatio")),
#             "eps": clean_value(result.get("EPS")),

#             # Additional financial ratios
#             "book_value": clean_value(result.get("BookValue")),
#             "profit_margin": clean_value(result.get("ProfitMargin")),
#             "operating_margin": clean_value(result.get("OperatingMarginTTM")),
#             "return_on_assets": clean_value(result.get("ReturnOnAssetsTTM")),
#             "return_on_equity": clean_value(result.get("ReturnOnEquityTTM")),
#             "revenue_ttm": clean_value(result.get("RevenueTTM")),
#             "ebitda": clean_value(result.get("EBITDA")),
#             "analyst_target_price": clean_value(result.get("AnalystTargetPrice"))
#         }

#         return {
#             "success": True,
#             "message": "Company profile retrieved successfully.",
#             "data": profile
#         }

#     except Exception as e:
#         return {
#             "success": False,
#             "message": f"Unable to retrieve company profile: {str(e)}",
#             "data": None
#         }


# def get_financial_statement(ticker: str, statement_type: str):
#     """
#     Retrieve income statement, balance sheet or cash flow
#     using Alpha Vantage.
#     """

#     functions = {
#         "income_statement": "INCOME_STATEMENT",
#         "balance_sheet": "BALANCE_SHEET",
#         "cash_flow": "CASH_FLOW"
#     }

#     if statement_type not in functions:
#         return {
#             "success": False,
#             "message": "Invalid financial statement type.",
#             "data": None
#         }

#     try:
#         result = fetch_alpha_vantage_data(
#             functions[statement_type],
#             ticker
#         )
#         print(f"\nDEBUG - {functions[statement_type]} response for {ticker}:")
#         print(result)

#         annual_reports = result.get("annualReports", [])
#         quarterly_reports = result.get("quarterlyReports", [])

#         if not annual_reports and not quarterly_reports:
#             return {
#                 "success": False,
#                 "message": f"{statement_type.replace('_', ' ').title()} is unavailable.",
#                 "data": None
#             }

#         records = {}

#         # Process annual reports
#         for report in annual_reports:

#             period = report.get("fiscalDateEnding")

#             if not period:
#                 continue

#             period_name = f"{period} (Annual)"

#             for metric, value in report.items():

#                 if metric in ["fiscalDateEnding", "reportedCurrency"]:
#                     continue

#                 if metric not in records:
#                     records[metric] = {}

#                 records[metric][period_name] = clean_value(value)

#         # Process quarterly reports
#         for report in quarterly_reports:

#             period = report.get("fiscalDateEnding")

#             if not period:
#                 continue

#             period_name = f"{period} (Quarterly)"

#             for metric, value in report.items():

#                 if metric in ["fiscalDateEnding", "reportedCurrency"]:
#                     continue

#                 if metric not in records:
#                     records[metric] = {}

#                 records[metric][period_name] = clean_value(value)

#         statement_data = []

#         for metric, values in records.items():
#             statement_data.append({
#                 "metric": metric,
#                 "values": values
#             })

#         return {
#             "success": True,
#             "message": f"{statement_type.replace('_', ' ').title()} retrieved successfully.",
#             "total_metrics": len(statement_data),
#             "data": statement_data
#         }

#     except Exception as e:
#         return {
#             "success": False,
#             "message": f"Unable to retrieve {statement_type}: {str(e)}",
#             "data": None
#         }


# def get_company_financial_information(ticker: str):
#     """
#     Retrieve company profile and financial statements.
#     """

#     try:

#         profile = get_company_profile(ticker)

#         income_statement = get_financial_statement(
#             ticker,
#             "income_statement"
#         )

#         balance_sheet = get_financial_statement(
#             ticker,
#             "balance_sheet"
#         )

#         cash_flow = get_financial_statement(
#             ticker,
#             "cash_flow"
#         )

#         return {
#             "success": True,
#             "ticker": ticker.upper(),
#             "retrieved_at": datetime.now(timezone.utc).isoformat(),

#             "company_profile": profile,

#             "financial_statements": {
#                 "income_statement": income_statement,
#                 "balance_sheet": balance_sheet,
#                 "cash_flow_statement": cash_flow
#             }
#         }

#     except Exception as e:
#         return {
#             "success": False,
#             "ticker": ticker.upper(),
#             "message": (
#                 "Unable to retrieve company financial information: "
#                 + str(e)
#             ),
#             "data": None
#         }

import os
import math
import requests
import yfinance as yf

from datetime import datetime, timezone

ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"


# --------------------------------------------------
# TICKER DETECTION
# --------------------------------------------------


def is_indian_ticker(ticker: str) -> bool:
    ticker = ticker.upper().strip()

    return (
        ticker.endswith(".BSE")
        or ticker.endswith(".NS")
        or ticker.endswith(".BO")
        or ticker.startswith("NSE:")
        or ticker.startswith("BSE:")
    )


def get_yahoo_ticker(ticker: str) -> str:
    ticker = ticker.upper().strip()

    if ticker.startswith("NSE:"):
        return ticker.replace("NSE:", "") + ".NS"

    if ticker.startswith("BSE:"):
        return ticker.replace("BSE:", "") + ".BO"

    if ticker.endswith(".BSE"):
        return ticker.replace(".BSE", ".BO")

    return ticker


# --------------------------------------------------
# COMMON VALUE CLEANING
# --------------------------------------------------


def clean_value(value):

    if value is None or value == "" or value == "None" or value == "-":
        return None

    try:
        number = float(value)

        if math.isnan(number) or math.isinf(number):
            return None

        if number.is_integer():
            return int(number)

        return number

    except (ValueError, TypeError):
        return value


# --------------------------------------------------
# ALPHA VANTAGE
# --------------------------------------------------


def fetch_alpha_vantage_data(function, ticker):

    if not ALPHA_VANTAGE_API_KEY:
        raise ValueError("Alpha Vantage API key is not configured")

    params = {"function": function, "symbol": ticker, "apikey": ALPHA_VANTAGE_API_KEY}

    response = requests.get(ALPHA_VANTAGE_URL, params=params, timeout=30)

    response.raise_for_status()

    result = response.json()

    if "Error Message" in result:
        raise ValueError(result["Error Message"])

    if "Note" in result:
        raise ValueError("Alpha Vantage API rate limit reached")

    if "Information" in result:
        raise ValueError(result["Information"])

    return result


# --------------------------------------------------
# YAHOO FINANCE PROFILE
# --------------------------------------------------


def get_yahoo_company_profile(ticker: str):

    try:
        yahoo_ticker = get_yahoo_ticker(ticker)

        stock = yf.Ticker(yahoo_ticker)
        result = stock.info

        if not result:
            raise ValueError("Yahoo Finance returned no company profile.")

        profile = {
            "symbol": result.get("symbol", yahoo_ticker),
            "company_name": result.get("longName"),
            "short_name": result.get("shortName"),
            "sector": result.get("sector"),
            "industry": result.get("industry"),
            "country": result.get("country"),
            "website": result.get("website"),
            "business_summary": result.get("longBusinessSummary"),
            "exchange": result.get("exchange"),
            "currency": result.get("currency"),
            "employees": clean_value(result.get("fullTimeEmployees")),
            "market_cap": clean_value(result.get("marketCap")),
            "current_price": clean_value(result.get("currentPrice")),
            "52_week_high": clean_value(result.get("fiftyTwoWeekHigh")),
            "52_week_low": clean_value(result.get("fiftyTwoWeekLow")),
            "dividend_yield": clean_value(result.get("dividendYield")),
            "pe_ratio": clean_value(result.get("trailingPE")),
            "eps": clean_value(result.get("trailingEps")),
            "book_value": clean_value(result.get("bookValue")),
            "profit_margin": clean_value(result.get("profitMargins")),
            "operating_margin": clean_value(result.get("operatingMargins")),
            "return_on_assets": clean_value(result.get("returnOnAssets")),
            "return_on_equity": clean_value(result.get("returnOnEquity")),
            "revenue_ttm": clean_value(result.get("totalRevenue")),
            "ebitda": clean_value(result.get("ebitda")),
            "analyst_target_price": clean_value(result.get("targetMeanPrice")),
        }

        return {
            "success": True,
            "message": "Company profile retrieved successfully from Yahoo Finance.",
            "data": profile,
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"Unable to retrieve company profile: {str(e)}",
            "data": None,
        }


# --------------------------------------------------
# COMPANY PROFILE ROUTER
# --------------------------------------------------


def get_company_profile(ticker: str):

    if is_indian_ticker(ticker):
        return get_yahoo_company_profile(ticker)

    try:
        result = fetch_alpha_vantage_data("OVERVIEW", ticker)

        if not result or not result.get("Name"):
            return {
                "success": False,
                "message": "Company profile information is unavailable.",
                "data": None,
            }

        profile = {
            "symbol": result.get("Symbol"),
            "company_name": result.get("Name"),
            "short_name": result.get("Name"),
            "sector": result.get("Sector"),
            "industry": result.get("Industry"),
            "country": result.get("Country"),
            "website": None,
            "business_summary": result.get("Description"),
            "exchange": result.get("Exchange"),
            "currency": result.get("Currency"),
            "employees": clean_value(result.get("FullTimeEmployees")),
            "market_cap": clean_value(result.get("MarketCapitalization")),
            "current_price": None,
            "52_week_high": clean_value(result.get("52WeekHigh")),
            "52_week_low": clean_value(result.get("52WeekLow")),
            "dividend_yield": clean_value(result.get("DividendYield")),
            "pe_ratio": clean_value(result.get("PERatio")),
            "eps": clean_value(result.get("EPS")),
            "book_value": clean_value(result.get("BookValue")),
            "profit_margin": clean_value(result.get("ProfitMargin")),
            "operating_margin": clean_value(result.get("OperatingMarginTTM")),
            "return_on_assets": clean_value(result.get("ReturnOnAssetsTTM")),
            "return_on_equity": clean_value(result.get("ReturnOnEquityTTM")),
            "revenue_ttm": clean_value(result.get("RevenueTTM")),
            "ebitda": clean_value(result.get("EBITDA")),
            "analyst_target_price": clean_value(result.get("AnalystTargetPrice")),
        }

        return {
            "success": True,
            "message": "Company profile retrieved successfully.",
            "data": profile,
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"Unable to retrieve company profile: {str(e)}",
            "data": None,
        }


# --------------------------------------------------
# YAHOO FINANCE STATEMENT CONVERSION
# --------------------------------------------------


def dataframe_to_reports(dataframe):

    reports = []

    if dataframe is None or dataframe.empty:
        return reports

    for date in dataframe.columns:

        if hasattr(date, "strftime"):
            period = date.strftime("%Y-%m-%d")
        else:
            period = str(date)

        report = {"fiscalDateEnding": period}

        for metric, value in dataframe[date].items():

            cleaned = clean_value(value)

            if cleaned is not None:
                report[str(metric)] = cleaned

        reports.append(report)

    return reports


def get_yahoo_financial_statement(ticker: str, statement_type: str):

    try:
        yahoo_ticker = get_yahoo_ticker(ticker)
        stock = yf.Ticker(yahoo_ticker)

        if statement_type == "income_statement":
            annual = stock.income_stmt
            quarterly = stock.quarterly_income_stmt

        elif statement_type == "balance_sheet":
            annual = stock.balance_sheet
            quarterly = stock.quarterly_balance_sheet

        elif statement_type == "cash_flow":
            annual = stock.cashflow
            quarterly = stock.quarterly_cashflow

        else:
            return {
                "success": False,
                "message": "Invalid financial statement type.",
                "data": None,
            }

        annual_reports = dataframe_to_reports(annual)
        quarterly_reports = dataframe_to_reports(quarterly)

        return process_financial_reports(
            annual_reports, quarterly_reports, statement_type, "Yahoo Finance"
        )

    except Exception as e:
        return {
            "success": False,
            "message": f"Unable to retrieve {statement_type}: {str(e)}",
            "data": None,
        }


# --------------------------------------------------
# COMMON STATEMENT PROCESSING
# --------------------------------------------------


def process_financial_reports(
    annual_reports, quarterly_reports, statement_type, source
):

    if not annual_reports and not quarterly_reports:
        return {
            "success": False,
            "message": f"{statement_type.replace('_', ' ').title()} is unavailable.",
            "data": None,
        }

    records = {}

    for report in annual_reports:

        period = report.get("fiscalDateEnding")

        if not period:
            continue

        period_name = f"{period} (Annual)"

        for metric, value in report.items():

            if metric == "fiscalDateEnding":
                continue

            records.setdefault(metric, {})
            records[metric][period_name] = clean_value(value)

    for report in quarterly_reports:

        period = report.get("fiscalDateEnding")

        if not period:
            continue

        period_name = f"{period} (Quarterly)"

        for metric, value in report.items():

            if metric == "fiscalDateEnding":
                continue

            records.setdefault(metric, {})
            records[metric][period_name] = clean_value(value)

    statement_data = []

    for metric, values in records.items():

        statement_data.append({"metric": metric, "values": values})

    if not statement_data:
        return {
            "success": False,
            "message": f"{statement_type.replace('_', ' ').title()} is unavailable.",
            "data": None,
        }

    return {
        "success": True,
        "message": f"{statement_type.replace('_', ' ').title()} retrieved successfully from {source}.",
        "total_metrics": len(statement_data),
        "data": statement_data,
    }


# --------------------------------------------------
# FINANCIAL STATEMENT ROUTER
# --------------------------------------------------


def get_financial_statement(ticker: str, statement_type: str):

    if statement_type not in ["income_statement", "balance_sheet", "cash_flow"]:
        return {
            "success": False,
            "message": "Invalid financial statement type.",
            "data": None,
        }

    # Indian companies: Yahoo Finance directly
    if is_indian_ticker(ticker):
        return get_yahoo_financial_statement(ticker, statement_type)

    # Other companies: Alpha Vantage
    functions = {
        "income_statement": "INCOME_STATEMENT",
        "balance_sheet": "BALANCE_SHEET",
        "cash_flow": "CASH_FLOW",
    }

    try:
        result = fetch_alpha_vantage_data(functions[statement_type], ticker)

        annual_reports = result.get("annualReports", [])
        quarterly_reports = result.get("quarterlyReports", [])

        return process_financial_reports(
            annual_reports, quarterly_reports, statement_type, "Alpha Vantage"
        )

    except Exception as e:
        return {
            "success": False,
            "message": f"Unable to retrieve {statement_type}: {str(e)}",
            "data": None,
        }


# --------------------------------------------------
# MAIN FINANCIAL INFORMATION FUNCTION
# --------------------------------------------------


def get_company_financial_information(ticker: str):

    try:

        profile = get_company_profile(ticker)

        income_statement = get_financial_statement(ticker, "income_statement")

        balance_sheet = get_financial_statement(ticker, "balance_sheet")

        cash_flow = get_financial_statement(ticker, "cash_flow")

        return {
            "success": True,
            "ticker": ticker.upper(),
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "company_profile": profile,
            "financial_statements": {
                "income_statement": income_statement,
                "balance_sheet": balance_sheet,
                "cash_flow_statement": cash_flow,
            },
        }

    except Exception as e:
        return {
            "success": False,
            "ticker": ticker.upper(),
            "message": ("Unable to retrieve company financial information: " + str(e)),
            "data": None,
        }
