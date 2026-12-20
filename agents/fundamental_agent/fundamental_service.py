
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import pandas as pd


# ---------------------------------------------------------------------------
# 1. DATA LAYER
# ---------------------------------------------------------------------------

@dataclass
class CompanyData:
    symbol: str
    info: dict = field(default_factory=dict)
    income: pd.DataFrame = field(default_factory=pd.DataFrame)
    balance: pd.DataFrame = field(default_factory=pd.DataFrame)
    cashflow: pd.DataFrame = field(default_factory=pd.DataFrame)


def fetch_company(symbol: str) -> CompanyData:
    """Fetch company information and financial statements from Yahoo Finance."""

    import yfinance as yf

    ticker = yf.Ticker(symbol)

    try:
        info = ticker.info or {}
    except Exception:
        info = {}

    return CompanyData(
        symbol=symbol,
        info=info,
        income=_safe(lambda: ticker.financials),
        balance=_safe(lambda: ticker.balance_sheet),
        cashflow=_safe(lambda: ticker.cashflow),
    )


def _safe(fn) -> pd.DataFrame:
    try:
        df = fn()
        return df if isinstance(df, pd.DataFrame) else pd.DataFrame()
    except Exception:
        return pd.DataFrame()


def series(df: pd.DataFrame, *names: str) -> pd.Series:

    if df is None or df.empty:
        return pd.Series(dtype=float)

    for name in names:
        if name in df.index:
            result = pd.to_numeric(
                df.loc[name],
                errors="coerce"
            ).dropna()

            result.index = pd.to_datetime(result.index)
            return result.sort_index()

    return pd.Series(dtype=float)


def latest(s: pd.Series) -> Optional[float]:
    return float(s.iloc[-1]) if len(s) else None


def ratio(a: Optional[float], b: Optional[float]) -> Optional[float]:

    if a is None or b in (None, 0):
        return None

    if _nan(a) or _nan(b):
        return None

    return a / b


def _nan(x) -> bool:
    return isinstance(x, float) and math.isnan(x)


def pct_change(s: pd.Series) -> pd.Series:
    return s.pct_change().dropna() * 100


# ---------------------------------------------------------------------------
# 2. DATA VALIDATION
# ---------------------------------------------------------------------------

def validate(d: CompanyData) -> list[str]:

    issues = []

    rev = series(d.income, "Total Revenue", "Operating Revenue")
    ni = series(d.income, "Net Income", "Net Income Common Stockholders")
    eq = series(
        d.balance,
        "Stockholders Equity",
        "Common Stock Equity",
        "Total Equity Gross Minority Interest"
    )
    debt = series(d.balance, "Total Debt")

    price = d.info.get("currentPrice") or d.info.get("regularMarketPrice")

    required = {
        "revenue": rev,
        "net income": ni,
        "shareholders' equity": eq,
        "total debt": debt,
    }

    for name, s in required.items():
        if s.empty:
            issues.append(f"Missing: {name} not available.")

    if price is None:
        issues.append(
            "Missing: current share price not available "
            "(P/E, P/B may be unreliable)."
        )

    if 0 < len(rev) < 3:
        issues.append(
            f"Limited history: only {len(rev)} annual period(s) "
            "of revenue; trends are weak."
        )

    if len(rev) and (datetime.now() - rev.index[-1]).days > 548:
        issues.append(
            f"Stale data: latest annual report is {rev.index[-1].date()}."
        )

    if (
        len(rev)
        and len(ni)
        and latest(ni) is not None
        and latest(rev) is not None
        and latest(rev) > 0
        and latest(ni) > latest(rev)
    ):
        issues.append(
            "Inconsistent: net income exceeds revenue "
            "(possible one-off gain or data error)."
        )

    if len(eq) and latest(eq) is not None and latest(eq) <= 0:
        issues.append(
            "Warning: shareholders' equity is zero/negative; "
            "P/B and ROE are not meaningful."
        )

    eps = d.info.get("trailingEps")
    pe_reported = d.info.get("trailingPE")

    if price and eps and pe_reported and eps > 0:
        own = price / eps

        if abs(own - pe_reported) / pe_reported > 0.15:
            issues.append(
                f"Inconsistent: reported P/E {pe_reported:.1f} "
                f"vs price/EPS {own:.1f}."
            )

    cur = d.info.get("currency")
    fin_cur = d.info.get("financialCurrency")

    if cur and fin_cur and cur != fin_cur:
        issues.append(
            f"Currency mismatch: price in {cur}, financials in {fin_cur}; "
            "ratios from raw numbers may be distorted."
        )

    assets = series(d.balance, "Total Assets")
    liab = series(d.balance, "Total Liabilities Net Minority Interest")

    if len(assets) and len(liab) and len(eq):

        a = latest(assets)
        l = latest(liab)
        e = latest(eq)

        mi = latest(series(d.balance, "Minority Interest")) or 0

        if a and abs(a - (l + e + mi)) / a > 0.05:
            issues.append(
                "Inconsistent: assets != liabilities + equity (>5% gap)."
            )

    return issues


