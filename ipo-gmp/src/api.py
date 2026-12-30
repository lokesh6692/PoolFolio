"""Prediction API for mainboard IPOs that have closed but not yet listed."""
import logging
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from model import add_features, load_data
from agent import ask

SAVED = joblib.load(Path(__file__).resolve().parent.parent / "models" / "model.pkl")
app = FastAPI(title="IPO listing gain predictor")


class IPO(BaseModel):
    name: str
    price_upper: float = Field(gt=0, description="Upper price band, Rs")
    issue_size_cr: float = Field(gt=0, description="Issue size, Rs crore")
    qib: float = Field(ge=0, description="Final QIB subscription, times")
    nii: float = Field(ge=0, description="Final NII subscription, times")
    retail: float = Field(ge=0, description="Final retail subscription, times")
    total: float = Field(ge=0, description="Final total subscription, times")


@app.post("/predict")
def predict(ipo: IPO):
    history = load_data()
    new = ipo.model_dump(exclude={"name"})
    new["listing_date"] = pd.Timestamp(date.today()) + pd.Timedelta(days=7)
    rows = add_features(pd.concat([history, pd.DataFrame([new])], ignore_index=True))
    mid = float(SAVED["model"].predict(rows.tail(1))[0])
    low, high = SAVED["range"]

    latest = history.listing_date.max().date()
    warnings = []
    if (date.today() - latest).days > 45:
        warnings.append(f"Newest IPO in the database listed on {latest}; add recent listings.")
    return {
        "name": ipo.name,
        "predicted_gain_pct": round(mid, 1),
        "range_pct": [round(float(np.minimum(mid + low, mid)), 1),
                      round(float(np.maximum(mid + high, mid)), 1)],
        "predicted_listing_price": round(ipo.price_upper * (1 + mid / 100), 1),
        "data_up_to": str(latest),
        "model_trained_on": SAVED["trained_on"],
        "warnings": warnings,
        "note": "Model estimate for personal use, not investment advice.",
    }


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    history: list[dict] = Field(default_factory=list, max_length=20)


@app.post("/chat")
def chat(request: ChatRequest):
    """Chatbot endpoint for Poolfolio. A plain def, so FastAPI runs the slow agent
    call in a worker thread instead of blocking the event loop (the agent calls
    /predict on this same server)."""
    try:
        reply = ask(request.message, request.history)
    except Exception:
        logging.getLogger("uvicorn.error").exception("Chat request failed")
        raise HTTPException(status_code=502, detail="The assistant could not answer right now.")
    return {"reply": reply}