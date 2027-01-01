import pandas as pd
import yfinance as yf
from datetime import datetime, timezone


def normalize_ticker(ticker: str) -> str:
    ticker = ticker.strip().upper()

    # Convert Indian exchange formats to Yahoo Finance symbols
    if ticker.startswith("NSE:"):
        ticker = ticker.replace("NSE:", "") + ".NS"

    elif ticker.startswith("BSE:"):
        ticker = ticker.replace("BSE:", "") + ".BO"

    elif ticker.endswith(".BSE"):
        ticker = ticker.replace(".BSE", ".BO")

    return ticker


def get_historical_stock_data(ticker: str, period: str):

    # Validate period
    allowed_periods = ["1mo", "3mo", "6mo", "1y", "2y", "5y"]

    if period not in allowed_periods:
        raise ValueError(f"Unsupported period: {period}")

    # Normalize ticker
    yahoo_ticker = normalize_ticker(ticker)

    try:
        # Fetch historical data using Yahoo Finance
        stock = yf.Ticker(yahoo_ticker)

        history = stock.history(period=period, interval="1d", auto_adjust=False)

        if history is None or history.empty:
            raise ValueError(f"No historical stock data available for {yahoo_ticker}")

    except Exception as error:
        raise ValueError(
            f"Unable to fetch historical data for {yahoo_ticker}: {error}"
        ) from error

    # Convert response into DataFrame
    data = history.reset_index()

    # Normalize date column name
    if "Date" not in data.columns:
        if "Datetime" in data.columns:
            data = data.rename(columns={"Datetime": "Date"})
        else:
            data = data.rename(columns={data.columns[0]: "Date"})

    # Keep required columns
    required_columns = ["Date", "Open", "High", "Low", "Close", "Volume"]

    missing_columns = [
        column for column in required_columns if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing historical columns: {missing_columns}")

    data = data[required_columns].copy()

    # Convert numeric columns
    numeric_columns = ["Open", "High", "Low", "Close", "Volume"]

    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    original_count = len(data)

    # Remove missing records
    data = data.dropna(subset=["Date"] + numeric_columns)

    # Validate OHLC values
    data = data[
        (data["High"] >= data["Low"])
        & (data["High"] >= data["Open"])
        & (data["High"] >= data["Close"])
        & (data["Low"] <= data["Open"])
        & (data["Low"] <= data["Close"])
        & (data["Volume"] >= 0)
    ].copy()

    if data.empty:
        raise ValueError("No valid historical stock records found")

    # Sort oldest to newest
    data["Date"] = pd.to_datetime(data["Date"])

    data = data.sort_values(by="Date").reset_index(drop=True)

    removed_records = original_count - len(data)

    # Calculate SMA 20
    data["SMA_20"] = data["Close"].rolling(window=20).mean()

    # Calculate EMA 12
    data["EMA_12"] = data["Close"].ewm(span=12, adjust=False).mean()

    # Calculate RSI 14
    price_change = data["Close"].diff()

    gains = price_change.clip(lower=0)
    losses = -price_change.clip(upper=0)

    avg_gain = gains.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()

    avg_loss = losses.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()

    rs = avg_gain / avg_loss

    data["RSI_14"] = 100 - (100 / (1 + rs))

    data.loc[(avg_loss == 0) & (avg_gain > 0), "RSI_14"] = 100

    data.loc[(avg_loss == 0) & (avg_gain == 0), "RSI_14"] = 50

    # Calculate MACD
    ema_12 = data["Close"].ewm(span=12, adjust=False).mean()

    ema_26 = data["Close"].ewm(span=26, adjust=False).mean()

    data["MACD"] = ema_12 - ema_26

    data["MACD_Signal"] = data["MACD"].ewm(span=9, adjust=False).mean()

    data["MACD_Histogram"] = data["MACD"] - data["MACD_Signal"]

    # Format dates
    data["Date"] = data["Date"].dt.strftime("%Y-%m-%d")

    # Latest indicator values
    latest = data.iloc[-1]

    indicators = {
        "SMA_20": latest["SMA_20"],
        "EMA_12": latest["EMA_12"],
        "RSI_14": latest["RSI_14"],
        "MACD": latest["MACD"],
        "MACD_Signal": latest["MACD_Signal"],
        "MACD_Histogram": latest["MACD_Histogram"],
        "Volume": latest["Volume"],
    }

    # Convert NaN values to None
    indicators = {
        key: None if pd.isna(value) else float(value)
        for key, value in indicators.items()
    }

    return {
        "ticker": yahoo_ticker,
        "data": data,
        "total_records": len(data),
        "removed_records": removed_records,
        "indicators": indicators,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