# ---------------------------------------------------------------------------
# 3. FINANCIAL METRICS
# ---------------------------------------------------------------------------

def compute_metrics(d: CompanyData) -> dict:

    inc = d.income
    bal = d.balance
    cf = d.cashflow
    info = d.info

    rev = series(inc, "Total Revenue", "Operating Revenue")
    gp = series(inc, "Gross Profit")
    op = series(inc, "Operating Income", "EBIT")
    ni = series(inc, "Net Income", "Net Income Common Stockholders")
    ebit = series(inc, "EBIT", "Operating Income")
    intexp = series(inc, "Interest Expense")

    eq = series(bal, "Stockholders Equity", "Common Stock Equity")
    debt = series(bal, "Total Debt")

    cash = series(
        bal,
        "Cash Cash Equivalents And Short Term Investments",
        "Cash And Cash Equivalents"
    )

    ca = series(bal, "Current Assets")
    cl = series(bal, "Current Liabilities")
    assets = series(bal, "Total Assets")

    fcf = series(cf, "Free Cash Flow")
    ocf = series(cf, "Operating Cash Flow")

    price = info.get("currentPrice") or info.get("regularMarketPrice")
    eps = info.get("trailingEps")
    shares = info.get("sharesOutstanding")

    # Valuation

    pe = info.get("trailingPE") or (
        ratio(price, eps) if eps and eps > 0 else None
    )

    bvps = ratio(latest(eq), shares)

    pb = info.get("priceToBook") or (
        ratio(price, bvps) if bvps and bvps > 0 else None
    )

    # Profitability

    avg_eq = (
        float(eq.iloc[-2:].mean())
        if len(eq) >= 2
        else latest(eq)
    )

    roe = ratio(latest(ni), avg_eq)
    roa = ratio(latest(ni), latest(assets))

    invested = (latest(debt) or 0) + (latest(eq) or 0)

    roic = (
        ratio((latest(ebit) or 0) * 0.75, invested)
        if len(ebit) and invested
        else None
    )

    metrics = {
        "symbol": d.symbol,
        "name": info.get("longName") or info.get("shortName") or d.symbol,
        "sector": info.get("sector"),
        "currency": info.get("financialCurrency") or info.get("currency"),
        "latest_period": str(rev.index[-1].date()) if len(rev) else None,
        "price": price,
        "market_cap": info.get("marketCap"),

        "revenue": latest(rev),
        "net_income": latest(ni),
        "operating_income": latest(op),
        "eps": eps,

        "gross_margin_pct": _pct(ratio(latest(gp), latest(rev))),
        "operating_margin_pct": _pct(ratio(latest(op), latest(rev))),
        "net_margin_pct": _pct(ratio(latest(ni), latest(rev))),

        "roe_pct": _pct(roe),
        "roa_pct": _pct(roa),
        "roic_pct": _pct(roic),

        "total_debt": latest(debt),
        "cash": latest(cash),

        "net_debt": (
            latest(debt) - latest(cash)
            if len(debt) and len(cash)
            else None
        ),

        "debt_to_equity": ratio(latest(debt), latest(eq)),

        "interest_coverage": (
            ratio(latest(ebit), abs(latest(intexp)))
            if len(intexp) and latest(intexp)
            else None
        ),

        "current_ratio": ratio(latest(ca), latest(cl)),
        "free_cash_flow": latest(fcf),
        "ocf_to_net_income": ratio(latest(ocf), latest(ni)),

        "pe": pe,
        "pb": pb,
        "dividend_yield_pct": _norm_yield(info.get("dividendYield")),
    }

    return {k: _round(v) for k, v in metrics.items()}


