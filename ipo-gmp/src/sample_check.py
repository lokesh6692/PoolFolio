import csv
from pathlib import Path

from psycopg.rows import tuple_row

from db import connect

OUT = Path(__file__).resolve().parents[1] / "data" / "checks" / "verify_20.csv"

QUERY = """
WITH base AS (
    SELECT i.ipo_id, i.name, i.listing_date, i.price_upper, i.listing_price,
           s.total, s.qib, s.nii, s.retail,
           CASE
               WHEN i.listing_date < DATE '2017-01-01' THEN 1
               WHEN i.listing_date < DATE '2021-01-01' THEN 2
               WHEN i.listing_date < DATE '2024-01-01' THEN 3
               ELSE 4
           END AS period
    FROM ipo i
    JOIN final_subscription s ON s.ipo_id = i.ipo_id
    WHERE i.listing_date IS NOT NULL AND i.listing_price IS NOT NULL
),
ranked AS (
    SELECT *, row_number() OVER (PARTITION BY period ORDER BY md5(ipo_id)) AS rn
    FROM base
)
SELECT ipo_id, name, listing_date, price_upper, listing_price,
       total, qib, nii, retail
FROM ranked
WHERE rn <= 5
ORDER BY listing_date
"""

BLANKS = ["official_issue_price", "official_listing_open",
          "official_sub_total", "source_exchange", "notes"]


def main():
    with connect() as conn:
        with conn.cursor(row_factory=tuple_row) as cur:
            cur.execute(QUERY)
            columns = [c.name for c in cur.description]
            rows = cur.fetchall()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    # "x" mode refuses to overwrite a file you have already filled in
    with OUT.open("x", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(columns + BLANKS)
        for row in rows:
            writer.writerow(list(row) + [""] * len(BLANKS))

    print(f"Wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()