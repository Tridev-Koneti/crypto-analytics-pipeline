"""
fetch_crypto.py
----------------
Pulls the last 90 days of daily crypto prices from the free CoinGecko API
and saves them to a timestamped CSV in a local `data/` folder.

No API key needed. Run with:  python fetch_crypto.py
"""

import time
import datetime as dt
from pathlib import Path

import requests
import pandas as pd

# Coins to track. Left = CoinGecko id, right = friendly symbol.
COINS = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
    "cardano": "ADA",
    "dogecoin": "DOGE",
}

DAYS = 90                      # how much history to pull
VS_CURRENCY = "usd"
BASE_URL = "https://api.coingecko.com/api/v3/coins/{id}/market_chart"


def fetch_one(coin_id: str) -> pd.DataFrame:
    """Fetch daily prices for a single coin and return a tidy DataFrame."""
    url = BASE_URL.format(id=coin_id)
    params = {"vs_currency": VS_CURRENCY, "days": DAYS, "interval": "daily"}
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    # 'prices' is a list of [timestamp_ms, price]
    rows = []
    for ts_ms, price in data.get("prices", []):
        rows.append({
            "coin_id": coin_id,
            "symbol": COINS[coin_id],
            "price_date": dt.datetime.utcfromtimestamp(ts_ms / 1000).date(),
            "price_usd": round(price, 6),
        })
    return pd.DataFrame(rows)


def main() -> None:
    frames = []
    for coin_id in COINS:
        print(f"Fetching {coin_id} ...")
        try:
            frames.append(fetch_one(coin_id))
        except requests.HTTPError as e:
            print(f"  ! Failed for {coin_id}: {e}. Skipping.")
        # Space out calls so the free API does not rate-limit us.
        time.sleep(8)

    if not frames:
        print("No data fetched. Check your internet connection and try again.")
        return

    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates(subset=["coin_id", "price_date"])
    df = df.sort_values(["symbol", "price_date"])

    Path("data").mkdir(exist_ok=True)
    today = dt.date.today().isoformat()
    out_path = Path("data") / f"crypto_prices_{today}.csv"
    df.to_csv(out_path, index=False)

    print(f"\nSaved {len(df)} rows to {out_path}")
    print(df.head())


if __name__ == "__main__":
    main()