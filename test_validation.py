import pandas as pd

from technical_indicators import validate_historical_data

# Create sample stock data with errors
data = {
    "Date": ["2026-01-03", "2026-01-01", "2026-01-01", "2026-01-04", "2026-01-05"],
    "Open": [120, 100, 105, 130, 140],
    "High": [125, 110, 115, 135, 135],
    "Low": [115, 95, 100, 125, 130],
    "Close": [122, 108, 112, None, 138],
    "Volume": [1000, 1500, 1800, 2000, 1000]
}

df = pd.DataFrame(data)

print("Original Data:")
print(df)

cleaned_df = validate_historical_data(df)

print("\nValidated Data:")
print(cleaned_df)

print("\nValidation completed successfully!")