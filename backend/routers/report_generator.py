"""
Module 8 - Structured Stock Research Report Generator

Endpoints:
    POST /api/reports/pdf
    POST /api/reports/markdown

Public functions:
    generate_research_report(research) -> dict
    generate_pdf_report(report_data) -> bytes

The report includes concise summaries of all four agents.
Raw agent JSON is never printed in the report.
"""

import io
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)


router = APIRouter(
    prefix="/api/reports",
    tags=["Research Reports"],
)


# ---------------------------------------------------------
# REQUEST MODEL
# ---------------------------------------------------------


class ReportRequest(BaseModel):
    research: dict = Field(
        ...,
        description="Complete Supervisor Agent research response",
    )


# ---------------------------------------------------------
# GENERAL HELPERS
# ---------------------------------------------------------


def safe_text(value: Any, default: str = "Not available") -> str:
    """Convert simple values to safe readable text."""

    if value is None or value == "":
        return default

    if isinstance(value, bool):
        return "Yes" if value else "No"

    if isinstance(value, (int, float)):
        return f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"

    if isinstance(value, list):
        return (
            ", ".join(safe_text(item, "") for item in value if item is not None)
            or default
        )

    if isinstance(value, dict):
        return default

    return str(value).strip()


def number(value: Any, suffix: str = "") -> str:
    try:
        if value is None:
            return "Not available"
        return f"{float(value):,.2f}{suffix}"
    except (ValueError, TypeError):
        return "Not available"


def get_nested(data: Any, *keys: str, default=None):
    """Safely retrieve a nested dictionary value."""

    current = data

    for key in keys:
        if not isinstance(current, dict):
            return default

        current = current.get(key)

    return current if current is not None else default


def as_list(value: Any) -> list:
    if isinstance(value, list):
        return value

    if value is None:
        return []

    return [value]


def clean_list(items: Any, limit: int = 8) -> list[str]:
    """Return concise readable list items, never raw dictionaries."""

    results = []

    for item in as_list(items):
        if isinstance(item, str):
            text = item.strip()
        elif isinstance(item, dict):
            text = (
                item.get("description")
                or item.get("message")
                or item.get("title")
                or item.get("issue")
                or ""
            )
            text = str(text).strip()
        else:
            text = ""

        if text and text not in results:
            results.append(text)

        if len(results) >= limit:
            break

    return results


def unwrap_research(data: dict) -> dict:
    """Accept either the inner research object or API response wrapper."""

    if not isinstance(data, dict):
        return {}

    if isinstance(data.get("research"), dict):
        return data["research"]

    return data


def extract_agent_results(research: dict) -> dict:
    results = research.get("agent_results", {})

    return results if isinstance(results, dict) else {}


def get_fundamental(agent: dict) -> dict:
    return agent.get("metrics", {}) if isinstance(agent, dict) else {}


def get_technical(agent: dict) -> dict:
    return agent.get("technical_analysis", {}) if isinstance(agent, dict) else {}


def get_risk_report(agent: dict) -> dict:
    return agent.get("risk_report", {}) if isinstance(agent, dict) else {}


# ---------------------------------------------------------
# SOURCE EXTRACTION
# ---------------------------------------------------------


