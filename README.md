# Stock Analysis Dashboard

A Streamlit web app for analysing and comparing stock market data. Built for the ACC102 Mini Assignment (Track 4) at XJTLU.

## What it does

- **Single stock mode** — view price/volume charts (candlestick or line), technical indicators (SMA, Bollinger Bands, RSI, MACD), and risk metrics (Sharpe ratio, max drawdown, etc.)
- **Comparison mode** — compare multiple stocks using normalised price charts, correlation heatmaps, and a risk-return scatter plot
- Data comes from Yahoo Finance and updates in real time

## Live app

👉 *(Deploy to [Streamlit Community Cloud](https://share.streamlit.io/) and paste your live link here)*

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Requires Python 3.9+. The app opens at `http://localhost:8501`.

## Files

| File | Description |
|------|-------------|
| `app.py` | Main Streamlit app |
| `analysis_notebook.ipynb` | Notebook showing the analytical workflow step by step |
| `reflection_report.md` | 500–800 word reflection report (required submission) |
| `requirements.txt` | Python dependencies |
| `.streamlit/config.toml` | Theme settings |

## Data source

All data is fetched from [Yahoo Finance](https://finance.yahoo.com/) using the `yfinance` library. No data files are stored in this repo — everything is pulled live from the API.

## Limitations

- Depends on Yahoo Finance availability; some tickers may not work
- Daily data only (no intraday)
- Descriptive/technical analysis only — no predictions
- Technical indicator parameters are fixed (e.g. RSI always uses 14 days)

## Tech

Python · Streamlit · Plotly · pandas · NumPy · yfinance
