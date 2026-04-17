"""
FX Market Visualization
Generates charts for currency pair analysis and market reporting.
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")
FIGURES_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")


def load_enriched_data(filename: str = "fx_data_enriched.csv") -> pd.DataFrame:
    filepath = os.path.join(DATA_DIR, filename)
    return pd.read_csv(filepath, parse_dates=["Date"])


def plot_price_trends(df: pd.DataFrame, pairs: list = None):
    """Plot closing price trends with moving averages."""
    if pairs is None:
        pairs = df["Pair"].unique()[:6]

    fig, axes = plt.subplots(3, 2, figsize=(16, 14))
    axes = axes.flatten()

    for i, pair in enumerate(pairs):
        if i >= len(axes):
            break
        pair_data = df[df["Pair"] == pair].copy()
        ax = axes[i]
        ax.plot(pair_data["Date"], pair_data["Close"], label="Close", linewidth=1.2, color="#1a73e8")
        ax.plot(pair_data["Date"], pair_data["SMA_7"], label="SMA 7", linewidth=0.8, linestyle="--", color="#ea4335")
        ax.plot(pair_data["Date"], pair_data["SMA_30"], label="SMA 30", linewidth=0.8, linestyle="--", color="#34a853")
        ax.set_title(pair, fontsize=12, fontweight="bold")
        ax.legend(fontsize=8)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.tick_params(axis="x", rotation=45)
        ax.grid(True, alpha=0.3)

    plt.suptitle("FX Currency Pair Price Trends with Moving Averages", fontsize=14, fontweight="bold")
    plt.tight_layout()
    _save_fig("price_trends.png")
    plt.close()


def plot_volatility_comparison(df: pd.DataFrame):
    """Bar chart comparing volatility across pairs."""
    vol = df.groupby("Pair")["Daily_Return"].std().sort_values(ascending=False).reset_index()
    vol.columns = ["Pair", "Volatility"]

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = sns.color_palette("RdYlGn_r", len(vol))
    bars = ax.bar(vol["Pair"], vol["Volatility"], color=colors, edgecolor="black", linewidth=0.5)

    for bar, val in zip(bars, vol["Volatility"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                f"{val:.3f}", ha="center", va="bottom", fontsize=9)

    ax.set_title("FX Pair Volatility Comparison (Std Dev of Daily Returns)", fontsize=13, fontweight="bold")
    ax.set_ylabel("Volatility (Std Dev %)")
    ax.set_xlabel("Currency Pair")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    _save_fig("volatility_comparison.png")
    plt.close()


def plot_correlation_heatmap(df: pd.DataFrame):
    """Correlation heatmap of daily returns across pairs."""
    pivot = df.pivot_table(index="Date", columns="Pair", values="Daily_Return")
    corr = pivot.corr()

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap="RdBu_r", center=0, fmt=".2f",
                square=True, linewidths=0.5, ax=ax, vmin=-1, vmax=1)
    ax.set_title("FX Pair Return Correlation Matrix", fontsize=13, fontweight="bold")
    plt.tight_layout()
    _save_fig("correlation_heatmap.png")
    plt.close()


def plot_rsi_dashboard(df: pd.DataFrame):
    """RSI values for all pairs with overbought/oversold zones."""
    latest = df.groupby("Pair").last().reset_index()[["Pair", "RSI_14"]].sort_values("RSI_14")

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ["#ea4335" if v > 70 else "#34a853" if v < 30 else "#fbbc04" for v in latest["RSI_14"]]
    bars = ax.barh(latest["Pair"], latest["RSI_14"], color=colors, edgecolor="black", linewidth=0.5)

    ax.axvline(x=70, color="red", linestyle="--", linewidth=1, label="Overbought (70)")
    ax.axvline(x=30, color="green", linestyle="--", linewidth=1, label="Oversold (30)")
    ax.set_xlim(0, 100)
    ax.set_title("Current RSI Levels Across FX Pairs", fontsize=13, fontweight="bold")
    ax.set_xlabel("RSI (14-day)")
    ax.legend()
    ax.grid(axis="x", alpha=0.3)

    for bar, val in zip(bars, latest["RSI_14"]):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}", ha="left", va="center", fontsize=9)

    plt.tight_layout()
    _save_fig("rsi_dashboard.png")
    plt.close()


def plot_bollinger_bands(df: pd.DataFrame, pair: str = "AUD/USD"):
    """Bollinger Bands chart for a specific pair."""
    pair_data = df[df["Pair"] == pair].copy()

    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(pair_data["Date"], pair_data["Close"], label="Close", linewidth=1.2, color="#1a73e8")
    ax.plot(pair_data["Date"], pair_data["BB_Middle"], label="BB Middle (20)", linewidth=0.8, color="gray")
    ax.fill_between(pair_data["Date"], pair_data["BB_Lower"], pair_data["BB_Upper"],
                     alpha=0.15, color="#1a73e8", label="Bollinger Band")
    ax.set_title(f"Bollinger Bands - {pair}", fontsize=13, fontweight="bold")
    ax.set_ylabel("Price")
    ax.legend()
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    _save_fig(f"bollinger_{pair.replace('/', '_')}.png")
    plt.close()


def plot_weekly_returns_heatmap(df: pd.DataFrame):
    """Heatmap of weekly returns by pair."""
    weekly_path = os.path.join(DATA_DIR, "weekly_report.csv")
    weekly = pd.read_csv(weekly_path)

    # Get last 12 weeks
    weekly = weekly.sort_values(["Year", "Week"])
    recent_weeks = weekly.drop_duplicates(subset=["Year", "Week"]).tail(12)
    week_ids = list(zip(recent_weeks["Year"], recent_weeks["Week"]))
    weekly_filtered = weekly[
        weekly.apply(lambda r: (r["Year"], r["Week"]) in week_ids, axis=1)
    ]

    pivot = weekly_filtered.pivot_table(index="Pair", columns="Week", values="Weekly_Return_Pct")

    fig, ax = plt.subplots(figsize=(14, 7))
    sns.heatmap(pivot, annot=True, cmap="RdYlGn", center=0, fmt=".2f",
                linewidths=0.5, ax=ax)
    ax.set_title("Weekly Returns Heatmap (Last 12 Weeks)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Week Number")
    plt.tight_layout()
    _save_fig("weekly_returns_heatmap.png")
    plt.close()


def _save_fig(filename: str):
    os.makedirs(FIGURES_DIR, exist_ok=True)
    filepath = os.path.join(FIGURES_DIR, filename)
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    print(f"Figure saved: {filepath}")


def generate_all_charts():
    """Generate all visualization charts."""
    print("=" * 60)
    print("FX Market Visualization")
    print("=" * 60)

    df = load_enriched_data()
    print(f"Loaded {len(df)} records\n")

    print("Generating price trend charts...")
    plot_price_trends(df)

    print("Generating volatility comparison...")
    plot_volatility_comparison(df)

    print("Generating correlation heatmap...")
    plot_correlation_heatmap(df)

    print("Generating RSI dashboard...")
    plot_rsi_dashboard(df)

    print("Generating Bollinger Bands (AUD/USD)...")
    plot_bollinger_bands(df, "AUD/USD")

    print("Generating weekly returns heatmap...")
    plot_weekly_returns_heatmap(df)

    print("\nAll charts generated!")


if __name__ == "__main__":
    generate_all_charts()
