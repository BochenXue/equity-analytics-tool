import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

st.set_page_config(page_title="Stock Dashboard", page_icon="📊", layout="wide")

st.title("Stock Analysis Dashboard")
st.markdown(
    "An interactive tool for retail investors and finance students to quickly "
    "analyse stock performance, compare equities, and evaluate risk-return profiles. "
    "Select a stock or switch to comparison mode using the sidebar."
)

# ── sidebar controls ─────────────────────────────────────────────────────────
st.sidebar.header("Settings")

mode = st.sidebar.radio("Mode", ["Single Stock", "Compare Stocks"])

TICKERS = {
    "Apple": "AAPL", "Microsoft": "MSFT", "Google": "GOOGL",
    "Amazon": "AMZN", "Tesla": "TSLA", "NVIDIA": "NVDA",
    "Meta": "META", "JPMorgan": "JPM", "Goldman Sachs": "GS",
    "S&P 500 ETF": "SPY",
}

if mode == "Single Stock":
    pick = st.sidebar.selectbox("Stock", list(TICKERS.keys()))
    ticker = TICKERS[pick]
    custom = st.sidebar.text_input("Or type a ticker")
    if custom.strip():
        ticker = custom.strip().upper()
else:
    picks = st.sidebar.multiselect(
        "Stocks", list(TICKERS.keys()),
        default=["Apple", "Microsoft", "Google"],
    )
    extra = st.sidebar.text_input("Extra tickers (comma-sep)")
    tickers = [TICKERS[n] for n in picks]
    if extra.strip():
        tickers += [t.strip().upper() for t in extra.split(",") if t.strip()]
    tickers = list(dict.fromkeys(tickers))

periods = {"1M": 30, "3M": 90, "6M": 180, "1Y": 365, "2Y": 730, "5Y": 1825}
period = st.sidebar.selectbox("Period", list(periods.keys()), index=3)
days = periods[period]
end_dt = datetime.today()
start_dt = end_dt - timedelta(days=days)

st.sidebar.markdown("---")
st.sidebar.caption("Data: Yahoo Finance via yfinance")


