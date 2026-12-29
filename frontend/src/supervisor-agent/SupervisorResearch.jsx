import { useState } from "react";
import "./SupervisorResearch.css";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const AGENTS = [
  {
    key: "fundamental",
    title: "Fundamental Analysis",
    description: "Financial strength and company performance",
    metrics: [
      ["Price", ["price", "current_price", "latest_price"]],
      ["Market Cap", ["market_cap", "marketcap"]],
      ["Revenue", ["revenue", "total_revenue"]],
      ["Net Income", ["net_income", "netincome"]],
      ["Operating Margin", ["operating_margin_pct", "operating_margin"]],
      ["Net Margin", ["net_margin_pct", "net_margin"]],
      ["Debt / Equity", ["debt_to_equity", "debt_equity"]],
      ["Current Ratio", ["current_ratio"]],
    ],
  },
  {
    key: "technical",
    title: "Technical Analysis",
    description: "Price trend and key technical indicators",
    metrics: [
      ["Trend", ["price_trend", "trend", "overall_trend", "market_trend"]],
      ["RSI", ["rsi_value", "rsi", "rsi_14"]],
      ["MACD", ["macd_value", "macd"]],
      ["Moving Average", ["moving_average", "sma_20", "sma_50"]],
      ["Support", ["support", "support_level"]],
      ["Resistance", ["resistance", "resistance_level"]],
    ],
  },
  {
    key: "news",
    title: "News & Sentiment",
    description: "News tone and possible market impact",
    metrics: [
      ["Sentiment", ["overall_sentiment", "sentiment"]],
      ["Summary", ["summary", "overall_summary"]],
      ["Possible Impact", ["possible_impact", "market_impact"]],
      ["Key Events", ["key_events", "important_events"]],
      ["Uncertainties", ["uncertainties", "limitations"]],
    ],
  },
  {
    key: "risk",
    title: "Risk Analysis",
    description: "Volatility, drawdown and financial risks",
    metrics: [
      ["Risk Level", ["overall_risk", "risk_level", "overall_risk_level"]],
      ["Volatility", ["historical_volatility", "volatility"]],
      ["Maximum Drawdown", ["maximum_drawdown", "max_drawdown"]],
      ["Financial Risks", ["financial_risks", "financial_risk"]],
      ["Sector Risks", ["sector_risks", "sector_risk"]],
      [
        "Risk Summary",
        ["risk_summary", "summary", "overall_summary", "conclusion"],
      ],
    ],
  },
];

const normalizeKey = (key) =>
  String(key)
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");

function isUseful(value) {
  return value !== null && value !== undefined && value !== "";
}

function findValue(source, aliases, depth = 0) {
  if (!source || typeof source !== "object" || depth > 5) {
    return undefined;
  }

  const wanted = aliases.map(normalizeKey);

  for (const [key, value] of Object.entries(source)) {
    if (wanted.includes(normalizeKey(key)) && isUseful(value)) {
      return value;
    }
  }

  for (const value of Object.values(source)) {
    if (value && typeof value === "object") {
      const found = findValue(value, aliases, depth + 1);

      if (isUseful(found)) {
        return found;
      }
    }
  }

  return undefined;
}

