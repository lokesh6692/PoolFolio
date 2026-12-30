"""Mainboard listing-gain model: features and a blend of three simple models."""
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.linear_model import HuberRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from db import connect

SUBS = ["total", "qib", "nii", "retail"]
FEATURES = (["price_upper", "issue_size_cr", "recent", "recent_median"]
            + [f"log_{c}" for c in SUBS] + [f"rel_{c}" for c in SUBS])
QUERY = """
SELECT i.ipo_id, i.listing_date, i.price_upper, i.issue_size_cr,
       i.listing_price, s.qib, s.nii, s.retail, s.total
FROM ipo i JOIN final_subscription s USING (ipo_id)
WHERE i.board = 'MAIN'
ORDER BY i.listing_date, i.ipo_id
"""


def load_data():
    with connect() as conn:
        cur = conn.execute(QUERY)
        df = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
    df["listing_date"] = pd.to_datetime(df["listing_date"])
    for col in ["price_upper", "issue_size_cr", "listing_price"] + SUBS:
        df[col] = df[col].astype(float)
    df["gain"] = (df.listing_price - df.price_upper) / df.price_upper * 100
    return add_features(df)


def add_features(df):
    """Each row uses only IPOs listed at least 7 days before it."""
    past = [df[df.listing_date < d - pd.Timedelta(days=7)] for d in df.listing_date]
    df["recent"] = [p.gain.tail(10).mean() for p in past]
    df["recent_median"] = [p.gain.tail(30).median() for p in past]
    for col in SUBS:
        df[f"log_{col}"] = np.log1p(df[col])
        # How hot is this subscription compared with the last 30 IPOs?
        usual = pd.Series([np.log1p(p[col].tail(30)).median() for p in past],
                          index=df.index)
        df[f"rel_{col}"] = df[f"log_{col}"] - usual
    return df


class Blend:
    """Average of: subscription-group median, LightGBM, robust linear model."""

    def fit(self, train):
        edges = pd.qcut(train.total, 6, retbins=True, duplicates="drop")[1]
        edges[0], edges[-1] = -np.inf, np.inf
        self.edges = edges
        self.medians = train.gain.groupby(
            pd.cut(train.total, edges), observed=False).median()
        self.tree = LGBMRegressor(
            objective="quantile", alpha=0.5, n_estimators=300, learning_rate=0.02,
            num_leaves=15, min_child_samples=20, random_state=0, verbose=-1,
        ).fit(train[FEATURES], train.gain)
        recent = train.tail(200)
        self.linear = make_pipeline(StandardScaler(), HuberRegressor(max_iter=2000))
        self.linear.fit(recent[FEATURES].fillna(0), recent.gain)
        return self

    def guess(self, rows):
        return self.medians.reindex(
            pd.cut(rows.total, self.edges)).to_numpy(dtype=float)

    def predict(self, rows):
        return (self.guess(rows) + self.tree.predict(rows[FEATURES])
                + self.linear.predict(rows[FEATURES].fillna(0))) / 3
