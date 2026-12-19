const API_BASE_URL = "http://127.0.0.1:8000";

export const analyzeFundamental = async (company) => {
  if (!company?.yahooTicker) {
    throw new Error("Company stock symbol is missing.");
  }

  const response = await fetch(`${API_BASE_URL}/fundamental/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      symbol: company.yahooTicker,
      peers: [],
    }),
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Fundamental analysis failed."
    );
  }

  return data;
};