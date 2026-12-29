# AI-Powered Stock Research System – Individual Contributions

## Project Overview

This folder contains my individual contributions to the AI-Powered Multi-Agent System for Market Analysis and Research.

The project aims to provide users with comprehensive stock market research by integrating company financial information, specialized AI agents, news and sentiment analysis, risk assessment, and consolidated research report generation.

My contributions include:

- Password hashing and verification.
- Company information and financial data retrieval.
- News Agent backend and frontend development.
- API integration and consolidated multi-agent research.
- AI-powered stock research report generation.
- PDF and Markdown report generation.
- Research history and report retrieval.

## 1. Password Hashing

### Implementation

- Implemented password hashing using `pwdlib`.
- Converted plain-text passwords into secure password hashes.
- Stored hashed passwords instead of plain-text passwords.
- Implemented password verification during login.

### Files

- `backend/main.py`
- `backend/models.py`

### Output

Secure password hashing and verification for user authentication.

## 2. Company Information and Financial Data

### Implementation

- Retrieved company profile information.
- Retrieved available financial information.
- Integrated company financial data retrieval.
- Structured company information into API responses.
- Handled unavailable financial information.

### Files

- `backend/company_financials.py`
- `backend/routers/company.py`
- `backend/main.py`

### Example

Retrieve Infosys (INFY) company information and available financial details.

## 3. News and Sentiment Analysis Agent

The News Agent provides company-related financial news and AI-based news analysis.

### Backend Implementation

- Implemented company search functionality.
- Integrated Marketaux for company-related news retrieval.
- Developed AI-based news analysis functionality.
- Implemented News Agent API endpoints.
- Handled news retrieval and analysis responses.

### Backend Files

- `backend/agents/news_agent/company_search.py`
- `backend/agents/news_agent/marketaux_service.py`
- `backend/agents/news_agent/gemini_service.py`
- `backend/routers/news.py`

### Frontend Implementation

- Developed the News Agent React interface.
- Connected the frontend to the News Agent API.
- Displayed company-related news and analysis.

### Frontend Files

- `frontend/news-agent/NewsAgent.jsx`
- `frontend/news-agent/NewsAgent.css`
- `frontend/news-agent/newsService.js`

## 4. Multi-Agent API Integration and Research

### Implementation

- Integrated the News Agent with the research workflow.
- Integrated existing specialized agent outputs.
- Combined research results into consolidated responses.
- Developed the `/api/research` FastAPI endpoint.
- Connected the React frontend to the research API.
- Worked on multiple-company research and failure handling.

### Files

- `backend/routers/research.py`
- `backend/main.py`
- `backend/models.py`
- `frontend/src/supervisor-agent/SupervisorResearch.jsx`
- `frontend/src/supervisor-agent/SupervisorResearch.css`
- `frontend/src/stock-search/StockSearch.jsx`

### Output

Consolidated stock research results through the FastAPI backend and React frontend.

## 5. Module 8 – AI-Powered Research Report Generation

### Objective

The objective of Module 8 is to combine the outputs of the specialized agents coordinated by the Supervisor Agent and generate one comprehensive, structured stock research report.

Instead of presenting separate agent responses, the application organizes the findings into a single research report.

### Report Components

The research report covers the following sections:

#### A. Company Overview

- Company name.
- Stock ticker symbol.
- Stock exchange.
- Industry or business sector.
- Company description.
- Report generation date and analysis period.

#### B. Fundamental Analysis

- Revenue and earnings.
- Profitability.
- Debt levels and financial stability.
- Financial ratios.
- Historical financial performance.
- Peer comparison when reliable data is available.

#### C. Technical Analysis

- Historical stock price trends.
- Simple Moving Average (SMA).
- Exponential Moving Average (EMA).
- Relative Strength Index (RSI).
- Moving Average Convergence Divergence (MACD).
- Historical volatility.
- Technical conditions and indicator findings.

#### D. News and Sentiment Summary

- Recent financial news.
- Company announcements.
- News summaries.
- Positive, negative, or neutral sentiment.
- Publication dates and original source links.

#### E. Risk Assessment

- Historical stock volatility.
- Maximum drawdown.
- Financial and industry-related risks.
- Missing or outdated information.
- Uncertainty and limitations.

#### F. Conflicting Findings

- Identifies differences between agent findings.
- Presents positive and negative signals together.
- Explains conflicting fundamental, technical, news, and risk observations.

#### G. Sources and Limitations

- Source names and URLs.
- Publication dates where available.
- Data retrieval timestamps.
- Missing information.
- Analysis limitations and uncertainty.

### Implementation

- Receives research outputs from the Supervisor Agent.
- Organizes agent findings into predefined report sections.
- Generates structured research report content.
- Supports downloadable report formats.
- Provides research history functionality.

### Backend Files

- `backend/routers/report_generator.py`
- `backend/routers/research.py`
- `backend/routers/research_history.py`
- `backend/database.py`
- `backend/models.py`
- `backend/main.py`
- `backend/requirements.txt`

### Frontend Files

- `frontend/src/supervisor-agent/SupervisorResearch.jsx`
- `frontend/src/supervisor-agent/SupervisorResearch.css`
- `frontend/src/stock-search/StockSearch.jsx`
- `frontend/src/stock-search/StockSearch.css`
- `frontend/src/stock-search/ResearchHistory.jsx`
- `frontend/src/stock-search/ResearchHistory.css`

### Downloadable Reports

The application supports the following report formats:

**PDF Format**
- Generates a formatted research report.
- Allows users to download the report.

**Markdown Format**
- Organizes research findings using Markdown headings and sections.
- Supports readable text and source links.

### Research History

- Provides research history functionality.
- Supports retrieving previously generated research reports.

### Expected Output

A comprehensive stock research report combining company information, fundamental analysis, technical analysis, news and sentiment, risk assessment, conflicting findings, and supporting sources.

## 6. Technologies Used

- Python
- FastAPI
- React.js
- JavaScript
- PostgreSQL
- SQLAlchemy
- REST APIs
- Marketaux API
- Financial data APIs
- AI-based news analysis
- ReportLab
- Markdown

## 7. Project Folder Structure

```text
ai_stock_ind/
│
├── README.md
│
├── backend/
│   ├── agents/
│   │   └── news_agent/
│   │       ├── company_search.py
│   │       ├── gemini_service.py
│   │       └── marketaux_service.py
│   │
│   ├── company_financials.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── requirements.txt
│   │
│   └── routers/
│       ├── company.py
│       ├── news.py
│       ├── report_generator.py
│       ├── research.py
│       └── research_history.py
│
└── frontend/
    │
    ├── news-agent/
    │   ├── NewsAgent.css
    │   ├── NewsAgent.jsx
    │   └── newsService.js
    │
    └── src/
        ├── stock-search/
        │   ├── ResearchHistory.css
        │   ├── ResearchHistory.jsx
        │   ├── StockSearch.css
        │   └── StockSearch.jsx
        │
        └── supervisor-agent/
            ├── SupervisorResearch.css
            └── SupervisorResearch.jsx
```

## 8. Conclusion

The individual contributions cover multiple components of the AI-Powered Stock Research System, including authentication support, company financial information retrieval, News Agent development, multi-agent API integration, and AI-powered research report generation.

Module 8 brings the outputs of the specialized agents together into a structured research report with downloadable formats and research history functionality.

The overall objective is to make stock research more organized, understandable, and accessible to users.

## Note

This folder represents my individual contributions within the team's project. Some files, including the main application and shared models, may contain common team implementation alongside my contributions. The folder is intended to document the relevant files and work contributed to the overall project.