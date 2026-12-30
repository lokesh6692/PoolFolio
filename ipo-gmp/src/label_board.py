"""Label each IPO in Neon as MAIN or SME (inferred from the workbook)."""
import re

import pandas as pd

from db import connect
from load_ipos import FILE, read_rows


def key(name):
    return re.sub(r"(limited|ltd|ipo)|[^a-z0-9]", "", str(name).lower())


def main():
    mainboard_sheet = pd.read_excel(FILE, sheet_name="BSE 2017")
    mainboard = set(mainboard_sheet.iloc[:, 0].map(key))

    updates = []
    for row in read_rows()[1]:
        if row["lot_size"]:
            # SME minimum applications are about Rs 1 lakh or more
            sme = row["price_upper"] * row["lot_size"] > 50000
        else:
            # No lot size (mostly 2024 onwards): use the mainboard-only sheet
            sme = key(row["name"]) not in mainboard
        updates.append(("SME" if sme else "MAIN", row["ipo_id"]))

    with connect() as conn:
        with conn.cursor() as cur:
            cur.executemany("UPDATE ipo SET board = %s WHERE ipo_id = %s", updates)
        for board, count in conn.execute(
                "SELECT board, count(*) FROM ipo GROUP BY board ORDER BY board"):
            print(board, count)


if __name__ == "__main__":
    main()