def valid_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False

    try:
        parsed = urlparse(value.strip())

        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def extract_sources(agent_results: dict) -> list[dict]:
    """Collect only real source URLs supplied by agents."""

    sources = []
    seen = set()

    def scan(value: Any, agent_name: str):
        if isinstance(value, dict):
            url = value.get("url") or value.get("source_url") or value.get("link")

            if valid_url(url) and url not in seen:
                seen.add(url)

                sources.append(
                    {
                        "agent": agent_name,
                        "title": str(
                            value.get("title")
                            or value.get("source")
                            or value.get("name")
                            or "Research source"
                        ),
                        "url": url,
                        "date": str(
                            value.get("published_at")
                            or value.get("publication_date")
                            or value.get("date")
                            or ""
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

    return sources[:30]


# ---------------------------------------------------------
# MISSING INFORMATION
# ---------------------------------------------------------


def collect_missing_information(agent_results: dict) -> list[dict]:
    """
    Collect only actual data gaps and limitations.

    IMPORTANT:
    Never add complete agent dictionaries here.
    """

    missing = []

    def add(agent_name: str, message: Any):
        if not isinstance(message, str):
            return

        message = message.strip()

        if not message:
            return

        item = {
            "agent": agent_name.capitalize(),
            "message": message,
        }

        if item not in missing:
            missing.append(item)

    fundamental = agent_results.get("fundamental", {})
    technical = agent_results.get("technical", {})
    news = agent_results.get("news", {})
    risk = get_risk_report(agent_results.get("risk", {}))

    # Fundamental data issues
    if isinstance(fundamental, dict):
        for issue in clean_list(fundamental.get("data_issues"), 5):
            add("Fundamental", issue)

        peers = fundamental.get("peers", {})

        if isinstance(peers, dict) and peers.get("available") is False:
            add(
                "Fundamental",
                peers.get("note") or "Peer comparison data is unavailable.",
            )

    # Technical data gaps - only explicit missing information
    if isinstance(technical, dict):
        for issue in clean_list(technical.get("missing_information"), 4):
            add("Technical", issue)

        for issue in clean_list(technical.get("data_issues"), 4):
            add("Technical", issue)

    # News uncertainties
    if isinstance(news, dict):
        for issue in clean_list(news.get("uncertainties"), 5):
            add("News", issue)

    # Risk missing information
    if isinstance(risk, dict):
        for issue in clean_list(risk.get("missing_information"), 5):
            add("Risk", issue)

    # Limit the size of this section
    return missing[:15]


def collect_limitations(agent_results: dict) -> list[str]:
    risk = get_risk_report(agent_results.get("risk", {}))

    limitations = clean_list(
        risk.get("uncertainties_and_limitations"),
        8,
    )

    fundamental = agent_results.get("fundamental", {})

    if isinstance(fundamental, dict):
        for issue in clean_list(fundamental.get("data_issues"), 4):
            if issue not in limitations:
                limitations.append(issue)

    return limitations[:12]


# ---------------------------------------------------------
# REPORT GENERATION
# ---------------------------------------------------------


def generate_research_report(research: dict) -> dict:
    """Generate a concise structured report from Supervisor output."""

    research = unwrap_research(research)
    agent_results = extract_agent_results(research)

    fundamental_agent = agent_results.get("fundamental", {})
    technical_agent = agent_results.get("technical", {})
    news_agent = agent_results.get("news", {})
    risk_agent = agent_results.get("risk", {})

    fundamental = get_fundamental(fundamental_agent)
    technical = get_technical(technical_agent)
    risk = get_risk_report(risk_agent)

    history = (
        fundamental_agent.get("history", {})
        if isinstance(fundamental_agent, dict)
        else {}
    )

    # Fundamental section
    fundamental_section = {
        "company_name": fundamental.get("name"),
        "sector": fundamental.get("sector"),
        "currency": fundamental.get("currency"),
        "latest_period": fundamental.get("latest_period"),
        "price": fundamental.get("price"),
        "market_cap": fundamental.get("market_cap"),
        "revenue": fundamental.get("revenue"),
        "net_income": fundamental.get("net_income"),
        "eps": fundamental.get("eps"),
        "gross_margin_pct": fundamental.get("gross_margin_pct"),
        "operating_margin_pct": fundamental.get("operating_margin_pct"),
        "net_margin_pct": fundamental.get("net_margin_pct"),
        "roe_pct": fundamental.get("roe_pct"),
        "debt_to_equity": fundamental.get("debt_to_equity"),
        "current_ratio": fundamental.get("current_ratio"),
        "free_cash_flow": fundamental.get("free_cash_flow"),
        "pe": fundamental.get("pe"),
        "pb": fundamental.get("pb"),
        "dividend_yield_pct": fundamental.get("dividend_yield_pct"),
        "revenue_cagr_pct": history.get("revenue_cagr_pct"),
        "net_income_cagr_pct": history.get("net_income_cagr_pct"),
    }

    # Technical section
    technical_section = {
        "price_trend": technical.get("price_trend"),
        "ema_trend": technical.get("ema_trend"),
        "sma_20": technical.get("sma_20"),
        "sma_50": technical.get("sma_50"),
        "ema_12": technical.get("ema_12"),
        "ema_26": technical.get("ema_26"),
        "rsi_value": technical.get("rsi_value"),
        "rsi_status": technical.get("rsi_status"),
        "macd_value": technical.get("macd_value"),
        "signal_line": technical.get("signal_line"),
        "macd_status": technical.get("macd_status"),
        "volatility_status": technical.get("volatility_status"),
        "total_records": technical_agent.get("total_records")
        if isinstance(technical_agent, dict)
        else None,
    }

    # News section
    news_section = {
        "sentiment": news_agent.get("overall_sentiment")
        if isinstance(news_agent, dict)
        else None,
        "summary": news_agent.get("summary") if isinstance(news_agent, dict) else None,
        "key_events": clean_list(
            news_agent.get("key_events") if isinstance(news_agent, dict) else [],
            5,
        ),
        "possible_impact": news_agent.get("possible_impact")
        if isinstance(news_agent, dict)
        else None,
        "uncertainties": clean_list(
            news_agent.get("uncertainties") if isinstance(news_agent, dict) else [],
            5,
        ),
    }

    # Risk section
    historical_volatility = risk.get("historical_volatility", {})
    maximum_drawdown = risk.get("maximum_drawdown", {})

    risk_section = {
        "overall_risk": risk.get("overall_risk"),
        "risk_summary": risk.get("risk_summary"),
        "historical_volatility": historical_volatility,
        "maximum_drawdown": maximum_drawdown,
        "financial_risks": clean_list(risk.get("financial_risks"), 5),
        "sector_risks": clean_list(risk.get("sector_risks"), 5),
        "alternative_scenarios": as_list(risk.get("alternative_scenarios"))[:3],
    }

    statuses = research.get("agent_status", {})
    if not isinstance(statuses, dict):
        statuses = {}

    completed = research.get("completed_agents", [])
    failed = research.get("failed_agents", [])

    conflicts = clean_list(research.get("cross_agent_conflicts"), 8)

    # Keep only real conflicts; never substitute full agent results.
    missing = collect_missing_information(agent_results)
    limitations = collect_limitations(agent_results)
    sources = extract_sources(agent_results)

    return {
        "company_name": research.get("company_name", "Unknown Company"),
        "symbol": research.get("symbol", "N/A"),
        "market": research.get("market", "N/A"),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "overall_status": research.get("overall_status", "completed"),
        "agent_status": statuses,
        "completed_agents": completed if isinstance(completed, list) else [],
        "failed_agents": failed if isinstance(failed, list) else [],
        "fundamental": fundamental_section,
        "technical": technical_section,
        "news": news_section,
        "risk": risk_section,
        "conflicts": conflicts,
        "missing_information": missing,
        "limitations": limitations,
        "sources": sources,
        "disclaimer": (
            "This report is for educational and research purposes only. "
            "It is not personalized investment advice or a recommendation "
            "to buy or sell securities. Historical performance does not "
            "guarantee future results."
        ),
    }


# ---------------------------------------------------------
# MARKDOWN REPORT
# ---------------------------------------------------------


def generate_markdown_report(report: dict) -> str:
    """Convert structured report into readable Markdown."""

    f = report["fundamental"]
    t = report["technical"]
    n = report["news"]
    r = report["risk"]

    lines = [
        f"# AI Stock Research Report: {report['company_name']}",
        "",
        f"**Symbol:** {report['symbol']}",
        f"**Market:** {str(report['market']).upper()}",
        f"**Generated:** {report['generated_at']}",
        f"**Status:** {report['overall_status']}",
        "",
        "---",
        "",
        "## 1. Research Execution",
        "",
        f"**Completed agents:** {len(report['completed_agents'])}/4",
        f"**Failed agents:** {len(report['failed_agents'])}",
        "",
        "## 2. Fundamental Analysis",
        "",
    ]

    fundamental_labels = [
        ("Sector", "sector"),
        ("Currency", "currency"),
        ("Financial period", "latest_period"),
        ("Price", "price"),
        ("Market capitalization", "market_cap"),
        ("Revenue", "revenue"),
        ("Net income", "net_income"),
        ("EPS", "eps"),
        ("Operating margin", "operating_margin_pct"),
        ("Net margin", "net_margin_pct"),
        ("ROE", "roe_pct"),
        ("Debt / Equity", "debt_to_equity"),
        ("Current ratio", "current_ratio"),
        ("Free cash flow", "free_cash_flow"),
        ("P/E", "pe"),
        ("P/B", "pb"),
        ("Dividend yield", "dividend_yield_pct"),
        ("Revenue CAGR", "revenue_cagr_pct"),
        ("Net income CAGR", "net_income_cagr_pct"),
    ]

    for label, key in fundamental_labels:
        value = f.get(key)

        if value is not None:
            suffix = "%" if key.endswith("_pct") else ""
            lines.append(f"- **{label}:** {number(value, suffix)}")

    lines.extend(
        [
            "",
            "## 3. Technical Analysis",
            "",
        ]
    )

    technical_labels = [
        ("Price trend", "price_trend"),
        ("EMA trend", "ema_trend"),
        ("SMA 20", "sma_20"),
        ("SMA 50", "sma_50"),
        ("EMA 12", "ema_12"),
        ("EMA 26", "ema_26"),
        ("RSI", "rsi_value"),
        ("RSI status", "rsi_status"),
        ("MACD", "macd_value"),
        ("Signal line", "signal_line"),
        ("MACD status", "macd_status"),
        ("Volatility status", "volatility_status"),
    ]

    for label, key in technical_labels:
        value = t.get(key)

        if value is not None:
            lines.append(f"- **{label}:** {safe_text(value)}")

    if t.get("total_records") is not None:
        lines.append(f"- **Records analyzed:** {t['total_records']}")

    lines.extend(
        [
            "",
            "## 4. News and Sentiment",
            "",
            f"**Overall sentiment:** {safe_text(n.get('sentiment'))}",
            "",
            safe_text(n.get("summary")),
            "",
            "### Key Events",
        ]
    )

    for item in n["key_events"]:
        lines.append(f"- {item}")

    lines.extend(
        [
            "",
            "### Possible Impact",
            "",
            safe_text(n.get("possible_impact")),
            "",
            "## 5. Risk Assessment",
            "",
            f"**Overall risk:** {safe_text(r.get('overall_risk'))}",
            "",
            safe_text(r.get("risk_summary")),
            "",
        ]
    )

    volatility = r.get("historical_volatility", {})
    drawdown = r.get("maximum_drawdown", {})

    if isinstance(volatility, dict):
        lines.append(
            f"- **Historical volatility:** "
            f"{number(volatility.get('value'), '%')} "
            f"({safe_text(volatility.get('risk_level'))})"
        )

    if isinstance(drawdown, dict):
        lines.append(
            f"- **Maximum drawdown:** "
            f"{number(drawdown.get('maximum_drawdown'), '%')} "
            f"({safe_text(drawdown.get('risk_level'))})"
        )

    for heading, key in [
        ("Financial Risks", "financial_risks"),
        ("Sector Risks", "sector_risks"),
    ]:
        lines.extend(["", f"### {heading}"])

        if r[key]:
            lines.extend([f"- {item}" for item in r[key]])
        else:
            lines.append("- No specific findings were reported.")

    lines.extend(["", "### Alternative Scenarios"])

    for scenario in r["alternative_scenarios"]:
        if isinstance(scenario, dict):
            lines.extend(
                [
                    "",
                    f"**{safe_text(scenario.get('scenario'))}**",
                    safe_text(scenario.get("description")),
                    "",
                    f"Possible impact: {safe_text(scenario.get('possible_impact'))}",
                ]
            )

    lines.extend(["", "## 6. Cross-Agent Conflicts"])

    if report["conflicts"]:
        lines.extend([f"- {item}" for item in report["conflicts"]])
    else:
        lines.append("- No cross-agent conflicts were reported.")

    lines.extend(["", "## 7. Sources"])

    if report["sources"]:
        for source in report["sources"]:
            lines.append(f"- [{source['title']}]({source['url']}) ({source['agent']})")
    else:
        lines.append(
            "No valid source URLs were supplied by the agents. "
            "No source links have been invented."
        )

    lines.extend(["", "## 8. Missing Information"])

    if report["missing_information"]:
        for item in report["missing_information"]:
            lines.append(f"- **{item['agent']}:** {item['message']}")
    else:
        lines.append("- No specific missing information was reported.")

    lines.extend(["", "## 9. Limitations"])

    if report["limitations"]:
        lines.extend([f"- {item}" for item in report["limitations"]])
    else:
        lines.append("- No additional limitations were supplied.")

    lines.extend(
        [
            "",
            "## 10. Disclaimer",
            "",
            report["disclaimer"],
            "",
        ]
    )

    return "\n".join(lines)


# ---------------------------------------------------------
# PDF HELPERS
# ---------------------------------------------------------


def pdf_safe(value: Any) -> str:
    """Escape text for ReportLab Paragraph."""

    from xml.sax.saxutils import escape

    return escape(safe_text(value))


def make_paragraph(text: Any, style) -> Paragraph:
    return Paragraph(pdf_safe(text), style)


def add_section(story, title, styles):
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(pdf_safe(title), styles["Section"]))
    story.append(Spacer(1, 2 * mm))


def add_bullet_list(story, items, styles, empty_message):
    if not items:
        story.append(Paragraph(pdf_safe(empty_message), styles["BodyCustom"]))
        return

    for item in items:
        if isinstance(item, dict):
            text = (
                f"<b>{pdf_safe(item.get('agent'))}:</b> {pdf_safe(item.get('message'))}"
            )
        else:
            text = pdf_safe(item)

        story.append(Paragraph(f"&bull;&nbsp; {text}", styles["BodyCustom"]))
        story.append(Spacer(1, 2 * mm))


def add_table(story, rows, styles):
    """Create a compact two-column table."""

    table_data = [
        [
            Paragraph("<b>Metric</b>", styles["TableHeader"]),
            Paragraph("<b>Value</b>", styles["TableHeader"]),
        ]
    ]

    for label, value in rows:
        if value is None or value == "":
            continue

        table_data.append(
            [
                Paragraph(pdf_safe(label), styles["TableCell"]),
                Paragraph(pdf_safe(value), styles["TableCell"]),
            ]
        )

    if len(table_data) == 1:
        story.append(Paragraph("No data available.", styles["BodyCustom"]))
        return

    table = Table(
        table_data,
        colWidths=[65 * mm, 105 * mm],
        repeatRows=1,
    )

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#203864")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F7FB")),
                ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#26344D")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE3EF")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    story.append(table)


# ---------------------------------------------------------
# PDF REPORT
# ---------------------------------------------------------


def generate_pdf_report(report_data: dict) -> bytes:
    """Generate a concise, professional PDF report."""

    report = report_data

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=19 * mm,
        leftMargin=19 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title=f"{report['company_name']} Stock Research Report",
        author="AI Stock Research System",
    )

    base_styles = getSampleStyleSheet()

    styles = {
        "TitleCustom": ParagraphStyle(
            "TitleCustom",
            parent=base_styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=28,
            textColor=colors.HexColor("#203864"),
            alignment=TA_CENTER,
            spaceAfter=10,
        ),
        "Subtitle": ParagraphStyle(
            "Subtitle",
            parent=base_styles["Normal"],
            fontSize=10,
            leading=15,
            textColor=colors.HexColor("#68758D"),
            alignment=TA_CENTER,
        ),
        "Section": ParagraphStyle(
            "Section",
            parent=base_styles["Heading2"],
            fontSize=14,
            leading=19,
            textColor=colors.HexColor("#203864"),
            spaceBefore=8,
            spaceAfter=5,
        ),
        "BodyCustom": ParagraphStyle(
            "BodyCustom",
            parent=base_styles["BodyText"],
            fontSize=9,
            leading=14,
            textColor=colors.HexColor("#344054"),
            spaceAfter=3,
            wordWrap="CJK",
        ),
        "TableHeader": ParagraphStyle(
            "TableHeader",
            parent=base_styles["Normal"],
            fontSize=9,
            leading=12,
            textColor=colors.white,
        ),
        "TableCell": ParagraphStyle(
            "TableCell",
            parent=base_styles["Normal"],
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#26344D"),
            wordWrap="CJK",
        ),
    }

    story = []

    # Cover / heading
    story.append(Spacer(1, 12 * mm))
    story.append(
        Paragraph(
            "AI STOCK RESEARCH REPORT",
            styles["TitleCustom"],
        )
    )
    story.append(
        Paragraph(
            f"<b>{pdf_safe(report['company_name'])}</b>",
            styles["Subtitle"],
        )
    )
    story.append(
        Paragraph(
            f"Symbol: {pdf_safe(report['symbol'])} "
            f"&nbsp; | &nbsp; Market: {pdf_safe(str(report['market']).upper())}",
            styles["Subtitle"],
        )
    )
    story.append(
        Paragraph(
            f"Generated: {pdf_safe(report['generated_at'])}",
            styles["Subtitle"],
        )
    )
    story.append(Spacer(1, 8 * mm))

    # Execution status
    add_section(story, "1. Research Execution", styles)

    execution_rows = [
        ("Overall status", safe_text(report["overall_status"])),
        ("Agents completed", str(len(report["completed_agents"])) + " / 4"),
        ("Agents failed", str(len(report["failed_agents"]))),
    ]

    add_table(story, execution_rows, styles)

    # Fundamental
    f = report["fundamental"]
    add_section(story, "2. Fundamental Analysis", styles)

    fundamental_rows = [
        ("Sector", safe_text(f.get("sector"))),
        ("Currency", safe_text(f.get("currency"))),
        ("Financial period", safe_text(f.get("latest_period"))),
        ("Price", number(f.get("price"))),
        ("Market capitalization", number(f.get("market_cap"))),
        ("Revenue", number(f.get("revenue"))),
        ("Net income", number(f.get("net_income"))),
        ("EPS", number(f.get("eps"))),
        ("Operating margin", number(f.get("operating_margin_pct"), "%")),
        ("Net margin", number(f.get("net_margin_pct"), "%")),
        ("ROE", number(f.get("roe_pct"), "%")),
        ("Debt / Equity", number(f.get("debt_to_equity"))),
        ("Current ratio", number(f.get("current_ratio"))),
        ("Free cash flow", number(f.get("free_cash_flow"))),
        ("P/E", number(f.get("pe"))),
        ("P/B", number(f.get("pb"))),
        ("Dividend yield", number(f.get("dividend_yield_pct"), "%")),
        ("Revenue CAGR", number(f.get("revenue_cagr_pct"), "%")),
        ("Net income CAGR", number(f.get("net_income_cagr_pct"), "%")),
    ]

    add_table(story, fundamental_rows, styles)

    # Technical
    t = report["technical"]
    add_section(story, "3. Technical Analysis", styles)

    technical_rows = [
        ("Price trend", safe_text(t.get("price_trend"))),
        ("EMA trend", safe_text(t.get("ema_trend"))),
        ("SMA 20", number(t.get("sma_20"))),
        ("SMA 50", number(t.get("sma_50"))),
        ("EMA 12", number(t.get("ema_12"))),
        ("EMA 26", number(t.get("ema_26"))),
        ("RSI", number(t.get("rsi_value"))),
        ("RSI status", safe_text(t.get("rsi_status"))),
        ("MACD", number(t.get("macd_value"))),
        ("Signal line", number(t.get("signal_line"))),
        ("MACD status", safe_text(t.get("macd_status"))),
        ("Volatility status", safe_text(t.get("volatility_status"))),
        ("Records analyzed", safe_text(t.get("total_records"))),
    ]

    add_table(story, technical_rows, styles)

    # News
    n = report["news"]
    add_section(story, "4. News and Sentiment", styles)

    story.append(
        Paragraph(
            f"<b>Overall sentiment:</b> {pdf_safe(n.get('sentiment'))}",
            styles["BodyCustom"],
        )
    )

    story.append(Spacer(1, 2 * mm))
    story.append(
        Paragraph(
            pdf_safe(n.get("summary")),
            styles["BodyCustom"],
        )
    )

    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("<b>Key Events</b>", styles["BodyCustom"]))

    add_bullet_list(
        story,
        n.get("key_events", []),
        styles,
        "No key events were reported.",
    )

    story.append(Paragraph("<b>Possible Impact</b>", styles["BodyCustom"]))
    story.append(
        Paragraph(
            pdf_safe(n.get("possible_impact")),
            styles["BodyCustom"],
        )
    )

    # Risk
    r = report["risk"]
    add_section(story, "5. Risk Assessment", styles)

    volatility = r.get("historical_volatility", {})
    drawdown = r.get("maximum_drawdown", {})

    risk_rows = [
        ("Overall risk", safe_text(r.get("overall_risk"))),
        (
            "Historical volatility",
            number(
                volatility.get("value") if isinstance(volatility, dict) else None,
                "%",
            ),
        ),
        (
            "Volatility risk level",
            safe_text(
                volatility.get("risk_level") if isinstance(volatility, dict) else None
            ),
        ),
        (
            "Maximum drawdown",
            number(
                drawdown.get("maximum_drawdown")
                if isinstance(drawdown, dict)
                else None,
                "%",
            ),
        ),
        (
            "Drawdown risk level",
            safe_text(
                drawdown.get("risk_level") if isinstance(drawdown, dict) else None
            ),
        ),
    ]

    add_table(story, risk_rows, styles)

    story.append(Spacer(1, 3 * mm))
    story.append(
        Paragraph(
            pdf_safe(r.get("risk_summary")),
            styles["BodyCustom"],
        )
    )

    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph("<b>Financial Risks</b>", styles["BodyCustom"]))

    add_bullet_list(
        story,
        r.get("financial_risks", []),
        styles,
        "No specific financial risk findings were reported. "
        "This does not prove financial risks are absent.",
    )

    story.append(Paragraph("<b>Sector Risks</b>", styles["BodyCustom"]))

    add_bullet_list(
        story,
        r.get("sector_risks", []),
        styles,
        "No specific sector risk findings were reported.",
    )

    story.append(Paragraph("<b>Alternative Scenarios</b>", styles["BodyCustom"]))

    for scenario in r.get("alternative_scenarios", []):
        if not isinstance(scenario, dict):
            continue

        scenario_text = (
            f"<b>{pdf_safe(scenario.get('scenario'))}</b><br/>"
            f"{pdf_safe(scenario.get('description'))}<br/>"
            f"<b>Possible impact:</b> "
            f"{pdf_safe(scenario.get('possible_impact'))}"
        )

        story.append(Paragraph(scenario_text, styles["BodyCustom"]))
        story.append(Spacer(1, 2 * mm))

    # Conflicts
    add_section(story, "6. Cross-Agent Conflicts", styles)

    add_bullet_list(
        story,
        report.get("conflicts", []),
        styles,
        "No cross-agent conflicts were reported.",
    )

    # Sources
    add_section(story, "7. Sources", styles)

    sources = report.get("sources", [])

    if sources:
        for source in sources:
            if not isinstance(source, dict):
                continue

            url = source.get("url", "")
            title = pdf_safe(source.get("title"))
            agent = pdf_safe(source.get("agent"))

            if valid_url(url):
                from xml.sax.saxutils import escape

                safe_url = escape(url, {'"': "&quot;"})

                story.append(
                    Paragraph(
                        f"&bull;&nbsp; <b>{title}</b> ({agent})<br/>"
                        f'<link href="{safe_url}" color="#315EE8">'
                        f"{safe_url}</link>",
                        styles["BodyCustom"],
                    )
                )
                story.append(Spacer(1, 2 * mm))
    else:
        story.append(
            Paragraph(
                "No valid source URLs were supplied by the agents. "
                "No source links have been invented.",
                styles["BodyCustom"],
            )
        )

    # Missing information - only concise messages
    add_section(story, "8. Missing Information", styles)

    add_bullet_list(
        story,
        report.get("missing_information", []),
        styles,
        "No specific missing information was reported.",
    )

    # Limitations
    add_section(story, "9. Limitations", styles)

    add_bullet_list(
        story,
        report.get("limitations", []),
        styles,
        "No additional limitations were supplied by the agents.",
    )

    # Disclaimer
    add_section(story, "10. Disclaimer", styles)

    story.append(
        Paragraph(
            pdf_safe(report["disclaimer"]),
            styles["BodyCustom"],
        )
    )

    def add_page_number(canvas, doc):
        canvas.saveState()

        canvas.setStrokeColor(colors.HexColor("#DCE3EF"))
        canvas.line(
            19 * mm,
            15 * mm,
            A4[0] - 19 * mm,
            15 * mm,
        )

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#7A8497"))

        canvas.drawString(
            19 * mm,
            10 * mm,
            f"{report['symbol']} | AI Stock Research Report",
        )

        canvas.drawRightString(
            A4[0] - 19 * mm,
            10 * mm,
            f"Page {doc.page}",
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    buffer.seek(0)
    return buffer.getvalue()


# ---------------------------------------------------------
# API ENDPOINTS
# ---------------------------------------------------------


@router.post("/markdown")
def download_markdown_report(request: ReportRequest):
    try:
        report = generate_research_report(request.research)
        markdown = generate_markdown_report(report)

        filename = f"{report['symbol'].replace('.', '_')}_research_report.md"

        return Response(
            content=markdown,
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": (f'attachment; filename="{filename}"')},
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Markdown report generation failed: {str(exc)}",
        )


@router.post("/pdf")
def download_pdf_report(request: ReportRequest):
    try:
        report = generate_research_report(request.research)
        pdf_bytes = generate_pdf_report(report)

        filename = f"{report['symbol'].replace('.', '_')}_research_report.pdf"

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": (f'attachment; filename="{filename}"')},
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"PDF report generation failed: {str(exc)}",
        )
