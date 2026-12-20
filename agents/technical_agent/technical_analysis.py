import json

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field, field_validator

from stock_data import get_historical_stock_data


from technical_indicators import (
    calculate_technical_indicators,
    interpret_technical_indicators
)


# Get stock ticker from user
ticker = input("Enter stock ticker (example: INFY.NS): ").strip().upper()

try:

    # Retrieve historical stock data
    df = get_historical_stock_data(ticker, "1y")

    if df is None or df.empty:
        print("No stock data found. Please check the ticker.")
        raise SystemExit

    print("\nHistorical stock data retrieved successfully!")
    print("Data Provider: Yahoo Finance")
    print("Ticker:", ticker)
    print("Total Records:", len(df))

    # Calculate technical indicators
    df = calculate_technical_indicators(df)

    print("\nTechnical Analysis Results:")

    print(df[[
        "Date",
        "Close",
        "SMA_20",
        "SMA_50",
        "EMA_12",
        "EMA_26",
        "RSI_14",
        "MACD",
        "Signal_Line",
        "MACD_Histogram",
        "Historical_Volatility"
    ]].tail(10))

    # Generate technical interpretation
    analysis = interpret_technical_indicators(df, ticker)

    print("\nTechnical Analysis Interpretation:")
    print(analysis.model_dump())

    # Convert dates for plotting
    df["Date"] = pd.to_datetime(df["Date"])

    
    plt.figure(figsize=(12, 6))

    plt.plot(df["Date"], df["Close"], label="Close Price")
    plt.plot(df["Date"], df["SMA_5"], label="SMA 5")
    plt.plot(df["Date"], df["SMA_20"], label="SMA 20")
    plt.plot(df["Date"], df["SMA_50"], label="SMA 50")
    plt.plot(df["Date"], df["EMA_12"], label="EMA 12")
    plt.plot(df["Date"], df["EMA_26"], label="EMA 26")

    plt.title(f"{ticker} Stock Price and Moving Averages")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.legend()
    plt.grid(True)

    plt.gca().xaxis.set_major_formatter(
        mdates.DateFormatter("%b %Y")
    )

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    

    plt.figure(figsize=(12, 4))

    plt.plot(df["Date"], df["RSI_14"], label="RSI 14")

    plt.axhline(70, linestyle="--", label="Overbought (70)")
    plt.axhline(30, linestyle="--", label="Oversold (30)")

    plt.title(f"{ticker} Relative Strength Index (RSI)")
    plt.xlabel("Date")
    plt.ylabel("RSI")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()

    

    plt.figure(figsize=(12, 4))

    plt.plot(df["Date"], df["MACD"], label="MACD")
    plt.plot(df["Date"], df["Signal_Line"], label="Signal Line")

    plt.bar(
        df["Date"],
        df["MACD_Histogram"],
        label="MACD Histogram"
    )

    plt.axhline(0, linestyle="--")

    plt.title(f"{ticker} MACD Analysis")
    plt.xlabel("Date")
    plt.ylabel("MACD")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()

    

    plt.figure(figsize=(12, 4))

    plt.plot(
        df["Date"],
        df["Historical_Volatility"],
        label="Historical Volatility"
    )

    plt.title(f"{ticker} 20-Day Annualized Historical Volatility")
    plt.xlabel("Date")
    plt.ylabel("Volatility (%)")
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.show()


except SystemExit:
    pass

except Exception as e:
    print("\nTechnical Analysis Error:", str(e))
