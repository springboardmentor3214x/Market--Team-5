import { useEffect, useState } from "react";
import "./NewsAgent.css";
import { getStockNews } from "./newsService";

function NewsAgent({ company, onBack }) {
  const [news, setNews] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Determine market from selected company
  const market = company?.exchange?.toLowerCase().includes("india")
    ? "india"
    : "us";

  useEffect(() => {
    if (!company?.symbol) return;

    const fetchNews = async () => {
      setLoading(true);
      setError("");
      setNews(null);

      try {
        const data = await getStockNews(company.symbol, market);
        setNews(data);
      } catch (err) {
        setError(err.message || "Unable to fetch stock news.");
      } finally {
        setLoading(false);
      }
    };

    fetchNews();
  }, [company?.symbol, market]);

  const analysis = news?.ai_analysis;

  return (
    <div className="news-agent-container">
      <div className="news-agent-header">
        <button onClick={onBack}>← Back to Company Details</button>

        <div>
          <h2>News & Sentiment Analysis</h2>
          <p>
            {company?.name} ({company?.symbol})
          </p>
          <p>Market: {market.toUpperCase()}</p>
        </div>
      </div>

      {loading && <p>Fetching latest news and analyzing sentiment...</p>}

      {error && <p className="news-agent-error">{error}</p>}

      {!loading && news && (
        <>
          <div className="news-agent-section">
            <h3>News Overview</h3>

            <p>Company: {company?.name}</p>

            <p>Articles found: {news.article_count ?? 0}</p>

            <p>Status: {news.status || "Available"}</p>

            {news.message && <p>{news.message}</p>}
          </div>

          {analysis && (
            <div className="news-agent-section">
              <h3>AI Sentiment Analysis</h3>

              <p>
                <strong>Overall Sentiment:</strong>{" "}
                {analysis.overall_sentiment || "Unavailable"}
              </p>

              <h4>Summary</h4>
              <p>{analysis.summary || "No summary available."}</p>

              <h4>Key Events</h4>
              {analysis.key_events?.length > 0 ? (
                <ul>
                  {analysis.key_events.map((event, index) => (
                    <li key={index}>{event}</li>
                  ))}
                </ul>
              ) : (
                <p>No key events identified.</p>
              )}

              <h4>Possible Impact</h4>
              <p>
                {analysis.possible_impact || "No impact assessment available."}
              </p>

              <h4>Uncertainties</h4>
              {analysis.uncertainties?.length > 0 ? (
                <ul>
                  {analysis.uncertainties.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              ) : (
                <p>No additional uncertainties reported.</p>
              )}

              <h4>Article Assessments</h4>
              {analysis.article_assessments?.length > 0 ? (
                <ul>
                  {analysis.article_assessments.map((item, index) => (
                    <li key={index}>
                      <strong>{item.title || `Article ${index + 1}`}</strong>
                      <p>{item.assessment || item.summary || ""}</p>
                    </li>
                  ))}
                </ul>
              ) : (
                <p>No individual article assessments available.</p>
              )}
            </div>
          )}

          {!analysis && news.article_count > 0 && (
            <div className="news-agent-section">
              <p>
                News articles were retrieved, but AI analysis is currently
                unavailable.
              </p>
            </div>
          )}

          <div className="news-agent-section">
            <h3>Latest News Articles</h3>

            {news.articles?.length > 0 ? (
              news.articles.map((article, index) => (
                <div className="news-article-card" key={article.url || index}>
                  <h4>{article.title || "Untitled article"}</h4>

                  <p>
                    {article.description ||
                      article.snippet ||
                      "No description available."}
                  </p>

                  <p>
                    <strong>Source:</strong> {article.source || "Unknown"}
                  </p>

                  {article.published_at && (
                    <p>
                      <strong>Published:</strong> {article.published_at}
                    </p>
                  )}

                  {article.url && (
                    <a
                      href={article.url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Read Full Article →
                    </a>
                  )}
                </div>
              ))
            ) : (
              <p>No news articles are currently available.</p>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default NewsAgent;
