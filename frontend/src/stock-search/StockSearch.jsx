
// import React, { useState, useEffect } from 'react';
// import './StockSearch.css';

// import HistoricalData from './HistoricalData';
// import RiskAnalysis from './RiskAnalysis';
// import TechnicalAnalysis from './TechnicalAnalysis';
// import NewsAgent from "../../news-agent/NewsAgent";
// import FundamentalAnalysis from './FundamentalAnalysis';
// import SupervisorResearch from "../supervisor-agent/SupervisorResearch";

// function StockSearch() {
  
//   const [query, setQuery] = useState('');
//   const [results, setResults] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState('');

//   const [selectedCompany, setSelectedCompany] = useState(null);
//   // Watchlist states
// const [watchlist, setWatchlist] = useState([]);
// const [watchlistMessage, setWatchlistMessage] = useState('');

//   // Page navigation
//   const [showRiskAnalysis, setShowRiskAnalysis] = useState(false);
//   const [showTechnicalAnalysis, setShowTechnicalAnalysis] = useState(false);
//   const [showNewsAnalysis, setShowNewsAnalysis] = useState(false);
//   const [showFundamentalAnalysis, setShowFundamentalAnalysis] = useState(false);
//   const [showSupervisorResearch, setShowSupervisorResearch] = useState(false);

//   // Historical data states
//   const [historicalData, setHistoricalData] = useState([]);
//   const [historyLoading, setHistoryLoading] = useState(false);
//   const [historyError, setHistoryError] = useState('');
//   const [period, setPeriod] = useState('6mo');

//   // Financial information states
//   const [financialData, setFinancialData] = useState(null);
//   const [financialLoading, setFinancialLoading] = useState(false);
//   const [financialError, setFinancialError] = useState('');

//   const getYahooTicker = (company) => {
//     const symbol = company.symbol;

//     if (
//       company.region === 'India/Bombay' &&
//       symbol.endsWith('.BSE')
//     ) {
//       return symbol.replace('.BSE', '.NS');
//     }

//     if (company.region === 'United States') {
//       return symbol;
//     }

//     return null;
//   };

//   // Search companies
//   const handleSearch = async (e) => {
//     e.preventDefault();

//     if (!query.trim()) {
//       setError('Please enter a company name or ticker symbol.');
//       setResults([]);
//       return;
//     }

//     setLoading(true);
//     setError('');
//     setResults([]);

//     setSelectedCompany(null);
//     setShowRiskAnalysis(false);
//     setShowTechnicalAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(false);

//     try {
//       const response = await fetch(
//         `http://127.0.0.1:8000/companies/search?q=${encodeURIComponent(query.trim())}`
//       );

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(data.detail || 'Unable to search companies.');
//       }

//       if (!data.success || !data.results || data.results.length === 0) {
//         setError('No matching companies found.');
//         return;
//       }

//       const supportedResults = data.results.filter(
//         (company) => getYahooTicker(company) !== null
//       );

//       if (supportedResults.length === 0) {
//         setError('No supported exchange listings found.');
//         return;
//       }

//       setResults(supportedResults);
//     } catch (err) {
//       setError(err.message || 'Unable to connect to backend.');
//     } finally {
//       setLoading(false);
//     }
//   };

//   // Select a company
//   const handleCompanySelect = async (company) => {
//     const yahooTicker = getYahooTicker(company);

//     if (!yahooTicker) return;

//     const selected = {
//       name: company.name,
//       symbol: company.symbol,
//       yahooTicker,
//       exchange:
//         company.region === 'India/Bombay'
//           ? 'India - NSE'
//           : company.region,
//       currency: company.currency
//     };

//     setSelectedCompany(selected);

//     setShowRiskAnalysis(false);
//     setShowTechnicalAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(false);

//     setHistoricalData([]);
//     setHistoryError('');
//     setHistoryLoading(true);

//     setFinancialData(null);
//     setFinancialError('');
//     setFinancialLoading(true);

