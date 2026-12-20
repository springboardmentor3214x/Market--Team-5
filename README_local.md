# AI Stock Research System – Individual Contributions

## Project Overview

This folder contains my individual contributions to the AI-Powered Stock Research System. My responsibilities include password hashing, company financial information retrieval, complete News Agent development, and API integration.

## 1. Password Hashing

**Implementation:**
- Implemented password hashing using `pwdlib`.
- Converted plain-text passwords into secure hashes.
- Stored hashed passwords instead of plain-text passwords.
- Implemented password verification during login.

**Location:** `backend/main.py`

**Supporting file:** `backend/models.py`

**Output:** Secure password hashing and verification.

## 2. Company Information and Financial Statements

**Implementation:**
- Retrieved company profiles.
- Retrieved income statements.
- Retrieved balance sheets.
- Retrieved cash flow statements.
- Handled unavailable financial information.
- Converted financial information into structured JSON responses.
- Implemented FastAPI endpoints for company financial information.

**Files:**
- `backend/company_financials.py`
- `backend/financial_statements.py`
- `backend/routers/company.py`
- Relevant implementation in `backend/main.py`

**Example:** Retrieve Infosys (INFY) company information, including its profile, revenue, expenses, assets and available cash flow information.

## 3. News Agent

The complete News Agent backend and frontend are part of my individual contribution.

### Backend
- Implemented company search functionality.
- Integrated Marketaux for company-related news retrieval.
- Developed AI-based news analysis functionality.
- Implemented News Agent API endpoints.
- Handled news retrieval and analysis responses.

**Files:**
- `backend/agents/news_agent/company_search.py`
- `backend/agents/news_agent/marketaux_service.py`
- `backend/agents/news_agent/gemini_service.py`
- `backend/routers/news.py`

### Frontend
- Developed the News Agent React interface.
- Connected the frontend to the News Agent API.
- Displayed company-related news and analysis.

**Files:**
- `frontend/news-agent/NewsAgent.jsx`
- `frontend/news-agent/NewsAgent.css`
- `frontend/services/newsService.js` (include when collected from the original project)

## 4. API, Risk Integration and Testing

**Implementation:**
- Integrated the existing Risk Agent and News Agent.
- Combined agent outputs into consolidated research results.
- Developed the `/api/research` FastAPI endpoint.
- Connected the React frontend to the research endpoint.
- Worked on multiple-company research and failure handling.

**Files:**
- `backend/routers/research.py`
- `frontend/supervisor-agent/SupervisorResearch.jsx`
- `frontend/supervisor-agent/SupervisorResearch.css`
- Relevant changes in `frontend/stock-search/StockSearch.jsx`

**Output:** Consolidated stock research results through the API and React frontend.

## Technologies Used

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

## Folder Structure

```text
ai_stock_ind/
│
├── README.md
│
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── company_financials.py
│   ├── financial_statements.py
│   ├── agents/
│   │   └── news_agent/
│   │       ├── company_search.py
│   │       ├── marketaux_service.py
│   │       └── gemini_service.py
│   └── routers/
│       ├── company.py
│       ├── news.py
│       └── research.py
│
└── frontend/
    ├── news-agent/
    │   ├── NewsAgent.jsx
    │   └── NewsAgent.css
    ├── services/
    │   └── newsService.js
    ├── stock-search/
    │   ├── StockSearch.jsx
    │   └── StockSearch.css
    └── supervisor-agent/
        ├── SupervisorResearch.jsx
        └── SupervisorResearch.css
```

## Note

This folder represents my individual contributions within the team's project. Some files, such as the main application file, may contain shared team implementation. Supporting dependencies and other team members' modules remain in the original project repository.