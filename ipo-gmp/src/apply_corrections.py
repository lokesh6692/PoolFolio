"""Manual fixes to workbook data. Run again after load_ipos.py."""
from db import connect

# (ipo_id, correct listing date, evidence)
LISTING_DATES = [
    ("20-microns-limited-2008", "2008-10-06",
     "Business Standard IPO page"),
    ("ahlada-engineers-ltd-2018", "2018-09-27",
     "NSE advertisement (expected date) and IPO Central"),
]


def main():
    with connect() as conn:
        for ipo_id, listing_date, _evidence in LISTING_DATES:
            cur = conn.execute(
                "UPDATE ipo SET listing_date = %s WHERE ipo_id = %s",
                (listing_date, ipo_id),
            )
            print(ipo_id, "->", listing_date, f"({cur.rowcount} row)")


if __name__ == "__main__":
    main()