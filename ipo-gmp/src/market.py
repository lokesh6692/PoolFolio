"""Download Nifty 50 and India VIX closes and save them to Neon."""
import pandas as pd
import yfinance as yf

from db import connect

SQL = """
INSERT INTO market (trade_date, nifty_close, vix_close) VALUES (%s, %s, %s)
ON CONFLICT (trade_date) DO UPDATE SET
  nifty_close = EXCLUDED.nifty_close, vix_close = EXCLUDED.vix_close
"""


def main():
    data = yf.download(["^NSEI", "^INDIAVIX"], start="2007-01-01")["Close"]
    if data.empty or data["^NSEI"].notna().sum() == 0:
        raise SystemExit("No market data downloaded; nothing saved.")
    rows = [
        (day.date(),
         None if pd.isna(r["^NSEI"]) else float(r["^NSEI"]),
         None if pd.isna(r["^INDIAVIX"]) else float(r["^INDIAVIX"]))
        for day, r in data.iterrows()
    ]
    with connect() as conn:
        with conn.cursor() as cur:
            cur.executemany(SQL, rows)
        count, latest = conn.execute(
            "SELECT count(*), max(trade_date) FROM market").fetchone()
    print(f"market: {count} rows, latest {latest}")


if __name__ == "__main__":
    main()
