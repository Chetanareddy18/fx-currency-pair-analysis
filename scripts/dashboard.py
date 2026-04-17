"""
FX Market Dashboard
Interactive Streamlit dashboard for real-time FX market monitoring and analysis.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")


@st.cache_data
def load_data():
    enriched = pd.read_csv(os.path.join(DATA_DIR, "fx_data_enriched.csv"), parse_dates=["Date"])
    summary = pd.read_csv(os.path.join(DATA_DIR, "pair_summary.csv"))
    weekly = pd.read_csv(os.path.join(DATA_DIR, "weekly_report.csv"))
    return enriched, summary, weekly


def main():
    st.set_page_config(page_title="FX Market Dashboard", page_icon="💹", layout="wide")
    st.title("💹 FX Currency Pair Analysis Dashboard")
    st.markdown("Real-time market monitoring, technical analysis, and performance reporting for major currency pairs.")

    enriched, summary, weekly = load_data()

    # --- Sidebar ---
    st.sidebar.header("Filters")
    all_pairs = sorted(enriched["Pair"].unique())
    selected_pairs = st.sidebar.multiselect("Select Currency Pairs", all_pairs, default=all_pairs[:4])

    date_range = st.sidebar.date_input(
        "Date Range",
        value=(enriched["Date"].min(), enriched["Date"].max()),
        min_value=enriched["Date"].min(),
        max_value=enriched["Date"].max(),
    )

    # Filter data
    mask = enriched["Pair"].isin(selected_pairs)
    if len(date_range) == 2:
        mask &= (enriched["Date"] >= pd.Timestamp(date_range[0])) & (enriched["Date"] <= pd.Timestamp(date_range[1]))
    filtered = enriched[mask]

    # --- KPI Cards ---
    st.markdown("### 📊 Market Overview")
    cols = st.columns(4)

    with cols[0]:
        st.metric("Currency Pairs", len(selected_pairs))
    with cols[1]:
        st.metric("Trading Days", filtered["Date"].nunique())
    with cols[2]:
        avg_vol = filtered.groupby("Pair")["Daily_Return"].std().mean()
        st.metric("Avg Volatility", f"{avg_vol:.3f}%")
    with cols[3]:
        avg_ret = filtered["Daily_Return"].mean()
        st.metric("Avg Daily Return", f"{avg_ret:.4f}%", delta=f"{avg_ret:.4f}%")

    # --- Price Chart ---
    st.markdown("### 📈 Price Trends")
    chart_type = st.radio("Chart Type", ["Line", "Candlestick"], horizontal=True)

    if chart_type == "Line":
        fig = px.line(filtered, x="Date", y="Close", color="Pair",
                      title="Closing Price Trends")
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    else:
        pair_for_candle = st.selectbox("Select pair for candlestick", selected_pairs)
        candle_data = filtered[filtered["Pair"] == pair_for_candle]
        fig = go.Figure(data=[go.Candlestick(
            x=candle_data["Date"],
            open=candle_data["Open"],
            high=candle_data["High"],
            low=candle_data["Low"],
            close=candle_data["Close"],
        )])
        fig.update_layout(title=f"Candlestick Chart - {pair_for_candle}", height=500)
        st.plotly_chart(fig, use_container_width=True)

    # --- Technical Indicators ---
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📉 RSI Signals")
        latest = filtered.groupby("Pair").last().reset_index()[["Pair", "RSI_14", "Close"]]
        latest["Signal"] = latest["RSI_14"].apply(
            lambda x: "🔴 OVERSOLD" if x < 30 else ("🟢 OVERBOUGHT" if x > 70 else "🟡 NEUTRAL")
        )
        st.dataframe(latest, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("### 📊 Volatility Ranking")
        vol_data = filtered.groupby("Pair")["Daily_Return"].std().sort_values(ascending=False).reset_index()
        vol_data.columns = ["Pair", "Volatility"]
        fig = px.bar(vol_data, x="Pair", y="Volatility", color="Volatility",
                     color_continuous_scale="RdYlGn_r", title="Volatility by Pair")
        st.plotly_chart(fig, use_container_width=True)

    # --- Correlation Matrix ---
    st.markdown("### 🔗 Return Correlation Matrix")
    pivot = filtered.pivot_table(index="Date", columns="Pair", values="Daily_Return")
    corr = pivot.corr()
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, title="Daily Return Correlations")
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)

    # --- Bollinger Bands ---
    st.markdown("### 📐 Bollinger Bands")
    bb_pair = st.selectbox("Select pair for Bollinger Bands", selected_pairs, key="bb")
    bb_data = filtered[filtered["Pair"] == bb_pair]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=bb_data["Date"], y=bb_data["BB_Upper"], name="Upper Band",
                             line=dict(width=0.5, color="rgba(26,115,232,0.3)")))
    fig.add_trace(go.Scatter(x=bb_data["Date"], y=bb_data["BB_Lower"], name="Lower Band",
                             fill="tonexty", line=dict(width=0.5, color="rgba(26,115,232,0.3)"),
                             fillcolor="rgba(26,115,232,0.1)"))
    fig.add_trace(go.Scatter(x=bb_data["Date"], y=bb_data["Close"], name="Close",
                             line=dict(width=1.5, color="#1a73e8")))
    fig.add_trace(go.Scatter(x=bb_data["Date"], y=bb_data["BB_Middle"], name="SMA 20",
                             line=dict(width=1, color="gray", dash="dash")))
    fig.update_layout(title=f"Bollinger Bands - {bb_pair}", height=450)
    st.plotly_chart(fig, use_container_width=True)

    # --- Pair Summary Table ---
    st.markdown("### 📋 Pair Performance Summary")
    filtered_summary = summary[summary["Pair"].isin(selected_pairs)]
    st.dataframe(filtered_summary, use_container_width=True, hide_index=True)

    # --- Footer ---
    st.markdown("---")
    st.caption("FX Market Analysis Dashboard | Data sourced via Yahoo Finance | For educational purposes only")


if __name__ == "__main__":
    main()
