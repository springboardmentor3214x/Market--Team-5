import { Fragment, useCallback, useEffect, useState } from "react";
import "./ResearchHistory.css";

const API_BASE_URL = "http://127.0.0.1:8000";
const HISTORY_LIMIT = 10;

// ==========================================
// MARKDOWN INLINE FORMATTER
// ==========================================

function renderInline(text) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g);

  return parts.map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={index}>{part.slice(2, -2)}</strong>;
    }

    if (part.startsWith("`") && part.endsWith("`")) {
      return <code key={index}>{part.slice(1, -1)}</code>;
    }

    if (part.startsWith("*") && part.endsWith("*")) {
      return <em key={index}>{part.slice(1, -1)}</em>;
    }

    return <Fragment key={index}>{part}</Fragment>;
  });
}

// ==========================================
// MARKDOWN TABLE HELPERS
// ==========================================

function getTableCells(line) {
  return line
    .trim()
    .replace(/^\|/, "")
    .replace(/\|$/, "")
    .split("|")
    .map((cell) => cell.trim());
}

function isTableSeparator(line) {
  const cells = getTableCells(line);

  return cells.length > 0 && cells.every((cell) => /^:?-{3,}:?$/.test(cell));
}

// ==========================================
// MARKDOWN REPORT RENDERER
// ==========================================

