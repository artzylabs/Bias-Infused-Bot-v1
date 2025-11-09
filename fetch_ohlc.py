import yfinance as yf
import pandas as pd

# Download recent 5-minute AAPL data (~60 )
df = yf.download("AAPL", period="60d", interval="5m")

# Clean to the bot’s schema
df = df.reset_index().rename(columns={
    "Datetime": "timestamp",
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Volume": "volume"
})[["timestamp","open","high","low","close","volume"]]

df.to_csv("data/aapl_ohlcv.csv", index=False)
print("Saved intraday data → data/aapl_ohlcv.csv")
print(df.head())
