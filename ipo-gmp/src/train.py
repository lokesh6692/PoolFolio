"""Test the model quarter by quarter, then train on everything and save it."""
import json
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from model import Blend, load_data

ROOT = Path(__file__).resolve().parent.parent


def walk_forward(df):
    """Predict each quarter using only IPOs listed before it."""
    results = []
    for quarter in pd.period_range("2019Q1", df.listing_date.max(), freq="Q"):
        train = df[df.listing_date < quarter.start_time]
        test = df[df.listing_date.dt.to_period("Q") == quarter]
        if test.empty:
            continue
        model = Blend().fit(train)
        results.append(pd.DataFrame({
            "quarter": quarter, "year": test.listing_date.dt.year,
            "actual": test.gain, "guess": model.guess(test),
            "model": model.predict(test)}))
    return pd.concat(results, ignore_index=True)


def main():
    df = load_data()
    res = walk_forward(df)
    res["miss"] = res.actual - res.model

    # Range: how far off the model was in EARLIER quarters
    inside = []
    for quarter, group in res.groupby("quarter"):
        earlier = res[res.quarter < quarter].miss
        if len(earlier) >= 50:
            low, high = earlier.quantile([0.1, 0.9])
            inside.extend(group.miss.between(low, high))

    shown = res[res.year >= 2021]
    print("year  IPOs  subscription  model")
    for year, g in shown.groupby("year"):
        print(f"{year}  {len(g):4d}  {(g.actual - g.guess).abs().mean():12.1f}"
              f"  {(g.actual - g.model).abs().mean():5.1f}")
    metrics = {
        "subscription_error": round(float((shown.actual - shown.guess).abs().mean()), 1),
        "model_error": round(float(shown.miss.abs().mean()), 1),
        "direction_correct_pct": round(float(((shown.model > 0) == (shown.actual > 0)).mean() * 100)),
        "inside_range_pct": round(float(np.mean(inside) * 100)),
    }
    print(metrics)

    low, high = res.miss.quantile([0.1, 0.9])
    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    joblib.dump({"model": Blend().fit(df), "range": (float(low), float(high)),
                 "trained_on": str(date.today())}, ROOT / "models" / "model.pkl")
    (ROOT / "reports" / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print("Saved models/model.pkl and reports/metrics.json")


if __name__ == "__main__":
    main()