function MarkdownReport({ content }) {
  if (!content || typeof content !== "string") {
    return <p>No report content available.</p>;
  }

  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const elements = [];

  let index = 0;
  let key = 0;

  while (index < lines.length) {
    const line = lines[index].trim();

    if (!line) {
      index++;
      continue;
    }

    // Code blocks
    if (line.startsWith("```")) {
      const codeLines = [];
      index++;

      while (index < lines.length && !lines[index].trim().startsWith("```")) {
        codeLines.push(lines[index]);
        index++;
      }

      if (index < lines.length) {
        index++;
      }

      elements.push(
        <pre className="report-code-block" key={key++}>
          <code>{codeLines.join("\n")}</code>
        </pre>,
      );

      continue;
    }

    // Horizontal divider
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(line)) {
      elements.push(<hr className="report-divider" key={key++} />);

      index++;
      continue;
    }

    // Headings
    const headingMatch = line.match(/^(#{1,6})\s+(.+)$/);

    if (headingMatch) {
      const level = Math.min(headingMatch[1].length, 4);
      const HeadingTag = `h${level}`;

      elements.push(
        <HeadingTag
          className={`report-heading report-heading-${level}`}
          key={key++}
        >
          {renderInline(headingMatch[2])}
        </HeadingTag>,
      );

      index++;
      continue;
    }

    // Tables
    if (
      line.includes("|") &&
      index + 1 < lines.length &&
      isTableSeparator(lines[index + 1])
    ) {
      const headers = getTableCells(line);
      index += 2;

      const rows = [];

      while (
        index < lines.length &&
        lines[index].trim().includes("|") &&
        lines[index].trim() !== ""
      ) {
        rows.push(getTableCells(lines[index]));
        index++;
      }

      elements.push(
        <div className="report-table-wrapper" key={key++}>
          <table className="report-table">
            <thead>
              <tr>
                {headers.map((header, headerIndex) => (
                  <th key={headerIndex}>{renderInline(header)}</th>
                ))}
              </tr>
            </thead>

            <tbody>
              {rows.map((row, rowIndex) => (
                <tr key={rowIndex}>
                  {headers.map((_, cellIndex) => (
                    <td key={cellIndex}>
                      {renderInline(row[cellIndex] || "")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>,
      );

      continue;
    }

    // Unordered lists
    if (/^[-*+]\s+/.test(line)) {
      const items = [];

      while (index < lines.length && /^[-*+]\s+/.test(lines[index].trim())) {
        items.push(lines[index].trim().replace(/^[-*+]\s+/, ""));
        index++;
      }

      elements.push(
        <ul className="report-list" key={key++}>
          {items.map((item, itemIndex) => (
            <li key={itemIndex}>{renderInline(item)}</li>
          ))}
        </ul>,
      );

      continue;
    }

    // Ordered lists
    if (/^\d+[.)]\s+/.test(line)) {
      const items = [];

      while (index < lines.length && /^\d+[.)]\s+/.test(lines[index].trim())) {
        items.push(lines[index].trim().replace(/^\d+[.)]\s+/, ""));
        index++;
      }

      elements.push(
        <ol className="report-list report-ordered-list" key={key++}>
          {items.map((item, itemIndex) => (
            <li key={itemIndex}>{renderInline(item)}</li>
          ))}
        </ol>,
      );

      continue;
    }

    // Blockquotes
    if (line.startsWith(">")) {
      const quoteLines = [];

      while (index < lines.length && lines[index].trim().startsWith(">")) {
        quoteLines.push(lines[index].trim().replace(/^>\s?/, ""));
        index++;
      }

      elements.push(
        <blockquote className="report-blockquote" key={key++}>
          {quoteLines.map((quote, quoteIndex) => (
            <p key={quoteIndex}>{renderInline(quote)}</p>
          ))}
        </blockquote>,
      );

      continue;
    }

    // Normal paragraphs
    const paragraphLines = [line];
    index++;

    while (
      index < lines.length &&
      lines[index].trim() !== "" &&
      !/^(#{1,6})\s+/.test(lines[index].trim()) &&
      !/^[-*+]\s+/.test(lines[index].trim()) &&
      !/^\d+[.)]\s+/.test(lines[index].trim()) &&
      !/^(-{3,}|\*{3,}|_{3,})$/.test(lines[index].trim()) &&
      !lines[index].trim().startsWith("```") &&
      !lines[index].trim().startsWith(">")
    ) {
      const nextLine = lines[index].trim();

      if (
        nextLine.includes("|") &&
        index + 1 < lines.length &&
        isTableSeparator(lines[index + 1])
      ) {
        break;
      }

      paragraphLines.push(nextLine);
      index++;
    }

    elements.push(
      <p className="report-paragraph" key={key++}>
        {renderInline(paragraphLines.join(" "))}
      </p>,
    );
  }

  return <div className="research-markdown">{elements}</div>;
}

// ==========================================
// MAIN RESEARCH HISTORY COMPONENT
// ==========================================

function ResearchHistory() {
  const [recentResearch, setRecentResearch] = useState([]);
  const [history, setHistory] = useState([]);

  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [detailsLoading, setDetailsLoading] = useState(false);
  const [reportLoading, setReportLoading] = useState(false);

  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");

  const [showRecentResearch, setShowRecentResearch] = useState(false);
  const [showHistory, setShowHistory] = useState(false);

  const [skip, setSkip] = useState(0);
  const [total, setTotal] = useState(0);

  const [selectedDetails, setSelectedDetails] = useState(null);
  const [selectedReport, setSelectedReport] = useState(null);

  // ==========================================
  // AUTHENTICATION
  // ==========================================

  const getToken = () => localStorage.getItem("access_token");

  const getHeaders = () => ({
    Authorization: `Bearer ${getToken()}`,
  });

  // ==========================================
  // FETCH RECENT SUCCESSFUL REPORTS
  // ==========================================

  const fetchRecentResearch = useCallback(async () => {
    const token = getToken();

    if (!token) {
      setError("Please login to view your research reports.");
      setRecentResearch([]);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/api/research/recent`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to load recent research reports.",
        );
      }

      setRecentResearch(data.recent_research || []);
    } catch (err) {
      setError(err.message || "Unable to load recent research reports.");
    } finally {
      setLoading(false);
    }
  }, []);

  // ==========================================
  // FETCH COMPLETE RESEARCH HISTORY
  // ==========================================

  const fetchHistory = async (newSkip = 0, append = false) => {
    const token = getToken();

    if (!token) {
      setActionError("Please login first.");
      return;
    }

    setHistoryLoading(true);
    setActionError("");

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/research/history?skip=${newSkip}&limit=${HISTORY_LIMIT}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load research history.");
      }

      setHistory((previous) =>
        append ? [...previous, ...(data.history || [])] : data.history || [],
      );

      setTotal(data.total || 0);
      setSkip(newSkip);
    } catch (err) {
      setActionError(err.message || "Unable to load research history.");
    } finally {
      setHistoryLoading(false);
    }
  };

  // ==========================================
  // INITIAL LOAD
  // ==========================================

  useEffect(() => {
    const timer = setTimeout(() => {
      void fetchRecentResearch();
    }, 0);

    return () => clearTimeout(timer);
  }, [fetchRecentResearch]);

  // ==========================================
  // VIEW TASK DETAILS
  // ==========================================

  const viewDetails = async (taskId) => {
    setDetailsLoading(true);
    setActionError("");
    setSelectedDetails(null);
    setSelectedReport(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/research/history/${taskId}`,
        {
          headers: getHeaders(),
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load task details.");
      }

      setSelectedDetails(data);
    } catch (err) {
      setActionError(err.message || "Unable to load task details.");
    } finally {
      setDetailsLoading(false);
    }
  };

  // ==========================================
  // VIEW LATEST SUCCESSFUL REPORT
  // ==========================================

  const viewReport = async (stockSymbol) => {
    setReportLoading(true);
    setActionError("");
    setSelectedReport(null);
    setSelectedDetails(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/research/reports/${encodeURIComponent(stockSymbol)}`,
        {
          headers: getHeaders(),
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load research report.");
      }

      setSelectedReport(data);
    } catch (err) {
      setActionError(err.message || "Unable to load research report.");
    } finally {
      setReportLoading(false);
    }
  };

  // ==========================================
  // DATE FORMAT
  // ==========================================

  const formatDate = (date) => {
    if (!date) return "N/A";

    const parsedDate = new Date(date);

    if (Number.isNaN(parsedDate.getTime())) {
      return "N/A";
    }

    return parsedDate.toLocaleString("en-IN");
  };

  // ==========================================
  // STATUS CLASS
  // ==========================================

  const getStatusClass = (status) => {
    if (status === "completed") return "status-completed";
    if (status === "failed") return "status-failed";

    return "status-pending";
  };

  // ==========================================
  // REFRESH
  // ==========================================

  const handleRefresh = () => {
    void fetchRecentResearch();

    if (showHistory) {
      void fetchHistory(0);
    }
  };

  // ==========================================
  // UI
  // ==========================================

  return (
    <section className="research-history-container">
      {/* HEADER */}

      <div className="research-history-header">
        <div>
          <h2>Research History</h2>
          <p>View your recent successful reports and previous research.</p>
        </div>

        <button
          type="button"
          className="research-refresh-button"
          onClick={handleRefresh}
        >
          ↻ Refresh
        </button>
      </div>

      {error && <p className="research-error">{error}</p>}

      {/* RECENT RESEARCH REPORTS */}

      <div className="recent-research-section">
        <button
          type="button"
          className="recent-research-toggle"
          onClick={() => setShowRecentResearch((previous) => !previous)}
          aria-expanded={showRecentResearch}
        >
          <span>📊 Recent Research Reports ({recentResearch.length})</span>

          <span>{showRecentResearch ? "▲" : "▼"}</span>
        </button>

        {showRecentResearch && (
          <div className="recent-research-content">
            {loading ? (
              <p className="research-message">
                Loading recent research reports...
              </p>
            ) : recentResearch.length === 0 ? (
              <p className="research-message">
                No successfully generated reports found.
              </p>
            ) : (
              <div className="recent-research-grid">
                {recentResearch.map((item) => (
                  <div
                    className="recent-research-card"
                    key={`${item.stock_symbol}-${item.market}`}
                  >
                    <h3>{item.company_name}</h3>

                    <p className="research-symbol">
                      {item.stock_symbol} · {item.market?.toUpperCase()}
                    </p>

                    <p className="research-date">
                      {formatDate(item.research_date)}
                    </p>

                    <span className="research-status status-completed">
                      ● Report Generated
                    </span>

                    <div className="research-card-buttons">
                      <button
                        type="button"
                        className="research-details-button"
                        onClick={() => viewDetails(item.task_id)}
                      >
                        View Details
                      </button>

                      <button
                        type="button"
                        className="research-report-button"
                        onClick={() => viewReport(item.stock_symbol)}
                      >
                        View Report
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* COMPLETE RESEARCH HISTORY */}

      <div className="complete-history-section">
        <button
          type="button"
          className="complete-history-toggle"
          onClick={() => {
            const nextShow = !showHistory;

            setShowHistory(nextShow);

            if (nextShow) {
              void fetchHistory(0);
            }
          }}
          aria-expanded={showHistory}
        >
          <span>📚 Complete Research History ({total})</span>

          <span>{showHistory ? "▲" : "▼"}</span>
        </button>

        {showHistory && (
          <div className="complete-research-history">
            {history.map((item) => (
              <div className="research-history-item" key={item.task_id}>
                <div className="research-history-info">
                  <strong>{item.company_name}</strong>

                  <p className="research-symbol">
                    {item.stock_symbol} · {item.market?.toUpperCase()}
                  </p>

                  <small className="research-date">
                    {formatDate(item.research_date)}
                  </small>
                </div>

                <div className="research-history-actions">
                  <span
                    className={`research-status ${getStatusClass(item.status)}`}
                  >
                    {item.status}
                  </span>

                  <button
                    type="button"
                    className="research-details-button"
                    onClick={() => viewDetails(item.task_id)}
                  >
                    Details
                  </button>

                  {item.status === "completed" && (
                    <button
                      type="button"
                      className="research-report-button"
                      onClick={() => viewReport(item.stock_symbol)}
                    >
                      Report
                    </button>
                  )}
                </div>
              </div>
            ))}

            {historyLoading && (
              <p className="research-message">Loading history...</p>
            )}

            {!historyLoading && history.length === 0 && (
              <p className="research-message">No research history available.</p>
            )}

            {history.length < total && (
              <button
                type="button"
                className="research-load-more"
                disabled={historyLoading}
                onClick={() => void fetchHistory(skip + HISTORY_LIMIT, true)}
              >
                {historyLoading ? "Loading..." : "Load More"}
              </button>
            )}
          </div>
        )}
      </div>

      {/* ERRORS */}

      {actionError && <p className="research-error">{actionError}</p>}

      {/* TASK DETAILS */}

      {detailsLoading && (
        <p className="research-message">Loading task details...</p>
      )}

      {selectedDetails && (
        <div className="research-result-panel">
          <div className="research-panel-header">
            <h3>Research Task Details</h3>

            <button
              type="button"
              onClick={() => setSelectedDetails(null)}
              className="research-close-button"
              aria-label="Close task details"
            >
              ✕
            </button>
          </div>

          <div className="research-meta-grid">
            <p>
              <strong>Company:</strong> {selectedDetails.company_name}
            </p>

            <p>
              <strong>Symbol:</strong> {selectedDetails.stock_symbol}
            </p>

            <p>
              <strong>Market:</strong> {selectedDetails.market}
            </p>

            <p>
              <strong>Status:</strong> {selectedDetails.status}
            </p>

            <p>
              <strong>Research Date:</strong>{" "}
              {formatDate(selectedDetails.research_date)}
            </p>
          </div>
        </div>
      )}

      {/* PREVIOUS RESEARCH REPORT */}

      {reportLoading && (
        <p className="research-message">Loading research report...</p>
      )}

      {selectedReport && (
        <div className="research-result-panel research-report-panel">
          <div className="research-panel-header">
            <div>
              <span className="report-label">AI STOCK RESEARCH</span>

              <h3>Research Report</h3>
            </div>

            <button
              type="button"
              onClick={() => setSelectedReport(null)}
              className="research-close-button"
              aria-label="Close research report"
            >
              ✕
            </button>
          </div>

          <div className="research-meta-grid">
            <p>
              <strong>Company:</strong> {selectedReport.company_name}
            </p>

            <p>
              <strong>Symbol:</strong> {selectedReport.stock_symbol}
            </p>

            <p>
              <strong>Market:</strong> {selectedReport.market}
            </p>

            <p>
              <strong>Status:</strong>{" "}
              <span className="report-status">{selectedReport.status}</span>
            </p>

            <p>
              <strong>Research Date:</strong>{" "}
              {formatDate(selectedReport.research_date)}
            </p>
          </div>

          <div className="research-report-content">
            {selectedReport.report?.markdown_content ? (
              <MarkdownReport
                content={selectedReport.report.markdown_content}
              />
            ) : selectedReport.report?.report_json ? (
              <pre className="research-json-content">
                {JSON.stringify(selectedReport.report.report_json, null, 2)}
              </pre>
            ) : (
              <p className="research-message">No report content available.</p>
            )}
          </div>
        </div>
      )}
    </section>
  );
}

export default ResearchHistory;