def _pct(x):
    return None if x is None else x * 100


def _norm_yield(y):

    if y is None:
        return None

    return y * 100 if y < 0.2 else y


def _round(v):

    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return round(float(v), 2) if math.isfinite(float(v)) else None

    return v


# ---------------------------------------------------------------------------
# 4. HISTORICAL ANALYSIS
# ---------------------------------------------------------------------------

def historical_analysis(d: CompanyData) -> dict:

    inc = d.income
    bal = d.balance

    rev = series(inc, "Total Revenue", "Operating Revenue")
    ni = series(inc, "Net Income", "Net Income Common Stockholders")
    op = series(inc, "Operating Income", "EBIT")

    eq = series(bal, "Stockholders Equity", "Common Stock Equity")
    debt = series(bal, "Total Debt")

    def cagr(s: pd.Series) -> Optional[float]:

        if len(s) < 2 or s.iloc[0] <= 0 or s.iloc[-1] <= 0:
            return None

        years = (s.index[-1] - s.index[0]).days / 365.25

        if years <= 0:
            return None

        return ((s.iloc[-1] / s.iloc[0]) ** (1 / years) - 1) * 100

    table = pd.DataFrame({
        "revenue": rev,
        "net_income": ni,
        "net_margin_pct": (ni / rev * 100),
        "operating_margin_pct": (op / rev * 100),
        "debt_to_equity": (debt / eq),
        "roe_pct": (ni / eq * 100),
    }).dropna(how="all")

    table.index = [i.strftime("%Y-%m") for i in table.index]

    return {
        "table": table.round(2).to_dict(orient="index"),

        "revenue_yoy_pct": {
            k.strftime("%Y-%m"): round(v, 2)
            for k, v in pct_change(rev).items()
        },

        "net_income_yoy_pct": {
            k.strftime("%Y-%m"): round(v, 2)
            for k, v in pct_change(ni).items()
        },

        "revenue_cagr_pct": _round(cagr(rev)),
        "net_income_cagr_pct": _round(cagr(ni)),
        "periods": len(rev),
    }


# ---------------------------------------------------------------------------
# 5. PEER COMPARISON
# ---------------------------------------------------------------------------

PEER_METRICS = [
    "pe",
    "pb",
    "roe_pct",
    "net_margin_pct",
    "operating_margin_pct",
    "debt_to_equity",
    "current_ratio",
]

LOWER_IS_BETTER = {
    "pe",
    "pb",
    "debt_to_equity",
}


def peer_comparison(target: dict, peers: list[dict]) -> dict:

    if not peers:
        return {
            "available": False,
            "note": "No peers supplied."
        }

    output = {
        "available": True,
        "peers": [p["symbol"] for p in peers],
        "metrics": {},
    }

    for key in PEER_METRICS:

        values = [
            p[key]
            for p in peers
            if p.get(key) is not None
        ]

        target_value = target.get(key)

        if target_value is None or not values:

            output["metrics"][key] = {
                "company": target_value,
                "peer_median": None,
                "verdict": "insufficient data",
            }

            continue

        median = float(pd.Series(values).median())

        better = (
            target_value < median
            if key in LOWER_IS_BETTER
            else target_value > median
        )

        diff = (
            abs(target_value - median) / abs(median)
            if median
            else 0
        )

        verdict = (
            "in line"
            if diff < 0.1
            else (
                "better than peers"
                if better
                else "weaker than peers"
            )
        )

        if key in ("pe", "pb"):

            verdict = (
                "in line"
                if diff < 0.1
                else (
                    "cheaper than peers"
                    if target_value < median
                    else "pricier than peers"
                )
            )

        output["metrics"][key] = {
            "company": target_value,
            "peer_median": round(median, 2),
            "verdict": verdict,
        }

    return output


