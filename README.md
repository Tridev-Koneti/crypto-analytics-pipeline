# Cryptocurrency Analytics Pipeline

An end-to-end data engineering project that ingests cryptocurrency prices, lands
them in a cloud data lake, models them in a cloud warehouse, and visualizes them
in an interactive BI dashboard.

## Architecture

```
CoinGecko API → Python → AWS S3 (data lake) → Snowflake (warehouse) → Power BI
                   │            │                    │                    │
                   └────────────┴──── all code version-controlled on GitHub
```

## Tech stack
- **Python** (`requests`, `pandas`, `boto3`) — API ingestion & upload
- **AWS S3** — raw data lake
- **Snowflake** — cloud data warehouse; SQL transformations with window functions
- **Power BI** — interactive dashboard
- **GitHub** — version control

## What it does
1. `fetch_crypto.py` pulls 90 days of daily prices for BTC, ETH, SOL, ADA, DOGE from CoinGecko.
2. `upload_to_s3.py` uploads the CSV to an S3 bucket under `raw/`.
3. `snowflake_setup.sql` loads S3 → Snowflake and builds a layered model:
   - `RAW.PRICES` — landing table
   - `ANALYTICS.DAILY_PRICES` — daily % change, 7/30-day moving averages, running highs
4. Power BI connects to `ANALYTICS.DAILY_PRICES` for the dashboard.

## Dashboard
_Add a screenshot here — e.g. `![dashboard](docs/dashboard.png)`_
- KPI cards for latest prices
- Price-over-time line chart with a coin slicer
- Moving averages overlay
- Best/worst daily movers
- Date-range slicer

## Setup
```bash
pip install requests pandas boto3 snowflake-connector-python python-dotenv
python fetch_crypto.py       # -> data/crypto_prices_YYYY-MM-DD.csv
python upload_to_s3.py       # -> s3://<bucket>/raw/
# then run snowflake_setup.sql in a Snowflake worksheet
# then connect Power BI Desktop to Snowflake
```
Create a `.env` file (never commit it) with:
```
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1
S3_BUCKET=...
```

## What I learned
- Building an ELT pipeline across cloud services
- S3 → Snowflake ingestion via storage integration / external stage
- SQL window functions for time-series analytics
- Keeping secrets out of source control with `.env` + `.gitignore`

## License
MIT
![Crypto dashboard](dashboard.png)
