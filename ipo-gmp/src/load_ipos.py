"""Load the starter IPO workbook into Neon. Safe to run more than once."""
import re
from pathlib import Path

import pandas as pd

from db import connect

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "raw" / "IPO_Market_India_Research_2026.xlsx"
SHEET = "SME AND MAIN (2007)"
# Position of each column we need in the sheet
COLUMNS = {0: "name", 1: "listing_date", 2: "price_upper", 3: "lot_size",
           4: "issue_size_cr", 5: "emp", 6: "qib", 7: "nii", 8: "retail",
           13: "total", 14: "listing_price"}

# One row per IPO: subscription at close (the workbook has no dates for it)
SUB_TABLE = """
CREATE TABLE IF NOT EXISTS final_subscription (
  ipo_id TEXT PRIMARY KEY REFERENCES ipo,
  qib REAL, nii REAL, retail REAL, emp REAL, total REAL, source TEXT
)
"""

IPO_SQL = """
INSERT INTO ipo (ipo_id, name, price_upper, lot_size, issue_size_cr,
                 listing_date, listing_price)
VALUES (%(ipo_id)s, %(name)s, %(price_upper)s, %(lot_size)s,
        %(issue_size_cr)s, %(listing_date)s, %(listing_price)s)
ON CONFLICT (ipo_id) DO UPDATE SET
  price_upper = EXCLUDED.price_upper, lot_size = EXCLUDED.lot_size,
  issue_size_cr = EXCLUDED.issue_size_cr,
  listing_date = EXCLUDED.listing_date,
  listing_price = EXCLUDED.listing_price
"""

SUB_SQL = """
INSERT INTO final_subscription (ipo_id, qib, nii, retail, emp, total, source)
VALUES (%(ipo_id)s, %(qib)s, %(nii)s, %(retail)s, %(emp)s, %(total)s,
        'github-workbook')
ON CONFLICT (ipo_id) DO UPDATE SET
  qib = EXCLUDED.qib, nii = EXCLUDED.nii, retail = EXCLUDED.retail,
  emp = EXCLUDED.emp, total = EXCLUDED.total
"""


def read_rows():
    raw = pd.read_excel(FILE, sheet_name=SHEET)
    df = raw.iloc[:, list(COLUMNS)].copy()
    df.columns = list(COLUMNS.values())
    df["name"] = df["name"].astype(str).str.strip()
    df["listing_date"] = pd.to_datetime(
        df["listing_date"], errors="coerce", format="mixed")
    for col in df.columns.drop(["name", "listing_date"]):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    usable = df.dropna(subset=["listing_date", "price_upper", "listing_price"])
    usable = usable[(usable.price_upper > 0) & (usable.listing_price > 0)]

    rows = []
    for rec in usable.to_dict("records"):
        row = {k: (None if pd.isna(v) else v) for k, v in rec.items()}
        slug = re.sub(r"[^a-z0-9]+", "-", row["name"].lower()).strip("-")
        row["ipo_id"] = f"{slug}-{row['listing_date'].year}"
        row["listing_date"] = row["listing_date"].date()
        if row["lot_size"] is not None:
            row["lot_size"] = int(row["lot_size"])
        rows.append(row)
    return len(df), rows


def main():
    total, rows = read_rows()
    print(f"Rows in sheet: {total}, usable: {len(rows)}, "
          f"unique ids: {len({r['ipo_id'] for r in rows})}")
    with connect() as conn:
        conn.execute(SUB_TABLE)
        with conn.cursor() as cur:
            cur.executemany(IPO_SQL, rows)
            cur.executemany(SUB_SQL, rows)
        for table in ("ipo", "final_subscription"):
            count = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} rows in Neon")
        print("Latest listing:",
              conn.execute("SELECT max(listing_date) FROM ipo").fetchone()[0])


if __name__ == "__main__":
    main()
