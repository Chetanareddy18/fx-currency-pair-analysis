"""
FX Market Analysis Engine
Performs technical analysis, volatility assessment, and performance reporting
on currency pair data.
"""

import pandas as pd
import numpy as np
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")


def load_data(filename: str = "fx_data.csv") -> pd.DataFrame:
    """Load FX data from CSV."""
    filepath = os.path.join(DATA_DIR, filename)
    df = pd.read_csv(filepath, parse_dates=["Date"])
    return df


def compute_daily_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate daily percentage returns for each currency pair."""
    df = df.sort_values(["Pair", "Date"])
    df["Daily_Return"] = df.groupby("Pair")["Close"].pct_change() * 100
    return df


def compute_moving_averages(df: pd.DataFrame, windows: list = None) -> pd.DataFrame:
    """Add Simple Moving Averages (SMA) for specified windows."""
    if windows is None:
        windows = [7, 14, 30]
    df = df.sort_values(["Pair", "Date"])
    for w in windows:
        df[f"SMA_{w}"] = df.groupby("Pair")["Close"].transform(
            lambda x: x.rolling(window=w, min_periods=1).mean()
        )
    return df


def compute_volatility(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    """Calculate rolling volatility (standard deviation of returns)."""
    df = df.sort_values(["Pair", "Date"])
    df[f"Volatility_{window}d"] = df.groupby("Pair")["Daily_Return"].transform(
        lambda x: x.rolling(window=window, min_periods=1).std()
    )
    return df


def compute_rsi(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    """Calculate Relative Strength Index (RSI) for each pair."""
    df = df.sort_values(["Pair", "Date"])

    def _rsi(series):
        delta = series.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = -delta.where(delta < 0, 0.0)
        avg_gain = gain.rolling(window=window, min_periods=1).mean()
        avg_loss = loss.rolling(window=window, min_periods=1).mean()
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        return rsi

    df["RSI_14"] = df.groupby("Pair")["Close"].transform(_rsi)
    return df


def compute_bollinger_bands(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """Calculate Bollinger Bands for each currency pair."""
    df = df.sort_values(["Pair", "Date"])
    df["BB_Middle"] = df.groupby("Pair")["Close"].transform(
        lambda x: x.rolling(window=window, min_periods=1).mean()
    )
    df["BB_Std"] = df.groupby("Pair")["Close"].transform(
        lambda x: x.rolling(window=window, min_periods=1).std()
    )
    df["BB_Upper"] = df["BB_Middle"] + 2 * df["BB_Std"]
    df["BB_Lower"] = df["BB_Middle"] - 2 * df["BB_Std"]
    df.drop(columns=["BB_Std"], inplace=True)
    return df


def generate_pair_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Generate a summary report for each currency pair."""
    summary = df.groupby("Pair").agg(
        Latest_Close=("Close", "last"),
        Period_High=("High", "max"),
        Period_Low=("Low", "min"),
        Avg_Daily_Return=("Daily_Return", "mean"),
        Max_Daily_Gain=("Daily_Return", "max"),
        Max_Daily_Loss=("Daily_Return", "min"),
        Avg_Volume=("Volume", "mean"),
        Volatility=("Daily_Return", "std"),
        Total_Trading_Days=("Date", "count"),
    ).reset_index()

    summary["Price_Range_Pct"] = (
        (summary["Period_High"] - summary["Period_Low"]) / summary["Period_Low"] * 100
    )

    return summary.round(4)


def generate_weekly_report(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate data into weekly performance report."""
    df = df.copy()
    df["Week"] = df["Date"].dt.isocalendar().week.astype(int)
    df["Year"] = df["Date"].dt.year

    weekly = df.groupby(["Pair", "Year", "Week"]).agg(
        Week_Open=("Open", "first"),
        Week_Close=("Close", "last"),
        Week_High=("High", "max"),
        Week_Low=("Low", "min"),
        Avg_Volume=("Volume", "mean"),
        Trading_Days=("Date", "count"),
    ).reset_index()

    weekly["Weekly_Return_Pct"] = (
        (weekly["Week_Close"] - weekly["Week_Open"]) / weekly["Week_Open"] * 100
    )

    return weekly.round(4)


def save_report(df: pd.DataFrame, filename: str) -> str:
    """Save a report DataFrame to CSV."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    df.to_csv(filepath, index=False)
    print(f"Report saved: {filepath} ({len(df)} rows)")
    return filepath


def run_full_analysis():
    """Run the complete FX analysis pipeline."""
    print("=" * 60)
    print("FX Market Analysis Engine")
    print("=" * 60)

    # Load data
    print("\nLoading FX data...")
    df = load_data()
    print(f"Loaded {len(df)} records for {df['Pair'].nunique()} pairs")

    # Technical indicators
    print("\nComputing technical indicators...")
    df = compute_daily_returns(df)
    df = compute_moving_averages(df)
    df = compute_volatility(df)
    df = compute_rsi(df)
    df = compute_bollinger_bands(df)
    print("  - Daily Returns, SMA (7/14/30), Volatility, RSI, Bollinger Bands")

    # Save enriched data
    save_report(df, "fx_data_enriched.csv")

    # Summary report
    print("\nGenerating pair summary...")
    summary = generate_pair_summary(df)
    save_report(summary, "pair_summary.csv")
    print(summary.to_string(index=False))

    # Weekly report
    print("\nGenerating weekly report...")
    weekly = generate_weekly_report(df)
    save_report(weekly, "weekly_report.csv")

    # Identify most volatile pairs
    print("\n--- Most Volatile Pairs (by Std Dev of Returns) ---")
    vol_ranking = summary.sort_values("Volatility", ascending=False)[
        ["Pair", "Volatility", "Price_Range_Pct", "Avg_Daily_Return"]
    ]
    print(vol_ranking.to_string(index=False))

    # RSI signals
    print("\n--- Current RSI Signals ---")
    latest = df.groupby("Pair").last().reset_index()[["Pair", "RSI_14", "Close"]]
    latest["Signal"] = latest["RSI_14"].apply(
        lambda x: "OVERSOLD" if x < 30 else ("OVERBOUGHT" if x > 70 else "NEUTRAL")
    )
    print(latest.to_string(index=False))

    print("\nAnalysis complete!")
    return df, summary, weekly


if __name__ == "__main__":
    run_full_analysis()
