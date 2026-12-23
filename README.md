# FinScope – Financial Data Analyzer

A Python and Streamlit dashboard for analysing financial data: import, cleaning,
performance, risk, statistics, portfolio tracking and report export.
It is an educational tool and does not give financial advice.

## Requirements
Python 3.12

## Installation and use
```bash
pip install -r requirements.txt
python main.py
```

## Running the tests
```bash
python -m pytest
```

## Dashboard pages
- Dashboard: portfolio value, return, volatility, drawdown and allocation
- Market Data: price and volume charts, data quality, cleaned CSV download
- Performance: total return, annualised return, CAGR, benchmark comparison
- Risk: volatility, drawdown, Sharpe, Sortino and Value at Risk
- Statistics: descriptive statistics, correlation, covariance, regression
- Portfolio: add, edit and value holdings
- Reports: CSV, Excel and PDF export

## Project structure and responsibilities
| Member | Files |
|---|---|
| Member 1 (data and statistics) | src/data_manager.py, src/data_cleaner.py, src/statistics_engine.py |
| Member 2 (finance and portfolio) | src/performance.py, src/risk_analysis.py, src/portfolio.py |
| Member 3 (dashboard) | dashboard/, src/visualization.py, src/report_generator.py, main.py |

## Data
Uploaded files need `Date` and `Close` columns. `Open`, `High`, `Low` and `Volume`
are optional. Tick "Uploaded prices are in cents" where this applies.
The sample data is daily JSE data from Yahoo Finance. The app shows prices in Rand.
