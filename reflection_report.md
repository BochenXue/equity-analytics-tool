# Reflection Report — Stock Analysis Dashboard

**Module:** ACC102 Mini Assignment (Track 4)

---

## Analytical Problem and Target Audience

The problem I set out to address is straightforward: most free stock-charting websites only offer basic price charts. If a retail investor or a finance student wants to see technical indicators such as Bollinger Bands, RSI, and MACD, or compare multiple stocks on a normalised scale, they typically need either expensive terminal subscriptions or the ability to write their own Python scripts every time. My goal was to build a small, interactive Streamlit tool that lets users pick any stock ticker, view price and volume charts with overlaid technical indicators, inspect risk-return metrics like the Sharpe ratio, and compare several equities side by side — all without writing a single line of code themselves.

## Dataset and Rationale

I used daily OHLCV (Open, High, Low, Close, Volume) data from Yahoo Finance, accessed through the `yfinance` Python library in April 2026. I chose Yahoo Finance because it is free, requires no API key, and provides reliable data for major US-listed equities. The dataset is relevant to a financial and business context, as stock price analysis is a core activity for investors, analysts, and finance students. One limitation is that Yahoo Finance occasionally has gaps for smaller or international tickers, but for the scope of this project — focused on large-cap US stocks — the data quality is sufficient.

## Python Methods Used

All data acquisition, cleaning, transformation, and visualisation were performed in Python. I used `yfinance` for data retrieval, `pandas` and `numpy` for data manipulation, and `plotly` for interactive charting within the Streamlit framework. Rather than relying on a dedicated technical-analysis library, I implemented each indicator manually:

- **Simple and Exponential Moving Averages (SMA 20/50, EMA 20)** using `pandas.rolling()` and `pandas.ewm()`.
- **Bollinger Bands** calculated as the 20-day SMA plus or minus two standard deviations.
- **RSI** computed from the ratio of average gains to average losses over a 14-day window.
- **MACD** derived from the difference between a 12-day and 26-day exponential moving average, with a 9-day signal line.

Risk metrics — annualised return, annualised volatility, Sharpe ratio, maximum drawdown — were calculated from daily percentage returns. I deliberately kept the analytical methods at a level I could fully explain, following the brief's advice that simple but well-executed analysis is preferable to something overambitious.

## Main Insights and Outputs

The dashboard revealed several observations during testing. First, moving-average crossovers visually align well with trend changes, confirming their popularity among technical traders. Second, Bollinger Bands widen noticeably around earnings announcements or major market events, giving useful volatility context. Third, big tech stocks (AAPL, MSFT, GOOGL, AMZN, NVDA) showed return correlations above 0.5, suggesting that holding multiple tech names provides less diversification than investors might assume. Fourth, the risk-return scatter plot quickly highlights which stocks deliver more return per unit of risk — NVDA, for example, had the highest return but also the highest volatility, while MSFT was more balanced.

## Limitations and Possible Improvements

The tool has several limitations. It relies entirely on Yahoo Finance's availability; if the API is down, the app cannot function. The analysis is purely descriptive and backward-looking — it does not attempt to predict future prices. Technical indicator parameters (e.g. RSI period of 14) are fixed and cannot be customised by the user in the current version. Adding user-adjustable parameters, intraday data support, and simple forecasting models (such as a moving-average crossover backtest) would be natural next steps. Additionally, incorporating fundamental data like P/E ratios or earnings dates would make the tool more comprehensive.

## Own Contribution and Learning

I designed the analytical workflow, selected the indicators, wrote all the Python code, and structured both the Streamlit app and the Jupyter notebook. The project taught me how to move from a standalone analysis script to a user-facing product — thinking about layout, interactivity, error handling, and clear communication of results matters just as much as the underlying calculations. I also gained practical experience with Streamlit's caching and layout system, which I had not used before.

---

## AI Disclosure

- **Tool:** Claude (Anthropic), accessed April 2026.
- **Usage:** I used Claude to assist with code structure suggestions, debugging specific Plotly chart rendering issues, and drafting portions of this reflection report. All analytical decisions, indicator selection, and final code were reviewed and understood by me before submission.