//     // Fetch historical data
//     try {
//       const response = await fetch(
//         `http://127.0.0.1:8000/historical/${encodeURIComponent(company.symbol)}?period=${period}`
//       );

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(
//           data.detail || 'Unable to retrieve historical data.'
//         );
//       }

//       setHistoricalData(data.data || []);
//     } catch (err) {
//       setHistoryError(
//         err.message || 'Unable to retrieve historical data.'
//       );
//     } finally {
//       setHistoryLoading(false);
//     }

//     // Existing delay before financial information request
//     await new Promise((resolve) => setTimeout(resolve, 15000));

//     // Fetch financial information
//     try {
//       const response = await fetch(
//         `http://127.0.0.1:8000/financials/${encodeURIComponent(company.symbol)}`
//       );

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(
//           data.detail || 'Unable to retrieve financial information.'
//         );
//       }

//       setFinancialData(data);
//     } catch (err) {
//       setFinancialError(
//         err.message || 'Unable to retrieve financial information.'
//       );
//     } finally {
//       setFinancialLoading(false);
//     }
//   };

//   // Change historical period
//   const handlePeriodChange = async (newPeriod) => {
//     setPeriod(newPeriod);

//     if (!selectedCompany) return;

//     setHistoryLoading(true);
//     setHistoricalData([]);
//     setHistoryError('');

//     try {
//       const response = await fetch(
//         `http://127.0.0.1:8000/historical/${encodeURIComponent(selectedCompany.symbol)}?period=${newPeriod}`
//       );

//       const data = await response.json();

//       if (!response.ok) {
//         throw new Error(
//           data.detail || 'Unable to retrieve historical data.'
//         );
//       }

//       setHistoricalData(data.data || []);
//     } catch (err) {
//       setHistoryError(
//         err.message || 'Unable to retrieve historical data.'
//       );
//     } finally {
//       setHistoryLoading(false);
//     }
//   };

//   // Navigation
//   const handleOpenRiskAnalysis = () => {
//     setShowTechnicalAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(false);
//     setShowRiskAnalysis(true);
//   };

//   const handleRiskBack = () => {
//     setShowRiskAnalysis(false);
//   };

//   const handleOpenTechnicalAnalysis = () => {
//     setShowRiskAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(false);
//     setShowTechnicalAnalysis(true);
//   };

//   const handleTechnicalBack = () => {
//     setShowTechnicalAnalysis(false);
//   };

//   const handleOpenNewsAnalysis = () => {
//     setShowRiskAnalysis(false);
//     setShowTechnicalAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(false);
//     setShowNewsAnalysis(true);
//   };

//   const handleNewsBack = () => {
//     setShowNewsAnalysis(false);
//   };

//   // Fundamental Analysis navigation
//   const handleOpenFundamentalAnalysis = () => {
//     setShowRiskAnalysis(false);
//     setShowTechnicalAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowSupervisorResearch(false);
//     setShowFundamentalAnalysis(true);
//   };

//   const handleFundamentalBack = () => {
//     setShowFundamentalAnalysis(false);
//   };

//   // Supervisor Research navigation
//   const handleOpenSupervisorResearch = () => {
//     setShowRiskAnalysis(false);
//     setShowTechnicalAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(true);
//   };

//   const handleSupervisorBack = () => {
//     setShowSupervisorResearch(false);
//   };

//   const handleBack = () => {
//     setSelectedCompany(null);
//     setShowRiskAnalysis(false);
//     setShowTechnicalAnalysis(false);
//     setShowNewsAnalysis(false);
//     setShowFundamentalAnalysis(false);
//     setShowSupervisorResearch(false);
//   };

//   // Risk Analysis page
//   if (selectedCompany && showRiskAnalysis) {
//     return (
//       <RiskAnalysis
//         company={selectedCompany}
//         period={period}
//         onBack={handleRiskBack}
//       />
//     );
//   }

//   // Technical Analysis page
//   if (selectedCompany && showTechnicalAnalysis) {
//     return (
//       <TechnicalAnalysis
//         company={selectedCompany}
//         period={period}
//         onBack={handleTechnicalBack}
//       />
//     );
//   }

//   // News Analysis page
//   if (selectedCompany && showNewsAnalysis) {
//     return (
//       <NewsAgent
//         company={selectedCompany}
//         onBack={handleNewsBack}
//       />
//     );
//   }

//   // Fundamental Analysis page
//   if (selectedCompany && showFundamentalAnalysis) {
//     return (
//       <FundamentalAnalysis
//         company={selectedCompany}
//         onBack={handleFundamentalBack}
//       />
//     );
//   }

//   // Supervisor Research page
//   if (selectedCompany && showSupervisorResearch) {
//     return (
//       <SupervisorResearch
//         company={selectedCompany}
//         onBack={handleSupervisorBack}
//       />
//     );
//   }

//   // Company Details page
//   if (selectedCompany) {
//     return (
//       <HistoricalData
//         company={selectedCompany}
//         period={period}
//         onPeriodChange={handlePeriodChange}
//         historicalData={historicalData}
//         loading={historyLoading}
//         error={historyError}
//         financialData={financialData}
//         financialLoading={financialLoading}
//         financialError={financialError}
//         onBack={handleBack}
//         onRiskAnalysis={handleOpenRiskAnalysis}
//         onTechnicalAnalysis={handleOpenTechnicalAnalysis}
//         onNewsAnalysis={handleOpenNewsAnalysis}
//         onFundamentalAnalysis={handleOpenFundamentalAnalysis}
//         onSupervisorResearch={handleOpenSupervisorResearch}
//       />
//     );
//   }

//   // Company Search page
//   return (
//     <div className="stock-search-container">
//       <h2>Search Stocks</h2>

//       <p className="stock-search-description">
//         Search for companies using their name or ticker symbol.
//       </p>

//       <form onSubmit={handleSearch} className="stock-search-form">
//         <input
//           type="text"
//           value={query}
//           onChange={(e) => setQuery(e.target.value)}
//           placeholder="Example: INFY or Infosys"
//         />

//         <button type="submit" disabled={loading}>
//           {loading ? 'Searching...' : 'Search'}
//         </button>
//       </form>

//       {error && (
//         <p className="stock-search-error">{error}</p>
//       )}

//       {results.length > 0 && (
//         <div className="stock-results">
//           <h3>Search Results</h3>

//           {results.map((company, index) => (
//             <div
//               className="stock-result-card"
//               key={`${company.symbol}-${index}`}
//               onClick={() => handleCompanySelect(company)}
//               role="button"
//               tabIndex={0}
//               onKeyDown={(e) => {
//                 if (e.key === 'Enter' || e.key === ' ') {
//                   e.preventDefault();
//                   handleCompanySelect(company);
//                 }
//               }}
//             >
//               <div>
//                 <h3>{company.name}</h3>
//                 <p>Symbol: {company.symbol}</p>
//               </div>

//               <div className="stock-result-details">
//                 <p>Exchange / Region: {company.region}</p>
//                 <p>Currency: {company.currency}</p>
//                 <p>Type: {company.type}</p>
//               </div>

//               <p>
//                 Click to view historical and financial data →
//               </p>
//             </div>
//           ))}
//         </div>
//       )}
//     </div>
//   );
// }

// export default StockSearch;


import React, { useState, useEffect } from 'react';
import './StockSearch.css';

import HistoricalData from './HistoricalData';
import RiskAnalysis from './RiskAnalysis';
import TechnicalAnalysis from './TechnicalAnalysis';
import NewsAgent from '../../news-agent/NewsAgent';
import FundamentalAnalysis from './FundamentalAnalysis';
import SupervisorResearch from '../supervisor-agent/SupervisorResearch';

import ResearchHistory from './ResearchHistory';
const API_BASE_URL = 'http://127.0.0.1:8000';

function StockSearch() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const [selectedCompany, setSelectedCompany] = useState(null);

  // Watchlist states
  const [watchlist, setWatchlist] = useState([]);
  const [showWatchlist, setShowWatchlist] = useState(false);
  const [watchlistLoading, setWatchlistLoading] = useState(false);
  const [watchlistMessage, setWatchlistMessage] = useState('');
  const [watchlistActionId, setWatchlistActionId] = useState(null);

  // Navigation states
  const [showRiskAnalysis, setShowRiskAnalysis] = useState(false);
  const [showTechnicalAnalysis, setShowTechnicalAnalysis] = useState(false);
  const [showNewsAnalysis, setShowNewsAnalysis] = useState(false);
  const [showFundamentalAnalysis, setShowFundamentalAnalysis] = useState(false);
  const [showSupervisorResearch, setShowSupervisorResearch] = useState(false);

  // Historical data states
  const [historicalData, setHistoricalData] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState('');
  const [period, setPeriod] = useState('6mo');

  // Financial information states
  const [financialData, setFinancialData] = useState(null);
  const [financialLoading, setFinancialLoading] = useState(false);
  const [financialError, setFinancialError] = useState('');

  // ==========================================
  // AUTHENTICATION
  // ==========================================

  const getToken = () => localStorage.getItem('access_token');

  // ==========================================
  // STOCK HELPERS
  // ==========================================

  const getYahooTicker = (company) => {
    const symbol = company.symbol;

    if (
      company.region === 'India/Bombay' &&
      symbol.endsWith('.BSE')
    ) {
      return symbol.replace('.BSE', '.NS');
    }

    if (company.region === 'United States') {
      return symbol;
    }

    return null;
  };

  const getMarket = (company) => {
    return company.region === 'India/Bombay' ? 'india' : 'us';
  };

  const isInWatchlist = (company) => {
    const market = getMarket(company);

    return watchlist.some(
      (stock) =>
        stock.symbol.toUpperCase() === company.symbol.toUpperCase() &&
        stock.market.toLowerCase() === market
    );
  };

  // ==========================================
  // FETCH WATCHLIST
  // ==========================================

  const fetchWatchlist = async () => {
    const token = getToken();

    if (!token) {
      setWatchlist([]);
      return;
    }

    setWatchlistLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/watchlist/`, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      });

      const data = await response.json();
  
console.log("API PERIOD:", data.period);
console.log("API TOTAL RECORDS:", data.total_records);
console.log("API DATA LENGTH:", data.data?.length);
console.log("FIRST DATE:", data.data?.[0]?.Date);
console.log("LAST DATE:", data.data?.[data.data.length - 1]?.Date);

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to load watchlist.');
      }

      setWatchlist(data.watchlist || []);
    } catch (err) {
      console.error('Watchlist error:', err);
      setWatchlistMessage(err.message);
    } finally {
      setWatchlistLoading(false);
    }
  };

  useEffect(() => {
    fetchWatchlist();
  }, []);

  // ==========================================
  // ADD TO WATCHLIST
  // ==========================================

  const addToWatchlist = async (company) => {
    const token = getToken();

    if (!token) {
      setWatchlistMessage('Please login first.');
      return;
    }

    const market = getMarket(company);
    const actionId = `${company.symbol}-${market}`;

    if (watchlistActionId) return;

    setWatchlistActionId(actionId);
    setWatchlistMessage('');

    try {
      const response = await fetch(`${API_BASE_URL}/api/watchlist/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          company_name: company.name,
          symbol: company.symbol,
          market
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to add stock.');
      }

      await fetchWatchlist();

      setWatchlistMessage(`${company.name} added to watchlist.`);
    } catch (err) {
      setWatchlistMessage(err.message);
    } finally {
      setWatchlistActionId(null);
    }
  };

  // ==========================================
  // REMOVE FROM WATCHLIST
  // ==========================================

  const removeFromWatchlist = async (stock) => {
    const token = getToken();

    if (!token) {
      setWatchlistMessage('Please login first.');
      return;
    }

    if (watchlistActionId) return;

    setWatchlistActionId(`${stock.symbol}-${stock.market}`);
    setWatchlistMessage('');

    try {
      const response = await fetch(
        `${API_BASE_URL}/api/watchlist/${stock.id}`,
        {
          method: 'DELETE',
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to remove stock.');
      }

      setWatchlist((previous) =>
        previous.filter((item) => item.id !== stock.id)
      );

      setWatchlistMessage(
        `${stock.company_name} removed from watchlist.`
      );
    } catch (err) {
      setWatchlistMessage(err.message);
      await fetchWatchlist();
    } finally {
      setWatchlistActionId(null);
    }
  };

  // ==========================================
  // WATCHLIST STAR BUTTON
  // ==========================================

  const handleWatchlistToggle = (e, company) => {
    e.stopPropagation();

    const existingStock = watchlist.find(
      (stock) =>
        stock.symbol.toUpperCase() === company.symbol.toUpperCase() &&
        stock.market.toLowerCase() === getMarket(company)
    );

    if (existingStock) {
      removeFromWatchlist(existingStock);
    } else {
      addToWatchlist(company);
    }
  };

  // ==========================================
  // SEARCH COMPANIES
  // ==========================================

  const handleSearch = async (e) => {
    e.preventDefault();

    if (!query.trim()) {
      setError('Please enter a company name or ticker symbol.');
      setResults([]);
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);

    setSelectedCompany(null);

    try {
      const response = await fetch(
        `${API_BASE_URL}/companies/search?q=${encodeURIComponent(query.trim())}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to search companies.');
      }

      if (!data.success || !data.results || data.results.length === 0) {
        setError('No matching companies found.');
        return;
      }

      const supportedResults = data.results.filter(
        (company) => getYahooTicker(company) !== null
      );

      if (supportedResults.length === 0) {
        setError('No supported exchange listings found.');
        return;
      }

      setResults(supportedResults);
    } catch (err) {
      setError(err.message || 'Unable to connect to backend.');
    } finally {
      setLoading(false);
    }
  };

  // ==========================================
  // SELECT COMPANY AND LOAD DETAILS
  // ==========================================

  const handleCompanySelect = async (company) => {
    const yahooTicker = getYahooTicker(company);
    console.log("COMPANY NAME:", company.name);
console.log("COMPANY SYMBOL:", company.symbol);
console.log("YAHOO TICKER:", yahooTicker);
console.log("SELECTED PERIOD:", period);

    if (!yahooTicker) {
      setError('This stock does not have a supported exchange listing.');
      return;
    }

    const selected = {
      name: company.name,
      symbol: company.symbol,
      yahooTicker,
      exchange:
        company.region === 'India/Bombay'
          ? 'India - NSE'
          : company.region,
      currency: company.currency
    };

    setSelectedCompany(selected);

    setShowRiskAnalysis(false);
    setShowTechnicalAnalysis(false);
    setShowNewsAnalysis(false);
    setShowFundamentalAnalysis(false);
    setShowSupervisorResearch(false);

    setHistoricalData([]);
    setHistoryError('');
    setHistoryLoading(true);

    setFinancialData(null);
    setFinancialError('');
    setFinancialLoading(true);

    // Load historical data
    try {
      const response = await fetch(
        // `${API_BASE_URL}/historical/${encodeURIComponent(company.symbol)}?period=${period}`
        `${API_BASE_URL}/historical/${encodeURIComponent(yahooTicker)}?period=${period}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to retrieve historical data.');
      }

      setHistoricalData(data.data || []);
    } catch (err) {
      setHistoryError(err.message || 'Unable to retrieve historical data.');
    } finally {
      setHistoryLoading(false);
    }

    // Preserve existing delay before financial request
    await new Promise((resolve) => setTimeout(resolve, 7000));

    // Load financial information
    try {
      const response = await fetch(
        // `${API_BASE_URL}/financials/${encodeURIComponent(company.yahooTicker)}`
  `${API_BASE_URL}/financials/${encodeURIComponent(yahooTicker)}`

      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to retrieve financial information.');
      }

      setFinancialData(data);
    } catch (err) {
      setFinancialError(
        err.message || 'Unable to retrieve financial information.'
      );
    } finally {
      setFinancialLoading(false);
    }
  };

  // ==========================================
  // OPEN STOCK DIRECTLY FROM WATCHLIST
  // ==========================================

  const handleWatchlistStockClick = async (stock) => {
    setLoading(true);
    setError('');
    setWatchlistMessage('');

    try {
      // Search using the saved company's name
      const response = await fetch(
        `${API_BASE_URL}/companies/search?q=${encodeURIComponent(stock.company_name)}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to find this stock.');
      }

      const matchingCompany = (data.results || []).find(
        (company) =>
          company.symbol.toUpperCase() === stock.symbol.toUpperCase()
      );

      if (!matchingCompany) {
        throw new Error(
          `Could not find ${stock.company_name} in company search.`
        );
      }

      // Close search results and open selected stock
      setResults([]);
      setQuery('');

      await handleCompanySelect(matchingCompany);
    } catch (err) {
      setError(err.message || 'Unable to open this stock.');
    } finally {
      setLoading(false);
    }
  };

  // ==========================================
  // CHANGE HISTORICAL PERIOD
  // ==========================================

  const handlePeriodChange = async (newPeriod) => {
    setPeriod(newPeriod);

    if (!selectedCompany) return;

    setHistoryLoading(true);
    setHistoricalData([]);
    setHistoryError('');

    try {
      const response = await fetch(
        // `${API_BASE_URL}/historical/${encodeURIComponent(selectedCompany.symbol)}?period=${newPeriod}`
        `${API_BASE_URL}/historical/${encodeURIComponent(selectedCompany.yahooTicker)}?period=${newPeriod}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to retrieve historical data.');
      }

      setHistoricalData(data.data || []);
    } catch (err) {
      setHistoryError(err.message || 'Unable to retrieve historical data.');
    } finally {
      setHistoryLoading(false);
    }
  };

  // ==========================================
  // NAVIGATION FUNCTIONS
  // ==========================================

  const handleOpenRiskAnalysis = () => {
    setShowTechnicalAnalysis(false);
    setShowNewsAnalysis(false);
    setShowFundamentalAnalysis(false);
    setShowSupervisorResearch(false);
    setShowRiskAnalysis(true);
  };

  const handleRiskBack = () => setShowRiskAnalysis(false);

  const handleOpenTechnicalAnalysis = () => {
    setShowRiskAnalysis(false);
    setShowNewsAnalysis(false);
    setShowFundamentalAnalysis(false);
    setShowSupervisorResearch(false);
    setShowTechnicalAnalysis(true);
  };

  const handleTechnicalBack = () => setShowTechnicalAnalysis(false);

  const handleOpenNewsAnalysis = () => {
    setShowRiskAnalysis(false);
    setShowTechnicalAnalysis(false);
    setShowFundamentalAnalysis(false);
    setShowSupervisorResearch(false);
    setShowNewsAnalysis(true);
  };

  const handleNewsBack = () => setShowNewsAnalysis(false);

  const handleOpenFundamentalAnalysis = () => {
    setShowRiskAnalysis(false);
    setShowTechnicalAnalysis(false);
    setShowNewsAnalysis(false);
    setShowSupervisorResearch(false);
    setShowFundamentalAnalysis(true);
  };

  const handleFundamentalBack = () => setShowFundamentalAnalysis(false);

  const handleOpenSupervisorResearch = () => {
    setShowRiskAnalysis(false);
    setShowTechnicalAnalysis(false);
    setShowNewsAnalysis(false);
    setShowFundamentalAnalysis(false);
    setShowSupervisorResearch(true);
  };

  const handleSupervisorBack = () => setShowSupervisorResearch(false);

  const handleBack = () => {
    setSelectedCompany(null);
    setShowRiskAnalysis(false);
    setShowTechnicalAnalysis(false);
    setShowNewsAnalysis(false);
    setShowFundamentalAnalysis(false);
    setShowSupervisorResearch(false);
  };

  // ==========================================
  // ANALYSIS PAGES
  // ==========================================

  if (selectedCompany && showRiskAnalysis) {
    return (
      <RiskAnalysis
        company={selectedCompany}
        period={period}
        onBack={handleRiskBack}
      />
    );
  }

  if (selectedCompany && showTechnicalAnalysis) {
    return (
      <TechnicalAnalysis
        company={selectedCompany}
        period={period}
        onBack={handleTechnicalBack}
      />
    );
  }

  if (selectedCompany && showNewsAnalysis) {
    return (
      <NewsAgent
        company={selectedCompany}
        onBack={handleNewsBack}
      />
    );
  }

  if (selectedCompany && showFundamentalAnalysis) {
    return (
      <FundamentalAnalysis
        company={selectedCompany}
        onBack={handleFundamentalBack}
      />
    );
  }

  if (selectedCompany && showSupervisorResearch) {
    return (
      <SupervisorResearch
        company={selectedCompany}
        onBack={handleSupervisorBack}
      />
    );
  }

  // ==========================================
  // COMPANY DETAILS PAGE
  // ==========================================

  if (selectedCompany) {
    return (
      <HistoricalData
        company={selectedCompany}
        period={period}
        onPeriodChange={handlePeriodChange}
        historicalData={historicalData}
        loading={historyLoading}
        error={historyError}
        financialData={financialData}
        financialLoading={financialLoading}
        financialError={financialError}
        onBack={handleBack}
        onRiskAnalysis={handleOpenRiskAnalysis}
        onTechnicalAnalysis={handleOpenTechnicalAnalysis}
        onNewsAnalysis={handleOpenNewsAnalysis}
        onFundamentalAnalysis={handleOpenFundamentalAnalysis}
        onSupervisorResearch={handleOpenSupervisorResearch}
      />
    );
  }

  // ==========================================
  // SEARCH PAGE
  // ==========================================

  return (
    <div className="stock-search-container">
        <ResearchHistory />

      {/* MY WATCHLIST */}

      <div className="my-watchlist-section">

        <button
          type="button"
          className="watchlist-toggle"
          onClick={() => setShowWatchlist(!showWatchlist)}
        >
          <span>⭐ My Watchlist ({watchlist.length})</span>
          <span>{showWatchlist ? '▲' : '▼'}</span>
        </button>

        {showWatchlist && (
          <div className="watchlist-content">

            {watchlistLoading ? (
              <p>Loading your watchlist...</p>
            ) : watchlist.length === 0 ? (
              <p className="empty-watchlist">
                Your watchlist is empty. Search for stocks and click ☆ to add them.
              </p>
            ) : (
              watchlist.map((stock) => (
                <div
                  className="watchlist-card"
                  key={stock.id}
                  role="button"
                  tabIndex={0}
                  onClick={() => handleWatchlistStockClick(stock)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      handleWatchlistStockClick(stock);
                    }
                  }}
                >

                  <div className="watchlist-stock-info">
                    <h3>{stock.company_name}</h3>
                    <p>
                      {stock.symbol} · {stock.market.toUpperCase()}
                    </p>
                    <small>Click to view stock details</small>
                  </div>

                  <button
                    type="button"
                    className="watchlist-remove"
                    disabled={watchlistActionId !== null}
                    title="Remove from watchlist"
                    onClick={(e) => {
                      e.stopPropagation();
                      removeFromWatchlist(stock);
                    }}
                  >
                    {watchlistActionId ===
                    `${stock.symbol}-${stock.market}`
                      ? '...'
                      : '★'}
                  </button>

                </div>
              ))
            )}

          </div>
        )}

        {watchlistMessage && (
          <p className="watchlist-message">
            {watchlistMessage}
          </p>
        )}

      </div>

      {/* SEARCH STOCKS */}

      <h2>Search Stocks</h2>

      <p className="stock-search-description">
        Search for companies using their name or ticker symbol.
      </p>

      <form
        onSubmit={handleSearch}
        className="stock-search-form"
      >
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Example: INFY or Infosys"
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Loading...' : 'Search'}
        </button>
      </form>

      {error && (
        <p className="stock-search-error">{error}</p>
      )}

      {/* SEARCH RESULTS */}

      {results.length > 0 && (
        <div className="stock-results">

          <h3>Search Results</h3>

          {results.map((company, index) => {
            const saved = isInWatchlist(company);
            const actionId = `${company.symbol}-${getMarket(company)}`;

            return (
              <div
                className="stock-result-card"
                key={`${company.symbol}-${index}`}
                onClick={() => handleCompanySelect(company)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    handleCompanySelect(company);
                  }
                }}
              >

                <div className="stock-result-heading">

                  <div>
                    <h3>{company.name}</h3>
                    <p>Symbol: {company.symbol}</p>
                  </div>

                  <button
                    type="button"
                    className={`watchlist-star ${saved ? 'saved' : ''}`}
                    disabled={watchlistActionId !== null}
                    title={
                      saved
                        ? 'Remove from watchlist'
                        : 'Add to watchlist'
                    }
                    onClick={(e) =>
                      handleWatchlistToggle(e, company)
                    }
                  >
                    {watchlistActionId === actionId
                      ? '...'
                      : saved
                        ? '★'
                        : '☆'}
                  </button>

                </div>

                <div className="stock-result-details">
                  <p>Exchange / Region: {company.region}</p>
                  <p>Currency: {company.currency}</p>
                  <p>Type: {company.type}</p>
                </div>

                <p>Click to view historical and financial data →</p>

              </div>
            );
          })}

        </div>
      )}

    </div>
  );
}

export default StockSearch;