# ---------------------------------------------------------------------------
# 6. PLAIN-ENGLISH EXPLANATION
# ---------------------------------------------------------------------------

def _money(v, cur=""):

    if v is None:
        return "n/a"

    a = abs(v)

    for divisor, suffix in (
        (1e12, "T"),
        (1e9, "B"),
        (1e6, "M"),
    ):

        if a >= divisor:
            return f"{cur} {v / divisor:,.2f}{suffix}".strip()

    return f"{cur} {v:,.0f}".strip()


def explain(m: dict, h: dict, peers: dict, issues: list[str]) -> str:

    lines = []

    cur = m.get("currency") or ""

    lines.append(
        f"{m['name']} ({m['symbol']}) – fundamental snapshot, "
        f"period ending {m['latest_period']}"
    )

    lines.append("=" * len(lines[0]))

    # Revenue and earnings

    lines.append("\n1) Revenue & earnings")

    if m["revenue"] is not None:

        lines.append(
            f"   Revenue was {_money(m['revenue'], cur)} "
            f"and net income {_money(m['net_income'], cur)}."
        )

    revenue_yoy = list(h["revenue_yoy_pct"].values())
    income_yoy = list(h["net_income_yoy_pct"].values())

    if revenue_yoy:

        lines.append(
            f"   Revenue grew {revenue_yoy[-1]:+.1f}% last year"
            + (
                f"; {h['revenue_cagr_pct']:.1f}% a year "
                f"over {h['periods']} periods."
                if h["revenue_cagr_pct"] is not None
                else "."
            )
        )

    if income_yoy:

        trend = "rising" if income_yoy[-1] > 0 else "falling"

        lines.append(
            f"   Net income is {trend} "
            f"({income_yoy[-1]:+.1f}% last year)."
        )

    # Profitability

    lines.append("\n2) Profitability")

    if m["net_margin_pct"] is not None:

        margin = m["net_margin_pct"]

        quality = (
            "strong"
            if margin >= 15
            else "moderate"
            if margin >= 7
            else "thin"
        )

        lines.append(
            f"   Net margin {margin:.1f}% ({quality}); "
            f"operating margin {_fmt(m['operating_margin_pct'], '%')}."
        )

    if m["roe_pct"] is not None:

        roe = m["roe_pct"]

        quality = (
            "high"
            if roe >= 18
            else "decent"
            if roe >= 12
            else "low"
        )

        lines.append(
            f"   ROE {roe:.1f}% ({quality}): "
            "profit generated per unit of shareholder capital."
        )

    # Debt and financial stability

    lines.append("\n3) Debt & financial stability")

    if m["debt_to_equity"] is not None:

        debt_equity = m["debt_to_equity"]

        quality = (
            "low"
            if debt_equity < 0.5
            else "moderate"
            if debt_equity < 1.5
            else "high"
        )

        lines.append(
            f"   Debt/Equity {debt_equity:.2f} ({quality} leverage)."
        )

    if m["net_debt"] is not None:

        lines.append(
            "   " + (
                "Net cash position."
                if m["net_debt"] < 0
                else f"Net debt {_money(m['net_debt'], cur)}."
            )
        )

    if m["interest_coverage"] is not None:
        lines.append(
            f"   Interest coverage {m['interest_coverage']:.1f}x."
        )

    if m["current_ratio"] is not None:

        current_ratio = m["current_ratio"]

        quality = (
            "comfortable"
            if current_ratio >= 1.5
            else "adequate"
            if current_ratio >= 1
            else "tight"
        )

        lines.append(
            f"   Current ratio {current_ratio:.2f} "
            f"({quality} short-term liquidity)."
        )

    if m["free_cash_flow"] is not None:
        lines.append(
            f"   Free cash flow {_money(m['free_cash_flow'], cur)}."
        )

    # Valuation

    lines.append("\n4) Valuation")

    lines.append(
        f"   P/E {_fmt(m['pe'])}, "
        f"P/B {_fmt(m['pb'])}, "
        f"dividend yield {_fmt(m['dividend_yield_pct'], '%')}."
    )

    # Peer comparison

    lines.append("\n5) Versus peers")

    if peers.get("available"):

        for key, value in peers["metrics"].items():

            if value["peer_median"] is not None:

                lines.append(
                    f"   {key}: {value['company']} vs peer median "
                    f"{value['peer_median']} → {value['verdict']}"
                )

    else:
        lines.append("   " + peers["note"])

    # Data quality

    lines.append("\n6) Data quality")

    lines.extend(
        [f"   - {issue}" for issue in issues]
        or ["   No issues detected."]
    )

    lines.append(
        "\nSummary: " + _summary(m, revenue_yoy, income_yoy)
    )

    lines.append(
        "\n(Educational analysis only, not investment advice.)"
    )

    return "\n".join(lines)