# ── helpers ───────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def get_data(sym, s, e):
    try:
        df = yf.download(sym, start=s, end=e, progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def get_info(sym):
    try:
        return yf.Ticker(sym).info
    except Exception:
        return {}


def add_indicators(df):
    c = df["Close"].squeeze()
    df["SMA20"] = c.rolling(20).mean()
    df["SMA50"] = c.rolling(50).mean()
    df["EMA20"] = c.ewm(span=20, adjust=False).mean()

    # bollinger bands
    std20 = c.rolling(20).std()
    df["BB_upper"] = df["SMA20"] + 2 * std20
    df["BB_lower"] = df["SMA20"] - 2 * std20

    # rsi
    delta = c.diff()
    up = delta.clip(lower=0).rolling(14).mean()
    down = (-delta.clip(upper=0)).rolling(14).mean()
    df["RSI"] = 100 - 100 / (1 + up / down)

    # macd
    ema12 = c.ewm(span=12, adjust=False).mean()
    ema26 = c.ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_hist"] = df["MACD"] - df["Signal"]

    df["ret"] = c.pct_change()
    return df


def risk_stats(df, rf=0.04):
    r = df["ret"].dropna()
    if len(r) < 2:
        return {k: "N/A" for k in
                ["Annual Return", "Volatility", "Sharpe Ratio",
                 "Max Drawdown", "Total Return", "Best Day", "Worst Day"]}
    ann_r = r.mean() * 252
    ann_v = r.std() * np.sqrt(252)
    sharpe = (ann_r - rf) / ann_v if ann_v else 0
    cum = (1 + r).cumprod()
    dd = (cum / cum.cummax() - 1).min()
    return {
        "Annual Return": f"{ann_r:.2%}",
        "Volatility": f"{ann_v:.2%}",
        "Sharpe Ratio": f"{sharpe:.2f}",
        "Max Drawdown": f"{dd:.2%}",
        "Total Return": f"{cum.iloc[-1] - 1:.2%}",
        "Best Day": f"{r.max():.2%}",
        "Worst Day": f"{r.min():.2%}",
    }


# ══════════════════════════════════════════════════════════════════════════════
#  SINGLE STOCK MODE
# ══════════════════════════════════════════════════════════════════════════════
if mode == "Single Stock":
    with st.spinner(f"Loading data for {ticker}..."):
        raw = get_data(ticker, start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d"))
    if raw.empty:
        st.error(f"No data for **{ticker}** — check the symbol.")
        st.stop()

    df = add_indicators(raw.copy())
    info = get_info(ticker)
    name = info.get("shortName", ticker)

    st.header(f"{name} ({ticker})")

    # quick stats
    close = df["Close"].squeeze()
    price = float(close.iloc[-1])
    prev = float(close.iloc[-2]) if len(close) > 1 else price
    chg = price - prev
    pct = chg / prev * 100 if prev else 0

    high52 = info.get("fiftyTwoWeekHigh")
    low52 = info.get("fiftyTwoWeekLow")
    mc = info.get("marketCap")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Price", f"${price:,.2f}", f"{chg:+.2f} ({pct:+.1f}%)")
    c2.metric("52w High", f"${high52:,.2f}" if high52 else "N/A")
    c3.metric("52w Low", f"${low52:,.2f}" if low52 else "N/A")
    c4.metric("Mkt Cap", f"${mc/1e9:,.1f}B" if isinstance(mc, (int, float)) else "N/A")

    # tabs
    t1, t2, t3, t4 = st.tabs(
        ["Price & Volume", "Technical", "Risk & Returns", "Data"]
    )

    with t1:
        chart = st.radio("Chart", ["Candlestick", "Line"], horizontal=True)
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                            vertical_spacing=0.03, row_heights=[0.75, 0.25])
        if chart == "Candlestick":
            fig.add_trace(go.Candlestick(
                x=df.index, open=df["Open"].squeeze(), high=df["High"].squeeze(),
                low=df["Low"].squeeze(), close=close, name="OHLC",
            ), row=1, col=1)
        else:
            fig.add_trace(go.Scatter(
                x=df.index, y=close, mode="lines", name="Close",
                line=dict(color="#5470c6", width=2),
            ), row=1, col=1)

        if st.checkbox("Show MA", value=True):
            fig.add_trace(go.Scatter(x=df.index, y=df["SMA20"].squeeze(),
                          name="SMA20", line=dict(dash="dot", width=1)), row=1, col=1)
            fig.add_trace(go.Scatter(x=df.index, y=df["SMA50"].squeeze(),
                          name="SMA50", line=dict(dash="dot", width=1)), row=1, col=1)
        if st.checkbox("Show EMA20", value=False):
            fig.add_trace(go.Scatter(x=df.index, y=df["EMA20"].squeeze(),
                          name="EMA20", line=dict(dash="dash", width=1,
                          color="#91cc75")), row=1, col=1)

        fig.add_trace(go.Bar(x=df.index, y=df["Volume"].squeeze(), name="Vol",
                      marker_color="rgba(84,112,198,0.3)"), row=2, col=1)
        fig.update_layout(height=550, xaxis_rangeslider_visible=False,
                          template="plotly_white", margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with t2:
        # bollinger bands
        st.subheader("Bollinger Bands (20, 2)")
        fb = go.Figure()
        fb.add_trace(go.Scatter(x=df.index, y=df["BB_upper"].squeeze(),
                     name="Upper", line=dict(color="orange", width=1)))
        fb.add_trace(go.Scatter(x=df.index, y=df["BB_lower"].squeeze(),
                     name="Lower", line=dict(color="orange", width=1),
                     fill="tonexty", fillcolor="rgba(255,165,0,0.08)"))
        fb.add_trace(go.Scatter(x=df.index, y=close, name="Close",
                     line=dict(color="#5470c6", width=2)))
        fb.update_layout(height=380, template="plotly_white",
                         margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fb, use_container_width=True)
        st.caption("Wider bands indicate higher volatility. Price near the upper band "
                   "may suggest overbought conditions; near the lower band, oversold.")

        left, right = st.columns(2)
        with left:
            st.subheader("RSI (14)")
            fr = go.Figure()
            fr.add_trace(go.Scatter(x=df.index, y=df["RSI"].squeeze(),
                         name="RSI", line=dict(color="#5470c6", width=2)))
            fr.add_hline(y=70, line_dash="dash", line_color="red",
                         annotation_text="Overbought")
            fr.add_hline(y=30, line_dash="dash", line_color="green",
                         annotation_text="Oversold")
            fr.update_layout(height=280, template="plotly_white",
                             yaxis=dict(range=[0, 100]),
                             margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fr, use_container_width=True)
            st.caption("RSI above 70 may indicate overbought; below 30 may indicate oversold.")

        with right:
            st.subheader("MACD (12, 26, 9)")
            fm = go.Figure()
            fm.add_trace(go.Scatter(x=df.index, y=df["MACD"].squeeze(),
                         name="MACD", line=dict(color="#5470c6", width=2)))
            fm.add_trace(go.Scatter(x=df.index, y=df["Signal"].squeeze(),
                         name="Signal", line=dict(color="orange", width=1)))
            hist = df["MACD_hist"].squeeze()
            cols_bar = ["green" if v >= 0 else "red" for v in hist]
            fm.add_trace(go.Bar(x=df.index, y=hist, name="Hist",
                         marker_color=cols_bar))
            fm.update_layout(height=280, template="plotly_white",
                             margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fm, use_container_width=True)
            st.caption("MACD crossing above Signal line is a bullish signal; "
                       "crossing below is bearish. Green bars = upward momentum.")

    with t3:
        stats = risk_stats(df)
        top = st.columns(4)
        for i, (k, v) in enumerate(list(stats.items())[:4]):
            top[i].metric(k, v)
        bot = st.columns(3)
        for i, (k, v) in enumerate(list(stats.items())[4:]):
            bot[i].metric(k, v)
        st.caption("Sharpe Ratio measures risk-adjusted return (higher is better). "
                   "Max Drawdown shows the worst peak-to-trough decline during the period.")
        st.markdown("---")
        l3, r3 = st.columns(2)
        with l3:
            st.subheader("Cumulative Return")
            cr = (1 + df["ret"]).cumprod() - 1
            fc = go.Figure(go.Scatter(x=df.index, y=cr.squeeze(), fill="tozeroy",
                           line=dict(color="#5470c6")))
            fc.update_layout(height=320, template="plotly_white",
                             yaxis_tickformat=".0%",
                             margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fc, use_container_width=True)

        with r3:
            st.subheader("Drawdown")
            cum = (1 + df["ret"]).cumprod()
            dd = cum / cum.cummax() - 1
            fd = go.Figure(go.Scatter(x=df.index, y=dd.squeeze(), fill="tozeroy",
                           line=dict(color="crimson")))
            fd.update_layout(height=320, template="plotly_white",
                             yaxis_tickformat=".0%",
                             margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fd, use_container_width=True)

        st.subheader("Return Distribution")
        fh = px.histogram(df.dropna(subset=["ret"]), x="ret", nbins=60,
                          marginal="box", color_discrete_sequence=["#5470c6"])
        fh.update_layout(height=320, template="plotly_white",
                         xaxis_tickformat=".1%",
                         margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fh, use_container_width=True)

    with t4:
        st.subheader("Price History")
        show = df[["Open", "High", "Low", "Close", "Volume"]].copy()
        show.index = show.index.strftime("%Y-%m-%d")
        st.dataframe(show.sort_index(ascending=False), use_container_width=True)
        st.download_button("Download CSV", show.to_csv(),
                           f"{ticker}_data.csv", "text/csv")
        st.subheader("Summary Statistics")
        st.dataframe(df[["Open", "High", "Low", "Close", "Volume"]].describe().round(2),
                     use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
#  COMPARE MODE
# ══════════════════════════════════════════════════════════════════════════════
else:
    if len(tickers) < 2:
        st.warning("Pick at least 2 stocks.")
        st.stop()

    st.header("Stock Comparison")

    all_df = {}
    with st.spinner(f"Loading data for {', '.join(tickers)}..."):
        for t in tickers:
            d = get_data(t, start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d"))
            if not d.empty:
                all_df[t] = add_indicators(d.copy())

    if len(all_df) < 2:
        st.error("Not enough valid data. Make sure you selected at least 2 valid tickers.")
        st.stop()

    t1, t2, t3, t4 = st.tabs(
        ["Normalised Price", "Correlation", "Risk vs Return", "Metrics"]
    )

    with t1:
        st.subheader("Normalised Price (base 100)")
        fn = go.Figure()
        for t, d in all_df.items():
            c = d["Close"].squeeze()
            fn.add_trace(go.Scatter(x=d.index, y=c / c.iloc[0] * 100,
                         mode="lines", name=t))
        fn.update_layout(height=450, template="plotly_white",
                         yaxis_title="Index",
                         margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fn, use_container_width=True)

        st.subheader("Cumulative Returns")
        fc = go.Figure()
        for t, d in all_df.items():
            cr = (1 + d["ret"]).cumprod() - 1
            fc.add_trace(go.Scatter(x=d.index, y=cr.squeeze(), mode="lines", name=t))
        fc.update_layout(height=380, template="plotly_white",
                         yaxis_tickformat=".0%",
                         margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fc, use_container_width=True)

    with t2:
        st.subheader("Return Correlation")
        ret_df = pd.DataFrame({t: d["ret"].squeeze() for t, d in all_df.items()}).dropna()
        corr = ret_df.corr()
        fco = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                        zmin=-1, zmax=1)
        fco.update_layout(height=450, template="plotly_white",
                          margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fco, use_container_width=True)
        st.caption("Values close to 1 indicate stocks move together; "
                   "close to \u22121 means they move oppositely. Low correlation aids diversification.")

        st.subheader("Rolling 30-day Correlation")
        base = st.selectbox("Base", list(all_df.keys()))
        frl = go.Figure()
        for t in all_df:
            if t == base:
                continue
            rc = ret_df[base].rolling(30).corr(ret_df[t])
            frl.add_trace(go.Scatter(x=rc.index, y=rc, mode="lines",
                          name=f"{base} / {t}"))
        frl.update_layout(height=350, template="plotly_white",
                          yaxis=dict(range=[-1, 1]),
                          margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(frl, use_container_width=True)

    with t3:
        st.subheader("Risk-Return Map")
        pts = []
        for t, d in all_df.items():
            r = d["ret"].dropna()
            pts.append({"Ticker": t,
                        "Return": r.mean() * 252,
                        "Volatility": r.std() * np.sqrt(252)})
        sdf = pd.DataFrame(pts)
        fs = px.scatter(sdf, x="Volatility", y="Return", text="Ticker",
                        color="Ticker", size_max=14)
        fs.update_traces(textposition="top center", marker=dict(size=12))
        fs.update_layout(height=450, template="plotly_white",
                         xaxis_tickformat=".0%", yaxis_tickformat=".0%",
                         margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fs, use_container_width=True)
        st.caption("Stocks in the upper-left quadrant offer higher returns with lower risk. "
                   "The further right, the more volatile the stock.")

    with t4:
        st.subheader("Side-by-Side Metrics")
        rows = []
        for t, d in all_df.items():
            m = risk_stats(d)
            m["Ticker"] = t
            rows.append(m)
        mdf = pd.DataFrame(rows).set_index("Ticker")
        st.dataframe(mdf, use_container_width=True)
        st.download_button("Download Metrics CSV", mdf.to_csv(),
                           "comparison_metrics.csv", "text/csv")

# footer
st.markdown("---")
st.caption(
    f"Data from Yahoo Finance · Built with Streamlit & Plotly · "
    f"Last updated {datetime.now().strftime('%Y-%m-%d %H:%M')}"
)
