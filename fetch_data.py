import yfinance as yf
import pandas as pd

tickers = {
    "AAPL": "Technology",
    "MSFT": "Technology",
    "JPM": "Finance",
    "GS": "Finance",
    "JNJ": "Healthcare",
    "PFE": "Healthcare",
    "XOM": "Energy",
    "CVX": "Energy",
    "KO": "Consumer",
    "PG": "Consumer"
}

rows = []
for ticker, sector in tickers.items():
    print(f"Downloading {ticker}...")
    df = yf.download(ticker, start="2023-01-01", end="2025-12-31", progress=False)
    df = df.reset_index()
    df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
    df["ticker"] = ticker
    df["sector"] = sector
    rows.append(df)
    print(f"  Got {len(df)} rows")

combined = pd.concat(rows)
combined.to_csv("stock_data.csv", index=False)
print(f"\nDone! Saved {len(combined)} rows to stock_data.csv")