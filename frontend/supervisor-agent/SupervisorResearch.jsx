import { useState } from "react";
import "./SupervisorResearch.css";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const AGENTS = [
  {
    key: "fundamental",
    title: "Fundamental Analysis",
    description: "Company financials and business performance",
  },
  {
    key: "technical",
    title: "Technical Analysis",
    description: "Price trends and technical indicators",
  },
  {
    key: "news",
    title: "News & Sentiment",
    description: "Recent news and market sentiment",
  },
  {
    key: "risk",
    title: "Risk Analysis",
    description: "Potential risks and risk assessment",
  },
];

function formatLabel(value) {
  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function isEmpty(value) {
  return (
    value === null ||
    value === undefined ||
    value === "" ||
    (Array.isArray(value) && value.length === 0)
  );
}

function readable(value) {
  if (isEmpty(value)) return "Not available";
  if (typeof value === "string") return value;
  return JSON.stringify(value, null, 2);
}

// Displays nested objects and arrays as readable sections.
function ReadableData({ value, depth = 0 }) {
  if (isEmpty(value)) {
    return <p className="supervisor-no-data">Not available</p>;
  }

  if (typeof value === "boolean") {
    return <span>{value ? "Yes" : "No"}</span>;
  }

  if (typeof value !== "object") {
    return <span>{String(value)}</span>;
  }

  if (Array.isArray(value)) {
    if (value.length === 0) {
      return <p className="supervisor-no-data">No items available.</p>;
    }

    const visibleItems = value.slice(0, 5);

    return (
      <div className="supervisor-readable-list">
        {visibleItems.map((item, index) => (
          <div className="supervisor-readable-item" key={index}>
            {typeof item === "object" && item !== null ? (
              <ReadableData value={item} depth={depth + 1} />
            ) : (
              <p>{String(item)}</p>
            )}
          </div>
        ))}

        {value.length > 5 && (
          <p className="supervisor-no-data">
            {value.length - 5} more items available in the complete report.
          </p>
        )}
      </div>
    );
  }

  const entries = Object.entries(value).filter(
    ([, item]) => item !== null && item !== undefined && item !== "",
  );

  if (entries.length === 0) {
    return <p className="supervisor-no-data">No details available.</p>;
  }

  return (
    <div
      className={`supervisor-readable-data ${
        depth > 0 ? "supervisor-readable-nested" : ""
      }`}
    >
      {entries.map(([key, item]) => (
        <div className="supervisor-readable-field" key={key}>
          <strong>{formatLabel(key)}</strong>

          <div>
            {typeof item === "object" ? (
              <ReadableData value={item} depth={depth + 1} />
            ) : (
              <span>
                {typeof item === "boolean"
                  ? item
                    ? "Yes"
                    : "No"
                  : String(item)}
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}

function StatusPill({ status }) {
  const normalized = String(status || "not_started").toLowerCase();
  const label = normalized.replaceAll("_", " ");

  return (
    <span className={`supervisor-status status-${normalized}`}>{label}</span>
  );
}

function AgentCard({ agent, result, status, error, attempts }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <article className="supervisor-agent-card">
      <div className="supervisor-agent-heading">
        <div>
          <h3>{agent.title}</h3>
          <p>{agent.description}</p>
        </div>

        <StatusPill status={status} />
      </div>

      {error && <p className="supervisor-agent-error">{error}</p>}

      <div className="supervisor-agent-footer">
        <span>Attempts: {attempts ?? "—"}</span>

        <button
          type="button"
          className="supervisor-text-button"
          onClick={() => setExpanded((value) => !value)}
          disabled={result === null || result === undefined}
        >
          {expanded ? "Hide details" : "View details"}
        </button>
      </div>

      {expanded && (
        <div className="supervisor-agent-details">
          <ReadableData value={result} />
        </div>
      )}
    </article>
  );
}

function TechnicalSignals({ signals }) {
  if (!signals || Object.keys(signals).length === 0) {
    return <p className="supervisor-no-data">Technical signals unavailable.</p>;
  }

  return (
    <div className="supervisor-signals-grid">
      {Object.entries(signals).map(([key, signal]) => {
        const value =
          typeof signal === "object" && signal !== null ? signal.value : signal;

        const direction =
          typeof signal === "object" && signal !== null ? signal.direction : "";

        return (
          <div className="supervisor-signal-card" key={key}>
            <span>{formatLabel(key)}</span>
            <strong>{readable(value)}</strong>
            {direction && (
              <small className={`signal-${String(direction).toLowerCase()}`}>
                {formatLabel(direction)}
              </small>
            )}
          </div>
        );
      })}
    </div>
  );
}

function OutputValidation({ validation }) {
  if (!validation || Object.keys(validation).length === 0) {
    return (
      <p className="supervisor-no-data">Validation information unavailable.</p>
    );
  }

  return (
    <div className="supervisor-validation-list">
      {Object.entries(validation).map(([agent, details]) => {
        const valid =
          typeof details === "object" && details !== null
            ? details.valid
            : Boolean(details);

        const reason =
          typeof details === "object" && details !== null ? details.reason : "";

        return (
          <div className="supervisor-validation-item" key={agent}>
            <div>
              <strong>{formatLabel(agent)}</strong>
              {reason && <p>{reason}</p>}
            </div>

            <StatusPill status={valid ? "completed" : "failed"} />
          </div>
        );
      })}
    </div>
  );
}

export default function SupervisorResearch({ company, onBack }) {
  const [period, setPeriod] = useState("1y");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [research, setResearch] = useState(null);

  const marketText = [company?.exchange, company?.region, company?.market]
    .filter(Boolean)
    .join(" ");

  const market = /india|nse|bse|bombay/i.test(marketText) ? "india" : "us";

  const runResearch = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResearch(null);

    const payload = {
      company_name: company?.name || company?.company_name || "",
      symbol: company?.symbol || company?.yahooTicker || "",
      market,
      period,
    };

    if (!payload.company_name || !payload.symbol) {
      setError("Company name and stock symbol are required.");
      setLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/research`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        const detail =
          typeof data.detail === "string"
            ? data.detail
            : readable(data.detail || data.message);

        throw new Error(
          detail || `Research request failed (${response.status}).`,
        );
      }

      if (!data.success || !data.research) {
        throw new Error(
          data.message || "The Supervisor did not return a research report.",
        );
      }

      setResearch(data.research);
    } catch (err) {
      setError(err.message || "Unable to connect to the research API.");
    } finally {
      setLoading(false);
    }
  };

  const agentResults = research?.agent_results || {};
  const agentStatuses = research?.agent_status || {};
  const agentErrors = research?.errors || {};
  const attempts = research?.agent_attempts || {};

  const visibleErrors = Object.entries(agentErrors).filter(
    ([, message]) => message && String(message).trim() !== "",
  );

  const conflicts = research?.cross_agent_conflicts || [];

  return (
    <main className="supervisor-page">
      <button type="button" className="supervisor-back-button" onClick={onBack}>
        ← Back to company
      </button>

      <header className="supervisor-hero">
        <div className="supervisor-eyebrow">MULTI-AGENT ORCHESTRATION</div>

        <h1>AI Stock Research Supervisor</h1>

        <p>
          Run Fundamental, Technical, News and Risk agents together and review
          their consolidated research.
        </p>
      </header>

      <section className="supervisor-company-panel">
        <div>
          <span className="supervisor-label">Selected company</span>
          <h2>{company?.name || "Selected company"}</h2>

          <p>
            {company?.symbol} <span>·</span> {market.toUpperCase()} market
          </p>
        </div>

        <form className="supervisor-run-form" onSubmit={runResearch}>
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

          <button type="submit" disabled={loading}>
            {loading
              ? "Running agents..."
              : research
                ? "Run again"
                : "Run full research"}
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
            <strong>Supervisor is coordinating the agents</strong>
            <p>
              Collecting and combining research. This may take a little time.
            </p>
          </div>
        </section>
      )}

      {!research && !loading && !error && (
        <section className="supervisor-empty">
          <div className="supervisor-empty-icon">✦</div>
          <h2>Ready to start research</h2>
          <p>
            Select an analysis period and run the Supervisor to receive one
            consolidated report.
          </p>
        </section>
      )}

      {research && (
        <>
          <section className="supervisor-summary">
            <div>
              <span className="supervisor-label">Overall execution</span>

              <h2>
                {research.overall_status === "completed"
                  ? "Research completed"
                  : "Partial research report"}
              </h2>

              <p>
                {research.completed_agents?.length ?? 0} agents completed
                {research.failed_agents?.length
                  ? ` · ${research.failed_agents.length} failed`
                  : ""}
              </p>
            </div>

            <StatusPill status={research.overall_status} />
          </section>

          <section className="supervisor-section">
            <div className="supervisor-section-title">
              <div>
                <span className="supervisor-label">AGENT BREAKDOWN</span>
                <h2>Specialized agent results</h2>
              </div>
            </div>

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
          </section>

          <section className="supervisor-section">
            <span className="supervisor-label">SUPERVISOR OUTPUT</span>
            <h2>Consolidated findings</h2>

            <div className="supervisor-findings-grid">
              <div className="supervisor-finding-card">
                <h3>Completed agents</h3>
                <p>
                  {research.completed_agents?.length
                    ? research.completed_agents.map(formatLabel).join(", ")
                    : "None"}
                </p>
              </div>

              <div className="supervisor-finding-card">
                <h3>Failed agents</h3>
                <p>
                  {research.failed_agents?.length
                    ? research.failed_agents.map(formatLabel).join(", ")
                    : "None"}
                </p>
              </div>

              <div className="supervisor-finding-card">
                <h3>News sentiment</h3>
                <p className="supervisor-sentiment">
                  {readable(research.news_sentiment)}
                </p>
              </div>
            </div>
          </section>

          <section className="supervisor-section">
            <h2>Technical signals</h2>
            <TechnicalSignals signals={research.technical_signals} />
          </section>

          <section className="supervisor-section">
            <h2>Cross-agent observations</h2>

            {Array.isArray(conflicts) && conflicts.length === 0 ? (
              <p className="supervisor-no-data">
                No cross-agent conflicts identified.
              </p>
            ) : (
              <ReadableData value={conflicts} />
            )}
          </section>

          {research.output_validation && (
            <section className="supervisor-section">
              <h2>Output validation</h2>
              <OutputValidation validation={research.output_validation} />
            </section>
          )}

          {visibleErrors.length > 0 && (
            <section className="supervisor-section">
              <h2>Agent errors</h2>

              <div className="supervisor-error-list">
                {visibleErrors.map(([agent, message]) => (
                  <div key={agent}>
                    <strong>{formatLabel(agent)}</strong>
                    <p>{message}</p>
                  </div>
                ))}
              </div>
            </section>
          )}

          <details className="supervisor-raw-report">
            <summary>View complete consolidated response</summary>

            <pre className="supervisor-json-output">{readable(research)}</pre>
          </details>

          <p className="supervisor-disclaimer">
            This report is for research and educational purposes only. It is not
            personalized investment advice or a recommendation to buy or sell.
          </p>
        </>
      )}
    </main>
  );
}
