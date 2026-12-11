# FinScope — Market Dataset (JSE daily OHLCV)

A ready-to-use market dataset that matches the FinScope app design
(import OHLCV -> performance -> risk -> portfolio -> charts -> reports).

## Contents

```
FinScope_market_dataset/
├── raw/
│   ├── BENCHMARK_STX40.csv        # JSE Top 40 benchmark (Satrix 40 ETF)
│   ├── NPN.csv  MTN.csv  VOD.csv   # one file per stock
│   ├── SBK.csv  FSR.csv  ABG.csv
│   ├── CPI.csv  NED.csv  SLM.csv
│   ├── SOL.csv  AGL.csv  IMP.csv
│   ├── SHP.csv  WHL.csv  BID.csv
├── portfolio/
│   └── sample_portfolio.csv        # example holdings with purchase prices
├── fetch_market_data.py            # regenerates/refreshes everything
└── README_data.md
```

## Coverage
- **Source:** Yahoo Finance (via `yfinance`), dividend/split **adjusted** prices.
- **Period:** 2019-01-02 to the latest trading day (~1,984 daily rows per stock).
  Includes the 2020 crash and post-recovery — good for drawdown/VaR demos.
- **Universe:** 15 liquid JSE-listed stocks across banking, telecoms, mining,
  energy, retail, insurance and tech, plus the STX40 Top-40 benchmark.

| Ticker | Company | Sector |
|--------|---------|--------|
| NPN | Naspers | Technology |
| MTN | MTN Group | Telecoms |
| VOD | Vodacom | Telecoms |
| SBK | Standard Bank | Banking |
| FSR | FirstRand | Banking |
| ABG | Absa | Banking |
| CPI | Capitec | Banking |
| NED | Nedbank | Banking |
| SLM | Sanlam | Insurance |
| SOL | Sasol | Energy |
| AGL | Anglo American | Mining |
| IMP | Impala Platinum | Mining |
| SHP | Shoprite | Retail |
| WHL | Woolworths | Retail |
| BID | BidCorp | Consumer |
| STX40 | Satrix 40 ETF | Benchmark |

## File format (every raw CSV)
```
Date,Open,High,Low,Close,Volume
2019-01-02,35201.4181,35334.3047,34352.9371,35012.9648,5903623
```
- `Date` — trading day (YYYY-MM-DD), one row per day.
- `Open/High/Low/Close` — **in South African cents (ZAC)**. Divide by 100 for Rand.
  Example: NPN `66249.00` = R662.49.
- `Volume` — shares traded.

This is exactly the "date, open, high, low, close, volume" schema the plan's
Market Data Import feature expects. Member 1's CSV importer can read these files
directly with `pandas.read_csv`.

## Sample portfolio format
```
Ticker,Quantity,Purchase_Date,Purchase_Price
CPI,120,2023-01-03,187707.31
```
- `Purchase_Price` is also in cents. Member 2's portfolio module can value each
  holding with the latest `Close` from the matching `raw/<TICKER>.csv`.

## How it maps to the app
- **Member 1** — `load_csv()` reads `raw/*.csv`; cleaning/validation drops NaNs,
  checks numeric types, sorts by date.
- **Member 2** — compute daily returns, CAGR, volatility, max drawdown,
  Sharpe/Sortino/VaR from the `Close` series; value and weigh the portfolio.
- **Member 3** — plot price/return series, drawdown charts, allocation pie from
  `sample_portfolio.csv`, benchmark comparison vs `BENCHMARK_STX40.csv`.

## Refreshing / extending
```
pip install yfinance curl_cffi
python fetch_market_data.py
```
Edit the `stocks` dict / period in the script to add tickers (`<CODE>.JO` for JSE)
or change the start date.

## Notes / limitations
- Yahoo Finance data is provided for personal/educational use; confirm its terms
  before redistribution.
- Adjusted prices already account for dividends and splits, so percentage returns
  are appropriate; raw ZAR price levels may differ from other quote sources.
- JSE quotes on Yahoo are in cents — always `/100` before displaying Rand values.
