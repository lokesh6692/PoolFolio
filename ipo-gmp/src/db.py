"""Create the database tables on Neon and check that they work."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

SCHEMA = """
CREATE TABLE IF NOT EXISTS ipo (
  ipo_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  board TEXT CHECK (board IN ('MAIN','SME')),
  sector TEXT,
  price_upper REAL NOT NULL,
  lot_size INTEGER,
  issue_size_cr REAL,
  fresh_issue_cr REAL,
  ofs_cr REAL,
  open_date DATE, close_date DATE, listing_date DATE,
  listing_price REAL
);
CREATE TABLE IF NOT EXISTS gmp (
  ipo_id TEXT REFERENCES ipo, gmp_date DATE, gmp REAL,
  source TEXT, captured_at TIMESTAMPTZ,
  PRIMARY KEY (ipo_id, gmp_date, source, captured_at)
);
CREATE TABLE IF NOT EXISTS subscription (
  ipo_id TEXT REFERENCES ipo, sub_date DATE,
  qib REAL, nii REAL, retail REAL, total REAL, captured_at TIMESTAMPTZ,
  PRIMARY KEY (ipo_id, sub_date, captured_at)
);
CREATE TABLE IF NOT EXISTS market (
  trade_date DATE PRIMARY KEY, nifty_close REAL, vix_close REAL
);
CREATE TABLE IF NOT EXISTS financials (
  ipo_id TEXT PRIMARY KEY REFERENCES ipo,
  revenue_growth REAL, pat_margin REAL, roe REAL,
  pe_at_issue REAL, peer_pe REAL, debt_equity REAL
);
CREATE TABLE IF NOT EXISTS prediction (
  ipo_id TEXT, made_at TIMESTAMPTZ, model_version TEXT, as_of_date DATE,
  gmp_pct_now REAL, pred_low REAL, pred_mid REAL, pred_high REAL,
  actual REAL
);
"""


def connect():
    load_dotenv(ENV_FILE, encoding="utf-8-sig")
    return psycopg.connect(os.environ["DATABASE_URL"])


def main():
    with connect() as conn:
        conn.execute(SCHEMA)
        conn.execute(
            "INSERT INTO ipo (ipo_id, name, board, price_upper) "
            "VALUES ('test-ipo', 'Test IPO', 'MAIN', 100)"
        )
        name = conn.execute(
            "SELECT name FROM ipo WHERE ipo_id = 'test-ipo'"
        ).fetchone()[0]
        conn.execute("DELETE FROM ipo WHERE ipo_id = 'test-ipo'")
        tables = conn.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public' ORDER BY table_name"
        ).fetchall()
    print("Sample row check:", name)
    print("Tables:", ", ".join(t[0] for t in tables))


if __name__ == "__main__":
    main()
