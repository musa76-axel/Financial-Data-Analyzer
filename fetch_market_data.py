import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import yfinance as yf
import pandas as pd

OUT = r'C:\Users\cweng\Downloads\FinScope_market_dataset'
RAW = os.path.join(OUT, 'raw')
PORT = os.path.join(OUT, 'portfolio')
os.makedirs(RAW, exist_ok=True)
os.makedirs(PORT, exist_ok=True)

# Curated universe of liquid JSE stocks across sectors + JSE Top 40 benchmark (Satrix 40 ETF)
stocks = {
    'NPN': 'Naspers (technology)',
    'MTN': 'MTN Group (telecoms)',
    'VOD': 'Vodacom (telecoms)',
    'SBK': 'Standard Bank (banking)',
    'FSR': 'FirstRand (banking)',
    'ABG': 'Absa (banking)',
    'CPI': 'Capitec (banking)',
    'NED': 'Nedbank (banking)',
    'SOL': 'Sasol (energy)',
    'AGL': 'Anglo American (mining)',
    'IMP': 'Impala Platinum (mining)',
    'SHP': 'Shoprite (retail)',
    'WHL': 'Woolworths (retail)',
    'BID': 'BidCorp (consumer)',
    'SLM': 'Sanlam (insurance)',
}
tickers = [t + '.JO' for t in stocks]
bench = 'STX40.JO'  # Satrix 40 ETF -> tracks FTSE/JSE Top 40

START = '2019-01-01'

def fetch(tks):
    d = yf.download(tks, start=START, interval='1d', progress=False,
                    auto_adjust=True, group_by='ticker', threads=False)
    return d

print('Downloading', len(tickers), 'stocks + benchmark...')
data = fetch(tickers + [bench])

def clean(df):
    df = df.copy()
    df.columns = [str(c).title() for c in df.columns]
    cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    df = df[[c for c in cols if c in df.columns]].dropna(how='all')
    df = df[df['Close'].notna()]
    df.index.name = 'Date'
    return df

summary = []
for t, name in stocks.items():
    sym = t + '.JO'
    if sym not in data.columns.get_level_values(0):
        print(f'  {sym:10} MISSING'); continue
    df = clean(data[sym])
    if df.empty:
        print(f'  {sym:10} EMPTY'); continue
    fp = os.path.join(RAW, f'{t}.csv')
    df.round(4).to_csv(fp, date_format='%Y-%m-%d')
    summary.append((t, name, len(df), df.index[0].date(), df.index[-1].date(),
                    float(df['Close'].iloc[-1])))

# Benchmark
if bench in data.columns.get_level_values(0):
    bdf = clean(data[bench])
    bdf.round(4).to_csv(os.path.join(RAW, 'BENCHMARK_STX40.csv'), date_format='%Y-%m-%d')
    print(f'Benchmark STX40 rows={len(bdf)} {bdf.index[0].date()} .. {bdf.index[-1].date()}')

# ---- Sample portfolio (purchase at actual close on 2023-01-03) ----
purchase_date = pd.Timestamp('2023-01-03')
holdings = [('CPI', 120), ('NPN', 15), ('SBK', 400), ('SHP', 300), ('SOL', 250)]
rows = []
for tk, qty in holdings:
    fp = os.path.join(RAW, f'{tk}.csv')
    if not os.path.exists(fp):
        continue
    s = pd.read_csv(fp, parse_dates=['Date']).set_index('Date')['Close']
    s = s[s.index >= purchase_date]
    if s.empty:
        continue
    price = round(float(s.iloc[0]), 2)
    rows.append({'Ticker': tk, 'Quantity': qty, 'Purchase_Date': s.index[0].date(),
                 'Purchase_Price': price})
port = pd.DataFrame(rows)
if not port.empty:
    port.to_csv(os.path.join(PORT, 'sample_portfolio.csv'), index=False)
    print('\nSample portfolio:')
    print(port.to_string(index=False))

print('\n=== Dataset summary ===')
print(f'{"Ticker":8}{"Rows":>6}  {"First":>10}  {"Last":>10}  {"LastClose":>12}  Sector')
for t, name, n, f, l, c in summary:
    print(f'{t:8}{n:6d}  {str(f):>10}  {str(l):>10}  {c:12.2f}  {name}')
