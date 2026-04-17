# FX Currency Pair Analysis & Market Dashboard

A comprehensive FX market analysis tool that fetches real-time currency pair data, performs technical analysis, and presents insights through an interactive dashboard.

## Overview

This project provides end-to-end FX market analysis capabilities:
- **Data Collection**: Fetches historical OHLCV data for 10 major currency pairs
- **Technical Analysis**: Computes SMA, RSI, Bollinger Bands, volatility, and daily/weekly returns
- **Market Reporting**: Generates pair summaries, weekly performance reports, and correlation analysis
- **Interactive Dashboard**: Streamlit-based real-time dashboard with candlestick charts, RSI signals, and more

## Currency Pairs Tracked

| Pair | Description |
|------|-------------|
| AUD/USD | Australian Dollar / US Dollar |
| EUR/USD | Euro / US Dollar |
| GBP/USD | British Pound / US Dollar |
| USD/JPY | US Dollar / Japanese Yen |
| USD/CAD | US Dollar / Canadian Dollar |
| NZD/USD | New Zealand Dollar / US Dollar |
| USD/CHF | US Dollar / Swiss Franc |
| EUR/AUD | Euro / Australian Dollar |
| GBP/AUD | British Pound / Australian Dollar |
| AUD/JPY | Australian Dollar / Japanese Yen |

## Project Structure

```
FX_Analysis/
├── scripts/
│   ├── fetch_fx_data.py      # Data fetcher (Yahoo Finance)
│   ├── analyze_fx.py          # Technical analysis engine
│   ├── visualize_fx.py        # Static chart generation
│   └── dashboard.py           # Interactive Streamlit dashboard
├── data/                      # Raw FX data (auto-generated)
├── reports/                   # Analysis reports (auto-generated)
├── figures/                   # Visualization outputs (auto-generated)
├── requirements.txt
└── README.md
```

## Setup & Installation

```bash
# Clone the repository
git clone https://github.com/Chetanareddy18/fx-currency-pair-analysis.git
cd fx-currency-pair-analysis

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Step 1: Fetch FX Data
```bash
python scripts/fetch_fx_data.py
```
Fetches 6 months of daily OHLCV data for all configured currency pairs.

### Step 2: Run Analysis
```bash
python scripts/analyze_fx.py
```
Computes technical indicators and generates summary reports:
- `reports/fx_data_enriched.csv` — Full dataset with all indicators
- `reports/pair_summary.csv` — Per-pair performance summary
- `reports/weekly_report.csv` — Weekly aggregated returns

### Step 3: Generate Charts
```bash
python scripts/visualize_fx.py
```
Generates static charts in the `figures/` directory.

### Step 4: Launch Dashboard
```bash
streamlit run scripts/dashboard.py
```
Opens an interactive dashboard with:
- Candlestick / Line charts
- RSI overbought/oversold signals
- Volatility comparison
- Correlation matrix
- Bollinger Bands

## Technical Indicators

| Indicator | Description |
|-----------|-------------|
| **SMA (7, 14, 30)** | Simple Moving Averages for trend identification |
| **RSI (14-day)** | Relative Strength Index for momentum signals |
| **Bollinger Bands** | 20-day bands for volatility and price channels |
| **Daily Returns** | Percentage change in closing price |
| **Rolling Volatility** | 14-day rolling standard deviation of returns |

## Key Features

- **10 Major FX Pairs**: Covers major, minor, and AUD cross pairs
- **Automated Pipeline**: Fetch → Analyze → Visualize in one flow
- **Interactive Filtering**: Filter by pairs and date range
- **RSI Signals**: Automatic overbought/oversold detection
- **Correlation Analysis**: Identify correlated/uncorrelated pairs for diversification
- **Weekly Reports**: Performance tracking for reporting cycles

## Tech Stack

- **Python** — Core language
- **Pandas & NumPy** — Data manipulation and analysis
- **yfinance** — FX data fetching
- **Matplotlib & Seaborn** — Static visualizations
- **Plotly** — Interactive charts
- **Streamlit** — Dashboard framework

## Disclaimer

This project is for **educational and research purposes only**. It does not constitute financial advice. Currency trading involves significant risk.

## Author

**Chetana Reddy Palla**  
B.Tech Computer Science (Data Science) | Woxsen University