function formatLabel(value) {
  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function formatValue(value) {
  if (!isUseful(value)) return "Not available";

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  if (typeof value === "number") {
    return Number.isFinite(value)
      ? value.toLocaleString("en-IN", {
          maximumFractionDigits: 2,
        })
      : "Not available";
  }

  if (Array.isArray(value)) {
    return value
      .slice(0, 3)
      .map((item) =>
        typeof item === "object" && item !== null
          ? Object.values(item).filter(isUseful).slice(0, 2).join(" · ")
          : String(item),
      )
      .join(" • ");
  }

  if (typeof value === "object") {
    return "Details available";
  }

  return String(value);
}

function StatusPill({ status }) {
  const normalized = String(status || "not_started")
    .toLowerCase()
    .replaceAll(" ", "_");

  return (
    <span className={`supervisor-status status-${normalized}`}>
      {formatLabel(normalized)}
    </span>
  );
}

function MetricGrid({ items }) {
  const available = items.filter((item) => isUseful(item.value));

  if (!available.length) {
    return <p className="supervisor-muted">No key metrics were returned.</p>;
  }

  return (
    <div className="supervisor-agent-metrics">
      {available.map((item) => (
        <div className="supervisor-agent-metric" key={item.label}>
          <span>{item.label}</span>

          <strong
            title={typeof item.value === "string" ? item.value : undefined}
          >
            {formatValue(item.value)}
          </strong>
        </div>
      ))}
    </div>
  );
}

function AgentCard({ agent, result, status, error, attempts }) {
  const [showDetails, setShowDetails] = useState(false);

  const metrics = agent.metrics.map(([label, aliases]) => ({
    label,
    value: findValue(result, aliases),
  }));

  return (
    <article className={`supervisor-agent-card agent-${agent.key}`}>
      <div className="supervisor-agent-heading">
        <div>
          <span className="supervisor-agent-kicker">RESEARCH AGENT</span>

          <h3>{agent.title}</h3>

          <p>{agent.description}</p>
        </div>

        <StatusPill status={status} />
      </div>

      {error && <p className="supervisor-agent-error">{error}</p>}

      <MetricGrid items={metrics} />

      <div className="supervisor-agent-footer">
        <span>Attempts: {attempts ?? "—"}</span>

        <button
          type="button"
          className="supervisor-text-button"
          disabled={!result}
          onClick={() => setShowDetails((current) => !current)}
        >
          {showDetails ? "Hide full output" : "View full output"}
        </button>
      </div>

      {showDetails && (
        <pre className="supervisor-agent-raw">
          {JSON.stringify(result, null, 2)}
        </pre>
      )}
    </article>
  );
}

function TechnicalSignals({ signals }) {
  if (!signals || typeof signals !== "object" || !Object.keys(signals).length) {
    return (
      <p className="supervisor-muted">Technical signals are unavailable.</p>
    );
  }

  const preferred = [
    "rsi",
    "macd",
    "sma20",
    "sma50",
    "ema20",
    "trend",
    "support",
    "resistance",
  ];

  const entries = Object.entries(signals);

  const sorted = [...entries].sort(([a], [b]) => {
    const ai = preferred.indexOf(normalizeKey(a));
    const bi = preferred.indexOf(normalizeKey(b));

    return (ai === -1 ? 99 : ai) - (bi === -1 ? 99 : bi);
  });

  return (
    <div className="supervisor-signals-grid">
      {sorted.slice(0, 8).map(([key, signal]) => {
        const value =
          signal && typeof signal === "object" ? signal.value : signal;

        const direction =
          signal && typeof signal === "object" ? signal.direction : null;

        return (
          <div className="supervisor-signal-card" key={key}>
            <span>{formatLabel(key)}</span>

            <strong>{formatValue(value)}</strong>

            {direction && <small>{formatLabel(direction)}</small>}
          </div>
        );
      })}
    </div>
  );
}

function CompactList({ value, emptyText }) {
  if (!isUseful(value)) {
    return <p className="supervisor-muted">{emptyText}</p>;
  }

  const items = Array.isArray(value) ? value : [value];

  if (!items.length) {
    return <p className="supervisor-muted">{emptyText}</p>;
  }

  return (
    <ul className="supervisor-compact-list">
      {items.slice(0, 5).map((item, index) => (
        <li key={index}>{formatValue(item)}</li>
      ))}
    </ul>
  );
}

function ReportSection({ title, subtitle, children, className = "" }) {
  return (
    <section className={`supervisor-section ${className}`}>
      <div className="supervisor-section-heading">
        <div>
          <h2>{title}</h2>

          {subtitle && <p>{subtitle}</p>}
        </div>
      </div>

      {children}
    </section>
  );
}

export default function SupervisorResearch({ company, onBack }) {
  const [period, setPeriod] = useState("1y");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [research, setResearch] = useState(null);

  const [downloading, setDownloading] = useState(false);
  const [downloadError, setDownloadError] = useState("");

  const marketText = [company?.exchange, company?.region, company?.market]
    .filter(Boolean)
    .join(" ");

  const market = /india|nse|bse|bombay/i.test(marketText) ? "india" : "us";

  const runResearch = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResearch(null);
    setDownloadError("");

    const payload = {
      company_name: company?.name || company?.company_name || "",
      symbol: company?.yahooTicker || company?.symbol || "",
      market,
      period,
    };

    if (!payload.company_name || !payload.symbol) {
      setError("Company name and stock symbol are required.");

      setLoading(false);
      return;
    }
    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(`${API_BASE_URL}/api/research`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : `Research failed (${response.status}).`,
        );
      }

      if (!data.success || !data.research) {
        throw new Error(
          data.message || "The Supervisor did not return a report.",
        );
      }

      setResearch(data.research);
    } catch (err) {
      setError(err.message || "Unable to connect to the research API.");
    } finally {
      setLoading(false);
    }
  };

  // Generate and download the PDF using the existing research result.
  const downloadReport = async () => {
    if (!research || downloading) return;

    setDownloading(true);
    setDownloadError("");

    try {
      const response = await fetch(`${API_BASE_URL}/api/reports/pdf`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          research: research,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));

        throw new Error(
          typeof errorData.detail === "string"
            ? errorData.detail
            : `PDF generation failed (${response.status}).`,
        );
      }

      const contentType = response.headers.get("content-type") || "";

      if (!contentType.includes("application/pdf")) {
        throw new Error(
          "The server response was not a PDF. Check the backend report endpoint.",
        );
      }

      const pdfBlob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(pdfBlob);

      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = `${(research.company_name || "Stock").replace(
        /[^a-z0-9_-]/gi,
        "_",
      )}_Research_Report.pdf`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(downloadUrl);
    } catch (err) {
      setDownloadError(
        err.message || "Unable to download the research report.",
      );
    } finally {
      setDownloading(false);
    }
  };

  const agentResults = research?.agent_results || {};
  const agentStatuses = research?.agent_status || {};
  const agentErrors = research?.errors || {};
  const attempts = research?.agent_attempts || {};

  const completedAgents = research?.completed_agents || [];

  const failedAgents = research?.failed_agents || [];

  const conflicts = research?.cross_agent_conflicts || [];

  const missingInformation =
    research?.missing_information ??
    research?.execution_report?.missing_information;

  const news = agentResults.news || research?.news_sentiment || {};

  const newsSummary = findValue(news, ["summary", "overall_summary"]);

  const newsSentiment = findValue(news, ["overall_sentiment", "sentiment"]);

  const riskResult = agentResults.risk || {};

  const riskSummary = findValue(riskResult, [
    "risk_summary",
    "summary",
    "overall_summary",
    "conclusion",
  ]);

  const technicalResult = agentResults.technical || {};

  const technicalSignals =
    research?.technical_signals || technicalResult?.technical_analysis || {};

  const visibleErrors = Object.entries(agentErrors).filter(
    ([, message]) => message && String(message).trim(),
  );

  return (
    <main className="supervisor-page">
      <button type="button" className="supervisor-back-button" onClick={onBack}>
        <span aria-hidden="true">←</span>
        Back to company
      </button>

      <header className="supervisor-hero">
        <div className="supervisor-eyebrow">AI-POWERED EQUITY RESEARCH</div>

        <h1>Stock Research Overview</h1>

        <p>
          One concise view of findings from four specialized research agents.
        </p>
      </header>

      <section className="supervisor-company-panel">
        <div className="supervisor-company-info">
          <span className="supervisor-label">SELECTED COMPANY</span>

          <h2>{company?.name || "Selected company"}</h2>

          <p>
            {company?.symbol || company?.yahooTicker}
            {" · "}
            {market.toUpperCase()} MARKET
          </p>
        </div>

        <form className="supervisor-run-form" onSubmit={runResearch}>
          <div className="supervisor-period-control">
            <label htmlFor="supervisor-period">Analysis period</label>

            <select
              id="supervisor-period"
              value={period}
              onChange={(event) => setPeriod(event.target.value)}
              disabled={loading}
            >
              <option value="1mo">1 Month</option>
              <option value="3mo">3 Months</option>
              <option value="6mo">6 Months</option>
              <option value="1y">1 Year</option>
              <option value="2y">2 Years</option>
              <option value="5y">5 Years</option>
            </select>
          </div>

          <button type="submit" disabled={loading}>
            {loading ? "Analyzing..." : research ? "Run again" : "Run research"}
          </button>
        </form>
      </section>

      {error && (
        <div className="supervisor-error-banner" role="alert">
          {error}
        </div>
      )}

      {loading && (
        <section className="supervisor-loading" aria-live="polite">
          <div className="supervisor-spinner" />

          <div>
            <strong>Research is in progress</strong>

            <p>The four agents are analyzing the selected company.</p>
          </div>
        </section>
      )}

      {!research && !loading && !error && (
        <section className="supervisor-empty">
          <div className="supervisor-empty-icon">✦</div>

          <h2>Ready to analyze</h2>

          <p>
            Choose an analysis period and run research to view the consolidated
            findings.
          </p>
        </section>
      )}

      {research && (
        <>
          <section className="supervisor-summary">
            <div>
              <span className="supervisor-label">RESEARCH STATUS</span>

              <h2>
                {research.overall_status === "completed"
                  ? "Research completed"
                  : "Research partially completed"}
              </h2>

              <p>
                {completedAgents.length} of 4 agents completed
                {failedAgents.length ? ` · ${failedAgents.length} failed` : ""}
              </p>
            </div>

            <StatusPill status={research.overall_status} />
          </section>

          <div className="supervisor-metrics-grid">
            <div className="supervisor-metric-card metric-blue">
              <span>Agents completed</span>
              <strong>{completedAgents.length}</strong>
            </div>

            <div className="supervisor-metric-card metric-green">
              <span>Agents failed</span>
              <strong>{failedAgents.length}</strong>
            </div>

            <div className="supervisor-metric-card metric-orange">
              <span>Conflicts detected</span>
              <strong>{Array.isArray(conflicts) ? conflicts.length : 0}</strong>
            </div>
          </div>

          <ReportSection
            title="Agent findings"
            subtitle="Only key information is shown here. Open an agent's full output when needed."
          >
            <div className="supervisor-agent-grid">
              {AGENTS.map((agent) => (
                <AgentCard
                  key={agent.key}
                  agent={agent}
                  result={agentResults[agent.key]}
                  status={agentStatuses[agent.key]}
                  error={agentErrors[agent.key]}
                  attempts={attempts[agent.key]}
                />
              ))}
            </div>
          </ReportSection>

          <ReportSection
            title="Technical indicators"
            subtitle="A quick view of the main indicators returned by the Technical Agent."
          >
            <TechnicalSignals signals={technicalSignals} />
          </ReportSection>

          <div className="supervisor-insight-grid">
            <ReportSection
              title="News sentiment"
              subtitle="Main news takeaway."
            >
              <div className="supervisor-insight-value">
                {isUseful(newsSentiment)
                  ? formatValue(newsSentiment)
                  : "Not available"}
              </div>

              <p className="supervisor-insight-text">
                {isUseful(newsSummary)
                  ? formatValue(newsSummary)
                  : "No news summary was returned."}
              </p>
            </ReportSection>

            <ReportSection
              title="Risk assessment"
              subtitle="Main conclusion from the Risk Agent."
            >
              <p className="supervisor-insight-text">
                {isUseful(riskSummary)
                  ? formatValue(riskSummary)
                  : "Open the Risk Analysis agent's full output for detailed findings."}
              </p>
            </ReportSection>
          </div>

          {Array.isArray(conflicts) && conflicts.length > 0 && (
            <ReportSection
              title="Cross-agent conflicts"
              subtitle="Only disagreements identified between agent findings."
            >
              <CompactList
                value={conflicts}
                emptyText="No conflicts identified."
              />
            </ReportSection>
          )}

          {isUseful(missingInformation) && (
            <ReportSection
              title="Missing information"
              subtitle="Data gaps that may limit the analysis."
            >
              <CompactList
                value={missingInformation}
                emptyText="No missing information reported."
              />
            </ReportSection>
          )}

          {visibleErrors.length > 0 && (
            <ReportSection
              title="Agent errors"
              className="supervisor-error-section"
            >
              {visibleErrors.map(([agent, message]) => (
                <div className="supervisor-error-item" key={agent}>
                  <strong>{formatLabel(agent)}</strong>
                  <p>{message}</p>
                </div>
              ))}
            </ReportSection>
          )}

          {/* PDF report download section */}
          <section className="supervisor-download-section">
            <div className="supervisor-download-info">
              <div className="supervisor-download-icon">PDF</div>

              <div>
                <h3>Your research report is ready</h3>
                <p>
                  Download the consolidated analysis from the four research
                  agents.
                </p>
              </div>
            </div>

            <button
              type="button"
              className="supervisor-download-button"
              onClick={downloadReport}
              disabled={downloading}
            >
              {downloading ? (
                <>
                  <span className="supervisor-download-spinner" />
                  Generating PDF...
                </>
              ) : (
                <>
                  <span aria-hidden="true">↓</span>
                  Download Research Report
                </>
              )}
            </button>

            {downloadError && (
              <p className="supervisor-download-error" role="alert">
                {downloadError}
              </p>
            )}
          </section>

          <p className="supervisor-disclaimer">
            This report is for research and educational purposes only. It is not
            personalized investment advice or a recommendation to buy or sell
            securities.
          </p>
        </>
      )}
    </main>
  );
}