def _fmt(v, suffix=""):
    return "n/a" if v is None else f"{v:.2f}{suffix}"


def _summary(m, revenue_yoy, income_yoy):

    positive = []
    negative = []

    if revenue_yoy:

        if revenue_yoy[-1] > 5:
            positive.append("growing revenue")
        else:
            negative.append("weak revenue growth")

    if income_yoy:

        if income_yoy[-1] > 0:
            positive.append("rising earnings")
        else:
            negative.append("declining earnings")

    if m["roe_pct"] is not None:

        if m["roe_pct"] >= 15:
            positive.append("high ROE")
        elif m["roe_pct"] < 8:
            negative.append("low ROE")

    if m["debt_to_equity"] is not None:

        if m["debt_to_equity"] < 0.5:
            positive.append("low debt")
        elif m["debt_to_equity"] > 1.5:
            negative.append("heavy debt")

    return (
        "Strengths: "
        + (", ".join(positive) or "none clear")
        + ". Concerns: "
        + (", ".join(negative) or "none clear")
        + "."
    )


# ---------------------------------------------------------------------------
# 7. AGENT ORCHESTRATION
# ---------------------------------------------------------------------------

class FundamentalAnalysisAgent:

    def __init__(self, fetcher=fetch_company):
        self.fetch = fetcher

    def analyse(
        self,
        symbol: str,
        peers: Optional[list[str]] = None
    ) -> dict:

        # Fetch target company

        data = self.fetch(symbol)

        if data is None:
            raise ValueError(
                f"Unable to retrieve financial data for {symbol}."
            )

        if not data.info and data.income.empty and data.balance.empty:
            raise ValueError(
                f"No financial information found for {symbol}. "
                "Check the ticker symbol or Yahoo Finance availability."
            )

        # Validate and calculate metrics

        issues = validate(data)

        metrics = compute_metrics(data)

        history = historical_analysis(data)

        # Fetch peer companies

        peer_metrics = []
        peer_issues = []

        for peer in peers or []:

            try:

                peer_data = self.fetch(peer)

                if peer_data is None:
                    raise ValueError("No data returned.")

                peer_metrics.append(
                    compute_metrics(peer_data)
                )

            except Exception as e:

                peer_issues.append(
                    f"Peer {peer} could not be loaded: {e}"
                )

        # Compare target company with peers

        comparison = peer_comparison(
            metrics,
            peer_metrics
        )

        issues += peer_issues

        # Generate plain-English report

        report = explain(
            metrics,
            history,
            comparison,
            issues
        )

        return {
            "metrics": metrics,
            "history": history,
            "peers": comparison,
            "data_issues": issues,
            "report": report,
        }
