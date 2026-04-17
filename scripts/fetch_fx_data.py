"""
FX Currency Pair Data Fetcher
Fetches historical forex data for major currency pairs using yfinance.
"""

import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta

# Major currency pairs relevant to FX trading
CURRENCY_PAIRS = {
    "AUDUSD=X": "AUD/USD",
    "EURUSD=X": "EUR/USD",
    "GBPUSD=X": "GBP/USD",
    "USDJPY=X": "USD/JPY",
    "USDCAD=X": "USD/CAD",
    "NZDUSD=X": "NZD/USD",
    "USDCHF=X": "USD/CHF",
    "EURAUD=X": "EUR/AUD",
    "GBPAUD=X": "GBP/AUD",
    "AUDJPY=X": "AUD/JPY",
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def fetch_fx_data(period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    """
    Fetch historical FX data for all configured currency pairs.

    Args:
        period: Data period (e.g., '1mo', '3mo', '6mo', '1y')
        interval: Data interval (e.g., '1d', '1wk')

    Returns:
        DataFrame with OHLCV data for all pairs
    """
    all_data = []

    for ticker, pair_name in CURRENCY_PAIRS.items():
        print(f"Fetching {pair_name}...")
        try:
            data = yf.download(ticker, period=period, interval=interval, progress=False)
            if data.empty:
                print(f"  Warning: No data returned for {pair_name}")
                continue
            # Flatten multi-level columns if present
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)
            data["Pair"] = pair_name
            data["Ticker"] = ticker
            data = data.reset_index()
            all_data.append(data)
            print(f"  Fetched {len(data)} records")
        except Exception as e:
            print(f"  Error fetching {pair_name}: {e}")

    if not all_data:
        raise ValueError("No FX data could be fetched. Check internet connection.")

    combined = pd.concat(all_data, ignore_index=True)
    return combined


def save_data(df: pd.DataFrame, filename: str = "fx_data.csv") -> str:
    """Save FX data to CSV."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    df.to_csv(filepath, index=False)
    print(f"Data saved to {filepath} ({len(df)} records)")
    return filepath


if __name__ == "__main__":
    print("=" * 60)
    print("FX Currency Pair Data Fetcher")
    print("=" * 60)

    # Fetch 6 months of daily data
    df = fetch_fx_data(period="6mo", interval="1d")

    print(f"\nTotal records fetched: {len(df)}")
    print(f"Currency pairs: {df['Pair'].nunique()}")
    print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")

    save_data(df)
    print("\nDone!")
